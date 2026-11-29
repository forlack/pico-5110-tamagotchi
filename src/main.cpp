#include <Arduino.h>
#include <Adafruit_GFX.h>
#include <Adafruit_PCD8544.h>
#include <hardware/clocks.h>
#include <hardware/gpio.h>
#include <hardware/pwm.h>
#include <math.h>

#include "config.h"

// Software SPI constructor: (SCLK, DIN, DC, CS/CE, RST)
// Constructor only records pin numbers; GPIOs are untouched until display.begin().
static Adafruit_PCD8544 display(
    PIN_LCD_CLK,
    PIN_LCD_DIN,
    PIN_LCD_DC,
    PIN_LCD_CE,
    PIN_LCD_RST
);

// ============================================================================
// Hardware PWM Piezo Audio Engine (Non-blocking SFX & Jingles)
// ============================================================================
struct ToneStep {
    uint16_t freqHz;
    uint16_t durationMs;
};

static const ToneStep SFX_WALL[]       = {{600, 20}};
static const ToneStep SFX_MENU_TICK[]  = {{1450, 15}};
static const ToneStep SFX_SCORE_WIN[]  = {{880, 65}, {0, 20}, {1319, 100}};
static const ToneStep SFX_SCORE_LOSE[] = {{440, 80}, {0, 20}, {330, 120}};
static const ToneStep SFX_START[]      = {{523, 60}, {0, 15}, {659, 60}, {0, 15}, {1047, 110}};
static const ToneStep SFX_VICTORY[]    = {
    {523, 80}, {0, 15}, {659, 80}, {0, 15}, {784, 80}, {0, 15}, {1047, 220}
};
static const ToneStep SFX_DEFEAT[]     = {
    {587, 100}, {0, 15}, {523, 100}, {0, 15}, {466, 100}, {0, 15}, {392, 260}
};
static ToneStep dynamicHitSfx[1]       = {{1100, 30}};

static uint     piezoPwmSlice       = 0;
static uint     piezoPwmChannel     = 0;
constexpr uint32_t PIEZO_PWM_CLOCK_HZ = 1000000UL;  // 1 MHz PWM tick

static const ToneStep* activeSeq     = nullptr;
static size_t          activeSeqLen  = 0;
static size_t          activeSeqIdx  = 0;
static uint32_t        stepStartMs   = 0;
static uint16_t        currentFreqHz = 0;

static void initPiezoPwm() {
    gpio_set_function(PIN_PIEZO, GPIO_FUNC_PWM);
    piezoPwmSlice = pwm_gpio_to_slice_num(PIN_PIEZO);
    piezoPwmChannel = pwm_gpio_to_channel(PIN_PIEZO);

    const float clkDiv = static_cast<float>(clock_get_hz(clk_sys)) /
                         static_cast<float>(PIEZO_PWM_CLOCK_HZ);
    pwm_config cfg = pwm_get_default_config();
    pwm_config_set_clkdiv(&cfg, clkDiv);
    pwm_config_set_wrap(&cfg, 999);
    pwm_init(piezoPwmSlice, piezoPwmChannel, &cfg, false);
    pwm_set_chan_level(piezoPwmSlice, piezoPwmChannel, 0);
    pwm_set_enabled(piezoPwmSlice, true);
}

static void setPiezoFrequency(uint16_t freqHz) {
    if (freqHz == currentFreqHz) {
        return;
    }
    currentFreqHz = freqHz;

    if (freqHz == 0) {
        pwm_set_chan_level(piezoPwmSlice, piezoPwmChannel, 0);
        return;
    }

    uint32_t periodTicks = PIEZO_PWM_CLOCK_HZ / static_cast<uint32_t>(freqHz);
    if (periodTicks < 2) {
        periodTicks = 2;
    } else if (periodTicks > 65536UL) {
        periodTicks = 65536UL;
    }

    const uint16_t top = static_cast<uint16_t>(periodTicks - 1);
    const uint16_t level = static_cast<uint16_t>(periodTicks / 2);

    pwm_set_counter(piezoPwmSlice, 0);
    pwm_set_wrap(piezoPwmSlice, top);
    pwm_set_chan_level(piezoPwmSlice, piezoPwmChannel, level);
}

