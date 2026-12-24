# Tamagotchi case

Iteration on the original Onshape case: same layout and look, thicker walls, thinner body.
Outside 42.4 x 74 x 27.9 mm (the first version was 39 x 64 x 35 mm without a back).

- `case.py` builds the parts: `~/.local/venvs/cad/bin/python case.py`
- `refs.py` places the bought parts from `original/` (the Onshape STEP export, not in git) and runs
  the clearance and assembly checks: `~/.local/venvs/cad/bin/python refs.py`
- `wiring.py` holds the wire routes; run it alone for the wire-to-wire check and cut lengths
- `soldering.pdf` is the sheet to print: connections, cut lengths and order. `soldering.py` makes it from `wiring.py`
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
- 1 x M2 x 4 or x 5: stop below the XIAO
- YR-1006 latch, 15 x 15 mm

## Prepare

- TFT and XIAO headers: pry off the plastic strip, clip the pins to 1.5 mm, solder wires to the stubs.
- Pot: cut the shaft to 5 mm beyond the end of the threaded bushing (4.2 mm off).
- Leads: 28 AWG ribbon cable (1.27 mm pitch, 1 mm thick), 21 wires, routed one by one in `wiring.py`
  (`show_wires` in the viewer). The TFT's 8-way ribbon lies flat behind its board, turns back under the
  tray, splits four and four round the stop screw and runs up between the XIAO and the lid. Keep the pot's
  wires above the ribbon. Cut lengths in `soldering.pdf` let the lid open flat, hinged on
  the buzzer side; fold the spare into the gap between the pot and the buzzer (grey box in the viewer).
- Join the pot's 3.3 V and ground at the XIAO, and the button and buzzer grounds at the latch's OUT-.
- Wiring: battery -> latch IN, latch OUT -> XIAO BAT pads. Switch the latch on to charge.
  On the S3 Plus the BAT pads sit side by side at the end away from the USB, minus on the 5V side
  (the plain S3 differs).
- Solder the XIAO after the tray is in, and the battery last: order in `soldering.pdf`.
- Wi-Fi / Bluetooth antenna: Seeed's film for the XIAO S3 (37.4 x 17.5 mm, 65 mm cable, sizes from the product page)
  sticks uncut in the pocket inside the back. The spare cable folds beside the XIAO, on the buzzer side. The pot's
  metal is 2 mm away, so try the range with the case closed.

## Assembly

1. Case nuts into the corner slots. TFT and buttons into front, then pot, then buzzer.
2. Tilt the tray in under the top posts, then the battery.
3. Back: stick in the antenna and snap its plug onto the XIAO. Drop in the plunger, slide the latch in from the left (switch towards the lid) and hold it with a
   drop of glue. Slide the XIAO up its rails, USB first, and fit the stop screw.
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
