#pragma once

#include <Arduino.h>
#include <stdint.h>

// ============================================================================
// Nokia 5110 (PCD8544) Pin Assignments (Raspberry Pi Pico 1 / RP2040)
// Mounted alongside the left header starting at physical pin 3 (GND).
// DC is isolated from physical pin 8 (GND) and jumpered to physical pin 11.
// ============================================================================
constexpr uint8_t PIN_LCD_BL  = 2;  // Physical pin 4  (High-Z input, no pulls; backlight unused)
constexpr uint8_t PIN_LCD_VCC = 3;  // Physical pin 5  (Output HIGH to power LCD)
constexpr uint8_t PIN_LCD_CLK = 4;  // Physical pin 6  (Software SPI SCLK)
constexpr uint8_t PIN_LCD_DIN = 5;  // Physical pin 7  (Software SPI MOSI / DIN)
constexpr uint8_t PIN_LCD_CE  = 6;  // Physical pin 9  (Chip Enable / CS)
constexpr uint8_t PIN_LCD_RST = 7;  // Physical pin 10 (Reset)
constexpr uint8_t PIN_LCD_DC  = 8;  // Physical pin 11 (Data/Command, jumpered from pin 8)

// Onboard heartbeat LED (GP25 on original Raspberry Pi Pico 1)
#ifdef LED_BUILTIN
constexpr uint8_t PIN_HEARTBEAT_LED = LED_BUILTIN;
#else
constexpr uint8_t PIN_HEARTBEAT_LED = 25;
#endif

// ============================================================================
// Peripherals: Piezo, Potentiometer (Paddle), Push Button (Start / Restart)
// ============================================================================
constexpr uint8_t PIN_PIEZO  = 11;  // Physical pin 15 (Hardware PWM to piezo + GND)
constexpr uint8_t PIN_BUTTON = 14;  // Physical pin 19 (INPUT_PULLUP, other leg to GND)
constexpr uint8_t PIN_POT    = 27;  // Physical pin 32 (GP27 / ADC1 wiper, 3V3 & AGND)

// Set true if turning the potentiometer moves the paddle in the opposite direction
constexpr bool POT_INVERT_AXIS = false;

// ============================================================================
// Display Configuration
// ============================================================================
constexpr uint8_t LCD_CONTRAST = 64;    // Adjustable contrast (0-127, typical 50-70)
constexpr uint8_t LCD_BIAS     = 0x04;  // PCD8544 bias value (default 0x04)
constexpr uint8_t LCD_ROTATION = 0;     // 0 = 0 deg, 1 = 90 deg, 2 = 180 deg, 3 = 270 deg

// Delay after enabling GP3 (LCD VCC) before initializing the PCD8544
constexpr uint32_t LCD_POWER_STABILIZE_MS = 100;

// ============================================================================
// Timing Configuration (Non-blocking millis() intervals)
// ============================================================================
constexpr uint32_t DISPLAY_FRAME_INTERVAL_MS = 67;   // ~15 FPS paddle & display refresh
constexpr uint32_t BALL_STEP_START_MS        = 150;  // Slow starting ball tick (~6.7 Hz)
constexpr uint32_t BALL_STEP_MIN_MS          = 75;   // Fastest rally ball tick (~13.3 Hz)
constexpr uint32_t BALL_STEP_DEC_MS          = 8;    // Speed-up per paddle hit (ms)
constexpr uint32_t HEARTBEAT_INTERVAL_MS     = 500;  // Toggle LED every 500 ms (1 Hz blink)
constexpr uint32_t BUTTON_DEBOUNCE_MS        = 35;   // Debounce window for push button

// ============================================================================
// USB Serial Diagnostics Configuration
// ============================================================================
constexpr uint32_t SERIAL_BAUD_RATE       = 115200;
constexpr uint32_t SERIAL_WAIT_TIMEOUT_MS = 1500;  // Max time to wait for USB CDC host

// ============================================================================
// Pong Gameplay Configuration (Full 84x48 Screen)
// ============================================================================
constexpr uint8_t  PONG_WIN_SCORE     = 5;
constexpr int16_t  PADDLE_WIDTH       = 2;
constexpr int16_t  PADDLE_HEIGHT      = 12;
constexpr int16_t  PLAYER_PADDLE_X    = 2;
constexpr int16_t  BOT_PADDLE_MARGIN  = 4;     // Distance from right edge
constexpr int16_t  BALL_SIZE          = 4;     // Crisp 4x4 px Pong ball head
constexpr uint8_t  BALL_SUBSTEPS      = 3;     // Physics substeps per ball tick (prevents tunneling)
constexpr float    BALL_START_SPEED_X = 0.75f; // Per substep (~2.25 px/tick at 150ms = calm start)
constexpr float    BALL_MAX_SPEED_X   = 1.85f; // Per substep (~5.55 px/tick at 75ms = fast rally!)
constexpr float    BALL_SPEED_INC_X   = 0.10f; // Per substep speed increase on each paddle hit
constexpr float    BALL_MAX_SPEED_Y   = 1.15f;
constexpr float    BOT_MAX_SPEED_Y       = 1.25f; // Base AI paddle speed (LVL 1 & LVL 2)
constexpr float    BOT_LEVEL_SPEED_INC_Y = 0.20f; // Extra AI paddle speed per level from LVL 3+
constexpr float    BOT_LEVEL_SPEED_MAX_Y = 2.50f; // Cap on AI paddle speed
constexpr float    BOT_DEADBAND_PX       = 2.0f;
constexpr uint32_t SERVE_PAUSE_MS     = 650;