template <size_t N>
static void playSfx(const ToneStep (&seq)[N], uint32_t nowMs) {
    activeSeq = seq;
    activeSeqLen = N;
    activeSeqIdx = 0;
    stepStartMs = nowMs;
    setPiezoFrequency(activeSeq[0].freqHz);
}

static void playPaddleHitSfx(uint16_t baseFreqHz, uint16_t rallyHits, uint32_t nowMs) {
    uint32_t freq = static_cast<uint32_t>(baseFreqHz) + static_cast<uint32_t>(rallyHits) * 35UL;
    if (freq > 2400UL) freq = 2400UL;
    dynamicHitSfx[0].freqHz = static_cast<uint16_t>(freq);
    dynamicHitSfx[0].durationMs = 28;
    playSfx(dynamicHitSfx, nowMs);
}

static void updateAudio(uint32_t nowMs) {
    if (activeSeq == nullptr) {
        return;
    }

    if ((nowMs - stepStartMs) >= activeSeq[activeSeqIdx].durationMs) {
        activeSeqIdx++;
        if (activeSeqIdx >= activeSeqLen) {
            activeSeq = nullptr;
            activeSeqLen = 0;
            setPiezoFrequency(0);
        } else {
            stepStartMs = nowMs;
            setPiezoFrequency(activeSeq[activeSeqIdx].freqHz);
        }
    }
}

// ============================================================================
// Push Button Debouncer (Active-LOW with INPUT_PULLUP)
// ============================================================================
static bool     btnLastRawState = HIGH;
static bool     btnStableState  = HIGH;
static uint32_t btnLastChangeMs = 0;

static bool pollButtonPressed(uint32_t nowMs) {
    const bool raw = digitalRead(PIN_BUTTON);
    if (raw != btnLastRawState) {
        btnLastRawState = raw;
        btnLastChangeMs = nowMs;
    }

    if ((nowMs - btnLastChangeMs) >= BUTTON_DEBOUNCE_MS && raw != btnStableState) {
        btnStableState = raw;
        if (btnStableState == LOW) {
            return true;  // Falling edge = button pressed
        }
    }
    return false;
}

// ============================================================================
// Potentiometer Reader (GP27 / ADC1, 12-bit with light smoothing)
// ============================================================================
static float potFiltered = 2048.0f;

static float readPotNormalized() {
    const float raw = static_cast<float>(analogRead(PIN_POT));
    potFiltered = (potFiltered * 0.65f) + (raw * 0.35f);

    // Slight end-stop margin so paddle easily reaches top and bottom edges
    constexpr float ADC_MIN = 80.0f;
    constexpr float ADC_MAX = 4015.0f;

    float norm = (potFiltered - ADC_MIN) / (ADC_MAX - ADC_MIN);
    if (norm < 0.0f) norm = 0.0f;
    if (norm > 1.0f) norm = 1.0f;
    if (POT_INVERT_AXIS) {
        norm = 1.0f - norm;
    }
    return norm;
}

static float readPlayerPaddleY() {
    const float norm = readPotNormalized();
    const float minY = 1.0f;
    const float maxY = static_cast<float>(display.height() - 1 - PADDLE_HEIGHT);
    return minY + norm * (maxY - minY);
}

// ============================================================================
// Pong Game State, Modes & Escalating Rally Physics
// ============================================================================
enum class GameState : uint8_t {
    TITLE,
    PLAYING,
    GAME_OVER
};

enum class GameMode : uint8_t {
    PLAYER_VS_BOT,
    BOT_VS_BOT
};

