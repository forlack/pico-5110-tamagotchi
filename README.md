# Pico 5110 Tamagotchi & Pong + Pico 5110 Studio

Raspberry Pi Pico 1 (RP2040) + Nokia 5110 LCD (`84×48`, PCD8544) PlatformIO Arduino C++ project **and** **Pico 5110 Studio** — a custom TurboWarp Desktop block-coding studio (Linux & Windows) built specifically for this hardware!

## What's Inside

- `platformio.ini`, `include/config.h`, `src/main.cpp` — RP2040 Arduino C++ firmware (currently running full-screen **Pong** with Potentiometer paddle, Push Button menu/start, Level-Up Predictive Bot, Bot vs Bot mode, motion-stretched 7 Hz ball, and Hardware-PWM piezo SFX).
- `pico-studio/` — Custom **Pico 5110 Studio** desktop app (modified TurboWarp Desktop):
  - **84×48 Nokia 5110 stage** with exact Adafruit GFX coordinates (`0,0` top-left → `83,47` bottom-right).
  - **Stage-only (no sprites)** + **Pico Nokia 5110** extension built in natively (all other extensions removed).
  - **`draw sprite` block** with a clickable **interactive pixel-grid editor** (`width × length`) to flip pixels black/white and save directly into `.sb3` files.
  - Built-in **Pico Hardware Simulator** panel (live `GP25` LED, `GP27` potentiometer slider, `GP14` push button, and `GP11` Web Audio piezo).
- `turbowarp/pico-nokia5110-ext.js` — Standalone TurboWarp custom extension file (if you also want to load it in the web version of TurboWarp).
- `launch-pico-studio.sh` — One-command launcher for Linux.

## Hardware Wiring (Raspberry Pi Pico 1 / RP2040)

The Nokia 5110 header is mounted directly alongside the Pico's left header starting at physical pin 3. **DC is isolated from physical pin 8 (GND) and jumpered to physical pin 11 (GP8).**

| Component / Pin | Pico GPIO | Pico Physical Pin | Notes |
|---|---|---|---|
| LCD `GND` | `GND` | 3 | Direct |
| LCD `BL` | `GP2` | 4 | High-Z `INPUT` (no pulls); backlight disabled |
| LCD `VCC` | `GP3` | 5 | Driven `OUTPUT HIGH` (+ 100 ms stabilize delay) |
| LCD `CLK` | `GP4` | 6 | Software SPI `SCLK` |
| LCD `DIN` | `GP5` | 7 | Software SPI `MOSI` |
| LCD `CE` | `GP6` | 9 | Chip Enable (`CS`) |
| LCD `RST` | `GP7` | 10 | Reset |
| LCD `DC` | `GP8` | 11 | Isolated from pin 8 (GND), jumpered to pin 11 |
| Piezo `+` | `GP11` | 15 | Hardware PWM (other leg to `GND`) |
| Push Button | `GP14` | 19 | `INPUT_PULLUP` (other leg to `GND`) |
| Potentiometer Wiper | `GP27` (`ADC1`) | 32 | Outer legs to **`3V3(OUT)` (pin 36)** & **`AGND` (pin 33)** *(3.3V max!)* |
| Onboard LED | `GP25` | — | 1 Hz heartbeat |

## Running Pico 5110 Studio

### Windows (Easiest!)
Download the latest **`Pico 5110 Studio-*-win.zip`** from this repository's **Releases** page, unzip it, and double-click **`Pico 5110 Studio.exe`**.

### Linux (or building from source)
```bash
cd pico-studio
npm ci --allow-git=all
NODE_OPTIONS=--openssl-legacy-provider npm run webpack:prod
cd ..
./launch-pico-studio.sh
```

## Building & Flashing the Pico Firmware

```bash
pio run -t upload
```

For first-time USB BOOTSEL flashing: hold **BOOTSEL** while plugging in the Pico (`RPI-RP2` drive appears), then run `pio run -t upload` or copy `.pio/build/pico/firmware.uf2` to `RPI-RP2`.

Open USB serial diagnostics (`115200` baud):
```bash
pio device monitor -b 115200
```
