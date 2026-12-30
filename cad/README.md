# Tamagotchi case

Iteration on the original Onshape case: same layout and look, thicker walls, thinner body.
Outside 42.4 x 74 x 27.9 mm (the first version was 39 x 64 x 35 mm without a back).

- `case.py` builds the parts: `~/.local/venvs/cad/bin/python case.py`
- `refs.py` places the bought parts from `original/` (the Onshape STEP export, not in git) and runs
  the clearance and assembly checks: `~/.local/venvs/cad/bin/python refs.py`
- `wiring.py` holds the wire routes; run it alone for the wire-to-wire check and cut lengths
- `soldering.pdf` is the one-page sheet to print, made by `soldering.py` from `wiring.py`: pads and legs drawn, then every wire
  (from, to, cut length, color blank). Keep it that short: a two-page step-by-step guide was confusing to work from
- `case.scad` is the viewer: `QT_QPA_PLATFORM=xcb openscad case.scad`, views in the Customizer

## Printed parts (no supports)

| Part | Bed face | Holds |
|---|---|---|
| front | front face | TFT, buttons, pot, buzzer, case nuts |
| tray | screen side | battery, off the TFT's solder joints |
| back | back face | XIAO (USB-C out of the top), antenna and power latch |
| plunger | flange | presses the latch, flush with the back |
| knob | wall side | the original knob's flutes and pointer fin, no skirt, 16 mm body, 6.7 mm off the wall (was 15) |

0.20 mm layers, 3 walls, 15-20 % infill.

Print order:

0. `stl/fit_test.stl` (from `fit_test.py`): one small piece per fit, about 23 min and 3 g. Same filament and settings as the
   case. If a fit is off, change its value in `case.py`, rerun `case.py` and `fit_test.py`, and reprint just that piece.

   | Piece | Try | Should be | Value: if tight / if loose |
   |---|---|---|---|
   | wide rails, 0.1 | XIAO, sliding in from the end | slides by hand, no rattle | `SLIDE` up / down |
   | narrow rails, 0.1 | latch board, button towards the base | same | `SLIDE` up / down (`SLIDE_T` or `LAT_T` for its thickness) |
   | flat corner 0.2 on corner 4.3 | close them, corners lined up | drops in without force | `BOSS_GAP` up / down |
   | corner 4.3 | M2 nut into the slot, then M2 x 8 through the flat corner | nut slides in and doesn't spin | `NUT_AF` up / down |
   | ring 6.2 | pot shaft, slot on the bar | pushes on, stays put | `KNOB_BORE` up / down |
   | post .75 | M2 screw, by hand | cuts a thread and holds, no split | `TFT_PILOT` up / down |

   Printed 2026-12-24: corner, nut, knob ring and M2 post good as they are. Both rails a little loose at 0.2 per side,
   so `SLIDE` went to 0.1 and the thickness play (`SLIDE_T`) to 0.15; the new values are not printed yet.

   With calipers: pot thread length (7 assumed) and buzzer diameter (12.0 assumed).
1. `stl/print_plate_1.stl`: back, plunger, knob. About 36 min and 10 g (PETG, A1 mini, sliced estimate).
   Try these before plate 2: the XIAO slides up its rails, the latch slides in and the plunger clicks it, the antenna
   lies flat in its pocket, and the knob pushes onto the pot shaft.
2. `stl/print_plate_2.stl`: front, tray. About 1 h 13 min and 25 g.
   Check that the back's corner blocks drop into the front and the screws reach their nuts.

## Hardware

All screws are **M2** (the TFT board's holes are 2.34 mm, so M2.5 does not fit). Holes 2.4, nut slots 4.3 AF x 2.0.
Add a dab of glue to the nuts so they stay put.

- 4 x M2 x 8 + nuts: case, from the back
- 3 x M2 x 8 + nuts: TFT. The fourth, beside the pot, is M2 x 6 cutting into the front face (no nut:
  the pot is behind it)
- 1 x M2 x 5: stop below the XIAO. It bottoms out with the head across the board's edge: don't force it
- YR-1006 latch, 15 x 15 mm

## Prepare

- TFT and XIAO headers: pry off the plastic strip, clip the pins to 1.5 mm, solder wires to the stubs.
- Pot: cut the shaft to 5 mm beyond the end of the threaded bushing (4.2 mm off).
- Leads: 28 AWG ribbon cable (1.27 mm pitch, 1 mm thick), 21 wires, routed one by one in `wiring.py`
  (`show_wires` in the viewer). The TFT's ribbon lies flat behind its board and turns back under the
  tray. VCC and GND go to the pot; the five signals split round the stop screw and run up between the XIAO and the lid. Keep the pot's
  wires above the ribbon. Cut lengths in `soldering.pdf` let the lid open flat, hinged on
  the buzzer side; fold the spare into the gap between the pot and the buzzer (grey box in the viewer).
- Pins: screen SCL D8, SDA D10, RES D6, DC D4, CS D5; START (right) D0, SELECT (left) D3; pot wiper D1; buzzer D7.
  D2 and D9 are free. The screen's BLK is jumpered to its VCC, so the backlight is always on.
  Buttons switch to ground: use `INPUT_PULLUP`, pressed reads `LOW`. Which side is START is assumed; swap D0 and D3 in code if not.
- The pot's outer legs are the 3V3 and ground bus: the screen's VCC and GND and the buzzer's - go there, with one wire each on
  to the XIAO's 3V3 and GND. The buttons' grounds chain to the buzzer's -. Twist each group and solder it in one go.
- Wiring: battery -> latch IN, latch OUT -> XIAO BAT pads. Switch the latch on to charge.
  On the S3 Plus the BAT pads sit side by side at the end away from the USB, minus on the 5V side
  (the plain S3 differs).
- Lay the wires flat under the XIAO and out past its bottom edge: it slides into its rails with them attached.
- Everything but the battery can be soldered on the bench. To fit the tray, hang the XIAO out past the bottom edge: the wires only pass
  under the tray. Test on USB, then solder the battery last, one wire at a time.
- Wi-Fi / Bluetooth antenna: 40 x 20 mm film (measured; its 65 mm cable is from Seeed's product page)
  sticks uncut in the pocket inside the back. The spare cable folds beside the XIAO, on the buzzer side. The pot's
  metal is 2 mm away, so try the range with the case closed.

## Assembly

1. Case nuts into the corner slots. TFT and buttons into front, then pot, then buzzer.
2. Tilt the tray in under the top posts, then the battery.
3. Back: stick in the antenna and snap its plug onto the XIAO. Drop in the plunger, slide the latch in from the left (switch towards the lid) and hold it with a
   drop of glue. Slide the XIAO up its rails, USB first, with its wires trailing out of
   the bottom edge on both sides of the screw post, and fit the stop screw.
4. Close with M2 x 8. Press on the knob.

## Walls and fits, original to now

| Where | Was | Now |
|---|---|---|
| Nut pocket to outside | 0.69 | 1.6 |
| Screw hole to inside of the corner post | 0.8 | 1.4 |
| Pot mounting wall | 1.15 | 2.0 |
| Grille webs | about 0.5 | about 1.3 |
| Pot hole (M7) | 7.0 | 7.4 |
| Pot anti-rotation slot | 3 wide, 6.6-8.6 from the axis, 3 deep | same place and size, now hidden inside |
| Buzzer recess (12.0 buzzer) | 12.0 | 12.4 |

Not print-tested. Measure first: battery (25 x 35 x 6 assumed), latch PCB thickness (1.6 assumed),
length of the pot's bushing (7 mm assumed).