static GameState gameState          = GameState::TITLE;
static GameMode  selectedMode       = GameMode::PLAYER_VS_BOT;
static uint8_t   botLevel           = 1;  // 1 = reactive, 2+ = predictive (same speed!)
static uint8_t   leftScore          = 0;
static uint8_t   rightScore         = 0;
static float     leftPaddleY        = 18.0f;
static float     rightPaddleY       = 18.0f;
static float     leftBotAimOffset   = 0.0f;
static float     rightBotAimOffset  = 0.0f;
static float     ballX              = 40.0f;
static float     ballY              = 22.0f;
static float     prevBallX          = 40.0f;
static float     prevBallY          = 22.0f;
static float     ballVx             = BALL_START_SPEED_X;
static float     ballVy             = 0.5f;
static uint16_t  rallyHits          = 0;
static uint32_t  currentBallStepMs  = BALL_STEP_START_MS;
static uint32_t  serveUntilMs       = 0;

static uint32_t  lastFrameMs        = 0;
static uint32_t  lastBallStepMs     = 0;
static uint32_t  lastHeartbeatMs    = 0;
static bool      heartbeatState     = false;

static float randomAimOffset() {
    // Subtle +/- 3.5 px offset so Bot vs Bot rallies create sharp angles and eventual misses
    const int32_t r = static_cast<int32_t>((micros() >> 2) % 15U) - 7;
    return static_cast<float>(r) * 0.5f;
}

static void resetBall(int8_t launchDirX, uint32_t nowMs) {
    ballX = (static_cast<float>(display.width()) - static_cast<float>(BALL_SIZE)) * 0.5f;
    ballY = (static_cast<float>(display.height()) - static_cast<float>(BALL_SIZE)) * 0.5f;
    prevBallX = ballX;
    prevBallY = ballY;

    // Reset back to calm slow speed after every score
    rallyHits = 0;
    currentBallStepMs = BALL_STEP_START_MS;
    ballVx = static_cast<float>(launchDirX) * BALL_START_SPEED_X;

    // Slight pseudo-random launch angle using micros()
    const float dirY = ((micros() & 1U) == 0U) ? 1.0f : -1.0f;
    const float magY = 0.35f + static_cast<float>((micros() >> 1) % 40U) * 0.01f;
    ballVy = dirY * magY;

    leftBotAimOffset = randomAimOffset();
    rightBotAimOffset = randomAimOffset();
    serveUntilMs = nowMs + SERVE_PAUSE_MS;
}

static void startNewGame(uint32_t nowMs, uint8_t level = 1) {
    botLevel = level;
    leftScore = 0;
    rightScore = 0;
    const float centerY = (static_cast<float>(display.height()) - static_cast<float>(PADDLE_HEIGHT)) * 0.5f;
    leftPaddleY = (selectedMode == GameMode::PLAYER_VS_BOT) ? readPlayerPaddleY() : centerY;
    rightPaddleY = centerY;
    gameState = GameState::PLAYING;
    lastBallStepMs = nowMs;
    resetBall(1, nowMs);
    playSfx(SFX_START, nowMs);
    Serial.print(F("[PONG] Started mode: "));
    if (selectedMode == GameMode::PLAYER_VS_BOT) {
        Serial.print(F("1P vs BOT (LVL "));
        Serial.print(botLevel);
        Serial.println(botLevel >= 2 ? F(" - Predictive)") : F(" - Reactive)"));
    } else {
        Serial.println(F("BOT vs BOT"));
    }
}

static void updateTitleModeSelection(uint32_t nowMs) {
    const float norm = readPotNormalized();
    GameMode nextMode = selectedMode;

    // Hysteresis around 0.50 prevents flicker near the center of the pot
    if (norm < 0.45f) {
        nextMode = GameMode::PLAYER_VS_BOT;
    } else if (norm > 0.55f) {
        nextMode = GameMode::BOT_VS_BOT;
    }

    if (nextMode != selectedMode) {
        selectedMode = nextMode;
        playSfx(SFX_MENU_TICK, nowMs);
    }
}

