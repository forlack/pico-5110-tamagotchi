# Handoff
_Updated 2026-12-29 22:54 · claude 5ea090bd · host cachyos · branch main_

## Status
The pot's outer legs are now the 3V3 and ground bus, so every XIAO pin and latch pad gets one wire. The one-page sheet was
updated and sent to the printer; earlier printouts are out of date. The case did not change. No print of plate 1 or 2 has been
reported yet.

## Verify
`~/.local/venvs/cad/bin/python cad/refs.py`: exit 0, 0 of 21 wires overlapping; known harmless overlaps, the battery + wire
brushing the stop rib while the XIAO slides in, and a ground wire touching the pot leg it is soldered to (run this session).

## Done
- Bus wiring in `cad/wiring.py`; which wires share a joint is in `cad/README.md`, under Prepare.
- Corrected there: the tray can go in after the XIAO is soldered, so all but the battery can be done on the bench.

## Next steps
1. Print plate 1 and try the fits listed in `cad/README.md`, then print plate 2.

## Key files
- `cad/wiring.py`, `cad/soldering.py`, `cad/case.py`, `cad/README.md`

## Open questions
- Which side START is on: the sheet assumes right. It can be swapped in code.
- Not measured yet: where the battery's leads exit, the latch board's pad positions, pot thread length, buzzer diameter.
- Wi-Fi and Bluetooth range with the case closed: not tested.

<!-- ctx:sessions -->
## Sessions since last handoff
Ran on host `cachyos`. Their transcripts exist only on that machine: elsewhere, this summary is all there is, so don't search for them.
- 2026-12-29 22:54 · claude `5ea090bd` (this session; summarized above) · Tomagotchi enclosure with XIAO S3
<!-- /ctx:sessions -->
