# TurboWarp Extension for Raspberry Pi Pico + Nokia 5110

Block-code your Raspberry Pi Pico (RP2040) right inside **TurboWarp**, using the TurboWarp stage as a live **84×48 Nokia 5110 LCD** with exact Adafruit GFX coordinates (`(0, 0)` top-left to `(83, 47)` bottom-right), then save the `.sb3` project to convert into C++ firmware and flash to the Pico.

## How to Load in TurboWarp

1. Open **[https://turbowarp.org/editor](https://turbowarp.org/editor)** (or TurboWarp Desktop).
2. Click the **Add Extension** button (bottom-left blue icon).
3. Scroll down and click **Custom Extension**.
4. Choose the **File** tab, select `turbowarp/pico-nokia5110-ext.js`, and check **"Run without sandbox"**.
5. Click **Load**.
   - The TurboWarp stage will automatically resize to **84 × 48** and display the greenish-gray Nokia 5110 LCD!
   - *(Tip: Hide or delete the default Cat sprite so only your LCD pixels are shown.)*

## Hardware Simulator Controls in TurboWarp

| Real Pico Hardware | Pin | TurboWarp Simulator Control |
|---|---|---|
| **Nokia 5110 LCD** (`84×48`) | `GP3–GP8` | Rendered live on the TurboWarp stage (`clear screen` → draw → `update display`) |
| **Potentiometer** | `GP27` (pin 32) | Move mouse **up / down** over the stage (or `Up` / `Down` arrow keys) |
| **Push Button** | `GP14` (pin 19) | Hold **`Space`** key or **click** the stage |
| **Piezo Buzzer** | `GP11` (pin 15) | Live Web Audio 8-bit square-wave synthesizer |
| **Onboard LED** | `GP25` | `set Pico LED [on/off]` block |

## Coordinate System

All drawing blocks match **Adafruit GFX** on the real Nokia 5110:
- **`x`**: `0` (left) → `83` (right)
- **`y`**: `0` (top) → `47` (bottom)
- Always call **`update display`** at the end of each frame to push your drawings to the LCD (just like `display.display()`).

## Converting Your `.sb3` to Real Pico Firmware

1. In TurboWarp, click **File → Save to your computer** (saves a `.sb3` file).
2. Save or drop the `.sb3` file into `/home/chase/Programming/tamagotchi/` (or tell me its path).
3. Tell me to convert & flash it — I'll read `project.json` inside the `.sb3`, translate your blocks into real C++ for the Pico, compile it with PlatformIO, and upload it directly over USB!