static float predictBallYAtRightPaddle() {
    const float rightPaddleLeft = static_cast<float>(display.width() - BOT_PADDLE_MARGIN);
    const float distX = rightPaddleLeft - (ballX + static_cast<float>(BALL_SIZE));
    if (ballVx <= 0.01f || distX <= 0.0f) {
        return ballY + (static_cast<float>(BALL_SIZE) * 0.5f);
    }

    const float stepsToReach = distX / ballVx;
    float projY = ballY + ballVy * stepsToReach;

    const float minY = 1.0f;
    const float maxY = static_cast<float>(display.height() - 1 - BALL_SIZE);
    const float span = maxY - minY;
    if (span > 0.0f) {
        // Fold top/bottom wall reflections via triangle wave
        const float period = 2.0f * span;
        float rel = fmodf(projY - minY, period);
        if (rel < 0.0f) rel += period;
        if (rel > span) rel = period - rel;
        projY = minY + rel;
    }

    return projY + (static_cast<float>(BALL_SIZE) * 0.5f);
}

static void updateAiPaddle(float& paddleY, bool ballApproaching, float aimOffset, bool predictive, float maxSpeedY) {
    const float minY = 1.0f;
    const float maxY = static_cast<float>(display.height() - 1 - PADDLE_HEIGHT);

    float targetCenterY = static_cast<float>(display.height()) * 0.5f;
    if (ballApproaching) {
        if (predictive) {
            // Predicts landing Y (including top/bottom wall bounces)
            targetCenterY = predictBallYAtRightPaddle() + (aimOffset * 0.6f);
        } else {
            targetCenterY = ballY + (static_cast<float>(BALL_SIZE) * 0.5f) + aimOffset;
        }
    }

    const float paddleCenterY = paddleY + (static_cast<float>(PADDLE_HEIGHT) * 0.5f);
    const float diff = targetCenterY - paddleCenterY;

    if (fabsf(diff) > BOT_DEADBAND_PX) {
        float step = diff;
        if (step > maxSpeedY) step = maxSpeedY;
        if (step < -maxSpeedY) step = -maxSpeedY;
        paddleY += step;
    }

    if (paddleY < minY) paddleY = minY;
    if (paddleY > maxY) paddleY = maxY;
}

static void escalateRallySpeed() {
    rallyHits++;
    if (currentBallStepMs > BALL_STEP_MIN_MS + BALL_STEP_DEC_MS) {
        currentBallStepMs -= BALL_STEP_DEC_MS;
    } else {
        currentBallStepMs = BALL_STEP_MIN_MS;
    }
}

