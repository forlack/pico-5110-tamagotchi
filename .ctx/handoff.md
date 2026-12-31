# Handoff
_Updated 2026-12-30 17:04 · claude 5ea090bd · host cachyos · branch main_

## Status
New alternative in `pcb_version/`: a small carrier board (19.9 x 47.2 mm, for OSH Park) and a smaller case to fit it. The design is complete and
under review; nothing is ordered or printed. The hand-wired version in `cad/` is unchanged.

## Verify
`pcb_version/run.sh`: 0 design-rule errors, 0 unconnected; 1111 case checks, the only hits being the four lid screws biting into plastic on purpose
(case checks run this session after the last case change; board checks after the last label change).

## Done
- Carrier board, case, collision checks, viewer and true-size print: `pcb_version/README.md` has the details, soldering order and open points.

## Next steps
1. Before ordering: lay the real screen, ESP and latch on `pcb_version/print-1to1-hp.pdf`, and measure the screen's pins and its back.
2. Measure the current into the screen's BLK pin. 20 mA or less: move the backlight to D9 in `pcb_version/dims.py`. Otherwise leave it.
3. Hand-wired version: print plate 1 and try the fits listed in `cad/README.md`, then print plate 2.

## Key files
- `pcb_version/dims.py`, `pcb_version/board.py`, `pcb_version/case.py`, `pcb_version/README.md`

## Open questions
- Which side START is on: both versions assume right. It can be swapped in code.
- Not measured yet: where the battery's leads exit, pot thread length, buzzer diameter, the latch's hole spacing (12.2 mm from a photo).
- Not tested: Wi-Fi range with the case closed, charging through the latch.

## Suggestions (not discussed)
- Add the OSH Park prices, limits and plated-slot notes to the shared PCB guide.

<!-- ctx:sessions -->
## Sessions since last handoff
Ran on host `cachyos`. Their transcripts exist only on that machine: elsewhere, this summary is all there is, so don't search for them.
- 2026-12-30 17:04 · claude `5ea090bd` (this session; summarized above) · Tomagotchi enclosure with XIAO S3
<!-- /ctx:sessions -->
