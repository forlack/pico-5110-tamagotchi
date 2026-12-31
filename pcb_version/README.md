# Tamagotchi with a carrier board (alternative version)

Same screen, ESP, pot, buttons, buzzer, latch and battery as the hand-wired case in `../cad`, which this doesn't touch.
A small board replaces most of the wiring. **Three rev A boards ordered 2026-12-30; nothing is printed or tested yet.**

| | Hand-wired | This |
|---|---|---|
| Case | 42.4 x 74 x 27.9 mm | 42.4 x 68.3 x 25.8 mm |
| Wires to cut | 21 | 11 short ones: buttons 4, pot 3, buzzer 2, battery 2 |

Board: 19.9 x 47.2 mm, 2 layers, all through-hole. **Order OSH Park's "2oz 0.8mm" service, not the default 1.6 mm:** the screen's 2.5 mm pins are too
short for the thicker one. Both list $5 per square inch for three copies (December 2026), so $7.25 at rev A; this one ships in 12-21 days. They take `tamagotchi-carrier.kicad_pcb` directly.

## Files

- `dims.py`: every shared position, and the nets (the firmware's pin list). Change things here
- `board.py`: makes the board, routing included (`python3 board.py`, about 40 s: it tries 48 routings and keeps the one with the fewest vias), then `./drc.sh` for the design-rule check and pictures. `./run.sh` rebuilds and checks everything
- `case.py`: makes the printed parts (`~/.local/venvs/cad/bin/python case.py`), then `check.py` for collisions and assembly moves
- `assembly.scad`: viewer. `print_1to1.py`: true-size sheet of the board
- `check.py` needs the bought-part models in `../cad/original`

## Rev A, ordered 2026-12-30

OSH Park, three boards, "2 oz copper, 0.8mm thickness" ticked in the cart, $7.25 before shipping. The file is
`tamagotchi-carrier.kicad_pcb` as of commit `7f90f82`; their preview matched it, slots included. Measured first and good: the screen's pins, the
back of the screen, and the latch's holes. After Dark (black) was considered but only comes in 1.6 mm. If a hole, outline or net in `dims.py`
changes from here on, raise `REV` in `board.py`: the case has to keep fitting the boards that were ordered.

## Before ordering another

1. Print `print-1to1.pdf` at 100 % (`print-1to1-hp.pdf` on the HP LaserJet, which prints 1.7 % small), measure its ruler, and lay the real screen, ESP and latch on it. The latch's holes should be about 12.2 mm
   apart, centre to centre.
2. Check that nothing on the back of the screen stands more than 1.2 mm: the board sits 1.4 mm behind it.
3. Measure the screen's pins from its board: 2.4 mm at least (1.4 mm gap + 0.8 mm board).

## Soldering order (it matters)

1. ESP: 0.5 mm of insulating tape under it (Kapton layers or thin foam), clear of its edges and battery pads. USB up, parts facing out.
   Don't sit it right on the board: its metal USB socket would touch the screen's four middle pins.
   - Pins on (trimmed to 2.5 mm): solder them from the screen side.
   - Pins removed: hold it square on the long pads and solder each pad to the ESP's edge from outside.

   Then, from the screen side, fill the two **ESP BAT** slots: hold the iron on the ESP's pad through the slot and feed solder until it joins.
   This must be done before the screen goes on. Check there is no short between + and -.
2. Latch: flat on the ESP side, button end up. Solder through its four corner holes.
3. Stick 1.6 mm (1/16 in) foam tape, which squeezes to 1.4, on the screen side, behind the latch. It takes the push of the power button.
4. Trim any tails on the screen side that stand more than 1 mm, the ESP's pins included.
5. Trim 3.2 mm off the pot's three legs (1.3 mm stays above the strip they sit in; cutting more hits the pot) and wire them. Screen into the
   case first (M2 screws and nuts, the lower one under the pot straight into the plastic), then buttons and pot.
6. Board onto the screen's pins, then the M2 x 5 through its tab. Solder the pins on the ESP side. The middle four sit under the USB socket: heat their long pads
   from the top edge. Trim the pins flush and put tape between them and the USB socket.
7. Buzzer into its recess, turned so its legs sit one behind the other (front to back), cut to about 1 mm, then all short wires by the names on the board.
8. Test on USB. Battery last, one wire at a time: **CELL+** and **CELL-**, never the ESP BAT holes.

## What holds the board

One M2 x 5 through the tab at the bottom, into a post just below the screen, and the screen's eight joints at the top. The foam tape behind the
latch only backs it up when the power button is pressed. The latch hangs on its four solder joints.

## Buttons

Push the thin skin out of both button holes. The nuts sit flush in hex pockets that stop them turning: hold the nut in and turn the button
from the inside, before its wires go on.

## Power, charging, backlight

- Battery -> latch -> ESP. Off cuts the battery completely, so no sleep code is needed. The latch was kept for that reason, over a smaller board
  that would rely on deep sleep.
- To charge: switch on, then plug in USB. The charger is inside the ESP, behind the switch, so a cell that is switched off barely charges. The ESP
  runs from USB either way. Switch off after unplugging. The ESP's own red light flashes while charging and goes out when full (Seeed's wiki).
- The backlight (BLK) is on 3V3, always lit. It could move to D9 to be dimmed in code: first measure the current into BLK. 20 mA or less can
  come straight from an ESP pin; more needs a transistor.

## Closing it

Tape over the pot's legs: the battery sits 0.4 mm away. Tray, then battery. Antenna film into the pocket in the back. Plunger into its tube, back on, four M2 x 8:
the lower two go into nuts (slide them into their slots first), the upper two straight into the plastic. A 1.5 mm foam pad behind the battery stops it
rattling.

Print: plate 1 (back, plunger, knob) about 26 min and 8 g, plate 2 (front, tray) about 1 h and 22 g, PETG, no supports. The nut
slots, knob bore, screw pilot and lid gap are the fit-tested values from `../cad`. **New and untested:** the
plunger's long tube, the hex pockets for the button nuts and the two upper screws. Plate 1 has the plunger and its tube: try them before plate 2.

## Not certain

- Whether the latch switches the + or the - side. It looks like + in the photo; the board keeps the cell's - apart from ground, so either works.
  Charging back through the latch is not tested.
- Wi-Fi and Bluetooth range: the film is 1.6 mm from the pot's metal.
- A USB plug with a moulding thicker than about 6.2 mm may touch the board's top edge.
- No schematic: the nets come from `dims.py` and were checked against the pin list, not against a drawn circuit.