static void updateBallPhysics(uint32_t nowMs) {
    // Pause ball briefly on serve
    if (static_cast<int32_t>(nowMs - serveUntilMs) < 0) {
        prevBallX = ballX;
        prevBallY = ballY;
        return;
    }

    // Record start-of-tick position so renderPongCourt can stretch the ball across missed frames
    prevBallX = ballX;
    prevBallY = ballY;

    const float courtTop = 1.0f;
    const float courtBottom = static_cast<float>(display.height() - 1 - BALL_SIZE);
    const float leftPaddleRight = static_cast<float>(PLAYER_PADDLE_X + PADDLE_WIDTH);
    const float rightPaddleLeft = static_cast<float>(display.width() - BOT_PADDLE_MARGIN);
    const float rightPaddleRight = rightPaddleLeft + static_cast<float>(PADDLE_WIDTH);

    for (uint8_t step = 0; step < BALL_SUBSTEPS; ++step) {
        ballX += ballVx;
        ballY += ballVy;

        // Top / bottom wall bounce
        if (ballY <= courtTop) {
            ballY = courtTop;
            ballVy = fabsf(ballVy);
            playSfx(SFX_WALL, nowMs);
        } else if (ballY >= courtBottom) {
            ballY = courtBottom;
            ballVy = -fabsf(ballVy);
            playSfx(SFX_WALL, nowMs);
        }

        // Left paddle collision (Player or Bot 1)
        if (ballVx < 0.0f &&
            ballX <= leftPaddleRight &&
            (ballX + static_cast<float>(BALL_SIZE)) >= static_cast<float>(PLAYER_PADDLE_X) &&
            (ballY + static_cast<float>(BALL_SIZE)) >= leftPaddleY &&
            ballY <= (leftPaddleY + static_cast<float>(PADDLE_HEIGHT))) {
            ballX = leftPaddleRight;
            prevBallX = ballX;
            prevBallY = ballY;

            escalateRallySpeed();
            float nextSpeedX = fabsf(ballVx) + BALL_SPEED_INC_X;
            if (nextSpeedX > BALL_MAX_SPEED_X) nextSpeedX = BALL_MAX_SPEED_X;
            ballVx = nextSpeedX;

            const float ballCenterY = ballY + (static_cast<float>(BALL_SIZE) * 0.5f);
            const float paddleCenterY = leftPaddleY + (static_cast<float>(PADDLE_HEIGHT) * 0.5f);
            const float rel = (ballCenterY - paddleCenterY) / (static_cast<float>(PADDLE_HEIGHT) * 0.5f);
            ballVy = rel * BALL_MAX_SPEED_Y;

            rightBotAimOffset = randomAimOffset();
            playPaddleHitSfx(1050, rallyHits, nowMs);
        }

        // Right paddle collision (Bot / Bot 2)
        if (ballVx > 0.0f &&
            (ballX + static_cast<float>(BALL_SIZE)) >= rightPaddleLeft &&
            ballX <= rightPaddleRight &&
            (ballY + static_cast<float>(BALL_SIZE)) >= rightPaddleY &&
            ballY <= (rightPaddleY + static_cast<float>(PADDLE_HEIGHT))) {
            ballX = rightPaddleLeft - static_cast<float>(BALL_SIZE);
            prevBallX = ballX;
            prevBallY = ballY;

            escalateRallySpeed();
            float nextSpeedX = fabsf(ballVx) + BALL_SPEED_INC_X;
            if (nextSpeedX > BALL_MAX_SPEED_X) nextSpeedX = BALL_MAX_SPEED_X;
            ballVx = -nextSpeedX;

            const float ballCenterY = ballY + (static_cast<float>(BALL_SIZE) * 0.5f);
            const float paddleCenterY = rightPaddleY + (static_cast<float>(PADDLE_HEIGHT) * 0.5f);
            const float rel = (ballCenterY - paddleCenterY) / (static_cast<float>(PADDLE_HEIGHT) * 0.5f);
            ballVy = rel * BALL_MAX_SPEED_Y;

            leftBotAimOffset = randomAimOffset();
            playPaddleHitSfx(820, rallyHits, nowMs);
        }

        // Check scoring (resets speed back to slow via resetBall)
        if ((ballX + static_cast<float>(BALL_SIZE)) < 0.0f) {
            rightScore++;
            Serial.print(F("[PONG] Right scored! "));
            Serial.print(leftScore); Serial.print(F(" - ")); Serial.println(rightScore);

            if (rightScore >= PONG_WIN_SCORE) {
                gameState = GameState::GAME_OVER;
                playSfx(selectedMode == GameMode::BOT_VS_BOT ? SFX_VICTORY : SFX_DEFEAT, nowMs);
            } else {
                resetBall(1, nowMs);
                playSfx(SFX_SCORE_LOSE, nowMs);
            }
            return;
        } else if (ballX > static_cast<float>(display.width())) {
            leftScore++;
            Serial.print(F("[PONG] Left scored! "));
            Serial.print(leftScore); Serial.print(F(" - ")); Serial.println(rightScore);

            if (leftScore >= PONG_WIN_SCORE) {
                gameState = GameState::GAME_OVER;
                playSfx(SFX_VICTORY, nowMs);
            } else {
                resetBall(-1, nowMs);
                playSfx(SFX_SCORE_WIN, nowMs);
            }
            return;
        }
    }
}

