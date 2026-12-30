# Handoff
_Updated 2026-12-29 22:26 · claude 5ea090bd · host cachyos · branch main_

## Status
The wiring model and soldering guide now use the firmware's real pins, and the new two-page guide is printed. Older printouts
have different pins and tag numbers. The case itself did not change. No print of plate 1 or 2 has been reported yet.

## Verify
`~/.local/venvs/cad/bin/python cad/refs.py`: exit 0, 0 of 21 wires overlapping, only known harmless overlaps plus the battery +
wire brushing the stop rib while the XIAO slides in (run this session).

## Done
- Pin map, backlight jumper and button wiring: `cad/README.md`, under Prepare.
- Ground on the buttons and piezo, and 3V3 / ground on the pot's outer legs, confirmed to match the guide.

## Next steps
1. Print plate 1 and try the fits listed in `cad/README.md`, then print plate 2.

## Key files
- `cad/wiring.py`, `cad/soldering.py`, `cad/case.py`, `cad/README.md`

## Open questions
- Which side START is on: the guide assumes right. It can be swapped in code.
- Not measured yet: where the battery's leads exit, the latch board's pad positions, pot thread length, buzzer diameter.
- Wi-Fi and Bluetooth range with the case closed: not tested.

<!-- ctx:sessions -->
## Sessions since last handoff
Ran on host `cachyos`. Their transcripts exist only on that machine: elsewhere, this summary is all there is, so don't search for them.
- 2026-12-29 22:26 · claude `5ea090bd` (this session; summarized above) · Tomagotchi enclosure with XIAO S3
<!-- /ctx:sessions -->