// ============================================================================
// Rendering
// ============================================================================
static void renderTitleScreen() {
    const int16_t w = display.width();
    const int16_t h = display.height();

    display.clearDisplay();
    display.drawFastHLine(0, 0, w, BLACK);
    display.drawFastHLine(0, h - 1, w, BLACK);

    display.setTextWrap(false);

    // Title
    display.setTextSize(2);
    display.setTextColor(BLACK);
    display.setCursor(18, 3);
    display.print(F("PONG"));

    // Mode menu (selected via potentiometer)
    display.setTextSize(1);

    const bool p1Selected = (selectedMode == GameMode::PLAYER_VS_BOT);
    if (p1Selected) {
        display.fillRect(6, 20, w - 12, 9, BLACK);
        display.setTextColor(WHITE);
    } else {
        display.setTextColor(BLACK);
    }
    display.setCursor(10, 21);
    display.print(p1Selected ? F(">1P vs BOT") : F(" 1P vs BOT"));

    if (!p1Selected) {
        display.fillRect(6, 30, w - 12, 9, BLACK);
        display.setTextColor(WHITE);
    } else {
        display.setTextColor(BLACK);
    }
    display.setCursor(10, 31);
    display.print(!p1Selected ? F(">BOT vs BOT") : F(" BOT vs BOT"));

    display.setTextColor(BLACK);
    display.setCursor(12, 40);
    display.print(F("BTN: Start"));

    display.display();
}

static void renderPongCourt(uint32_t nowMs) {
    const int16_t w = display.width();
    const int16_t h = display.height();
    const int16_t centerX = w / 2;
    const int16_t rightX = w - BOT_PADDLE_MARGIN;

    display.clearDisplay();

    // Top and bottom court walls
    display.drawFastHLine(0, 0, w, BLACK);
    display.drawFastHLine(0, h - 1, w, BLACK);

    // Dashed center net
    for (int16_t y = 2; y < h - 2; y += 4) {
        display.drawFastVLine(centerX, y, 2, BLACK);
    }

    // Minimalist score display
    display.setTextSize(1);
    display.setTextColor(BLACK);
    display.setTextWrap(false);
    display.setCursor(centerX - 12, 3);
    display.print(leftScore);
    display.setCursor(centerX + 7, 3);
    display.print(rightScore);

    // Brief level callout during opening serve of 1P vs BOT
    if (selectedMode == GameMode::PLAYER_VS_BOT &&
        leftScore == 0 && rightScore == 0 &&
        static_cast<int32_t>(nowMs - serveUntilMs) < 0) {
        display.fillRect(24, 12, 36, 9, WHITE);
        display.setCursor(27, 13);
        display.print(F("LVL "));
        display.print(botLevel);
    }

    // Left and right paddles
    display.fillRect(PLAYER_PADDLE_X, static_cast<int16_t>(lroundf(leftPaddleY)),
                     PADDLE_WIDTH, PADDLE_HEIGHT, BLACK);
    display.fillRect(rightX, static_cast<int16_t>(lroundf(rightPaddleY)),
                     PADDLE_WIDTH, PADDLE_HEIGHT, BLACK);

    // Pong ball with motion-stretch smear across low-refresh frames
    const float dx = ballX - prevBallX;
    const float dy = ballY - prevBallY;
    const float moveDist = sqrtf(dx * dx + dy * dy);

    if (moveDist >= 2.0f) {
        const float tailX = prevBallX + dx * 0.15f + 1.0f;
        const float tailY = prevBallY + dy * 0.15f + 1.0f;
        display.fillRect(static_cast<int16_t>(lroundf(tailX)),
                         static_cast<int16_t>(lroundf(tailY)),
                         BALL_SIZE - 2, BALL_SIZE - 2, BLACK);
    }
    if (moveDist >= 0.8f) {
        const float midX = prevBallX + dx * 0.50f + 0.5f;
        const float midY = prevBallY + dy * 0.50f + 0.5f;
        display.fillRect(static_cast<int16_t>(lroundf(midX)),
                         static_cast<int16_t>(lroundf(midY)),
                         BALL_SIZE - 1, BALL_SIZE - 1, BLACK);
    }

    display.fillRect(static_cast<int16_t>(lroundf(ballX)),
                     static_cast<int16_t>(lroundf(ballY)),
                     BALL_SIZE, BALL_SIZE, BLACK);

    display.display();
}

static void renderGameOverScreen() {
    const int16_t w = display.width();
    const int16_t h = display.height();

    display.clearDisplay();
    display.drawRect(0, 0, w, h, BLACK);

    display.setTextColor(BLACK);
    display.setTextWrap(false);
    display.setTextSize(1);

    const bool playerLeveledUp =
        (selectedMode == GameMode::PLAYER_VS_BOT) && (leftScore >= PONG_WIN_SCORE);

    if (selectedMode == GameMode::BOT_VS_BOT) {
        display.setCursor(15, 7);
        display.print(leftScore >= PONG_WIN_SCORE ? F("BOT 1 WIN") : F("BOT 2 WIN"));
    } else if (playerLeveledUp) {
        display.setCursor(15, 7);
        display.print(F("LEVEL UP!"));
    } else {
        display.setCursor(18, 7);
        display.print(F("BOT WINS"));
    }

    display.setCursor(27, 19);
    display.print(leftScore);
    display.print(F(" - "));
    display.print(rightScore);

    if (playerLeveledUp) {
        display.setCursor(12, 33);
        display.print(F("BTN: LVL "));
        display.print(static_cast<uint8_t>(botLevel + 1));
    } else {
        display.setCursor(15, 33);
        display.print(F("BTN: Menu"));
    }

    display.display();
}

// ============================================================================
// Power-Safe LCD Initialization & Serial Diagnostics
// ============================================================================
static void configureSafePrePowerPins() {
    // Configure GP2 (BL) as high-impedance input with no internal pull resistors.
    pinMode(PIN_LCD_BL, INPUT);

    // Keep all LCD signal pins high-impedance until VCC (GP3) is powered on.
    pinMode(PIN_LCD_CLK, INPUT);
    pinMode(PIN_LCD_DIN, INPUT);
    pinMode(PIN_LCD_DC, INPUT);
    pinMode(PIN_LCD_CE, INPUT);
    pinMode(PIN_LCD_RST, INPUT);
}

static void printPinDiagnostics() {
    Serial.println(F("========================================"));
    Serial.println(F("Pico 1 (RP2040) + Nokia 5110 - PONG"));
    Serial.println(F("========================================"));
    Serial.println(F("Pin assignments:"));
    Serial.print(F("  BL    -> GP")); Serial.print(PIN_LCD_BL); Serial.println(F(" (INPUT, High-Z)"));
    Serial.print(F("  VCC   -> GP")); Serial.println(PIN_LCD_VCC);
    Serial.print(F("  CLK   -> GP")); Serial.println(PIN_LCD_CLK);
    Serial.print(F("  DIN   -> GP")); Serial.println(PIN_LCD_DIN);
    Serial.print(F("  CE    -> GP")); Serial.println(PIN_LCD_CE);
    Serial.print(F("  RST   -> GP")); Serial.println(PIN_LCD_RST);
    Serial.print(F("  DC    -> GP")); Serial.println(PIN_LCD_DC);
    Serial.print(F("  LED   -> GP")); Serial.println(PIN_HEARTBEAT_LED);
    Serial.print(F("  PIEZO -> GP")); Serial.println(PIN_PIEZO);
    Serial.print(F("  BTN   -> GP")); Serial.println(PIN_BUTTON);
    Serial.print(F("  POT   -> GP")); Serial.println(PIN_POT);
}

void setup() {
    // 1. Place backlight and LCD signal pins into high-Z immediately on boot.
    configureSafePrePowerPins();

    // Configure onboard LED, button, ADC, and hardware PWM piezo
    pinMode(PIN_HEARTBEAT_LED, OUTPUT);
    digitalWrite(PIN_HEARTBEAT_LED, LOW);
    pinMode(PIN_BUTTON, INPUT_PULLUP);
    analogReadResolution(12);
    potFiltered = static_cast<float>(analogRead(PIN_POT));
    initPiezoPwm();

    // 2. Initialize USB serial with a bounded wait so standalone boots do not hang.
    Serial.begin(SERIAL_BAUD_RATE);
    const uint32_t serialWaitStart = millis();
    while (!Serial && (millis() - serialWaitStart) < SERIAL_WAIT_TIMEOUT_MS) {
        delay(10);
    }

    printPinDiagnostics();

    // 3. Power the Nokia 5110 LCD via GP3 and wait 100 ms for stabilization.
    pinMode(PIN_LCD_VCC, OUTPUT);
    digitalWrite(PIN_LCD_VCC, HIGH);
    delay(LCD_POWER_STABILIZE_MS);

    // 4. Initialize PCD8544 over software SPI.
    const bool ok = display.begin(LCD_CONTRAST, LCD_BIAS);
    display.setContrast(LCD_CONTRAST);
    display.setRotation(LCD_ROTATION);

    Serial.print(F("[INIT] display.begin(): "));
    Serial.println(ok ? F("OK") : F("FAIL"));

    // 5. Render Pong title screen.
    const uint32_t now = millis();
    selectedMode = (readPotNormalized() < 0.5f) ? GameMode::PLAYER_VS_BOT : GameMode::BOT_VS_BOT;
    lastFrameMs = now;
    lastBallStepMs = now;
    lastHeartbeatMs = now;
    renderTitleScreen();

    Serial.println(F("[PONG] Ready. Turn pot to pick mode, press button to start."));
}

void loop() {
    const uint32_t now = millis();

    // Non-blocking piezo SFX/jingle sequencer
    updateAudio(now);

    // Non-blocking onboard LED heartbeat
    if (now - lastHeartbeatMs >= HEARTBEAT_INTERVAL_MS) {
        lastHeartbeatMs = now;
        heartbeatState = !heartbeatState;
        digitalWrite(PIN_HEARTBEAT_LED, heartbeatState ? HIGH : LOW);
    }

    // Debounced button:
    // - TITLE: start selected mode at Level 1
    // - GAME_OVER after beating bot in 1P: advance immediately to next bot level!
    // - Otherwise (mid-game or bot win): return to TITLE menu
    if (pollButtonPressed(now)) {
        if (gameState == GameState::TITLE) {
            startNewGame(now, 1);
        } else if (gameState == GameState::GAME_OVER &&
                   selectedMode == GameMode::PLAYER_VS_BOT &&
                   leftScore >= PONG_WIN_SCORE) {
            startNewGame(now, static_cast<uint8_t>(botLevel + 1));
        } else {
            gameState = GameState::TITLE;
            botLevel = 1;
            playSfx(SFX_MENU_TICK, now);
            renderTitleScreen();
        }
    }

    // Dynamic escalating ball step rate (resets to slow speed whenever somebody scores)
    if (gameState == GameState::PLAYING && (now - lastBallStepMs >= currentBallStepMs)) {
        lastBallStepMs = now;
        updateBallPhysics(now);
    }

    // Non-blocking paddle & display refresh loop
    if (now - lastFrameMs >= DISPLAY_FRAME_INTERVAL_MS) {
        lastFrameMs = now;

        switch (gameState) {
            case GameState::TITLE:
                updateTitleModeSelection(now);
                renderTitleScreen();
                break;

            case GameState::PLAYING: {
                const bool rightBotPredictive =
                    (selectedMode == GameMode::PLAYER_VS_BOT) && (botLevel >= 2);
                float rightBotSpeedY = BOT_MAX_SPEED_Y;
                if (selectedMode == GameMode::PLAYER_VS_BOT && botLevel >= 3) {
                    rightBotSpeedY += static_cast<float>(botLevel - 2) * BOT_LEVEL_SPEED_INC_Y;
                    if (rightBotSpeedY > BOT_LEVEL_SPEED_MAX_Y) {
                        rightBotSpeedY = BOT_LEVEL_SPEED_MAX_Y;
                    }
                }
                if (selectedMode == GameMode::PLAYER_VS_BOT) {
                    leftPaddleY = readPlayerPaddleY();
                } else {
                    updateAiPaddle(leftPaddleY, ballVx < 0.0f, leftBotAimOffset, false, BOT_MAX_SPEED_Y);
                }
                updateAiPaddle(rightPaddleY, ballVx > 0.0f, rightBotAimOffset, rightBotPredictive, rightBotSpeedY);
                renderPongCourt(now);
                break;
            }

            case GameState::GAME_OVER:
                renderGameOverScreen();
                break;
        }
    }
}
