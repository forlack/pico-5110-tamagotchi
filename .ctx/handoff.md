# Handoff
_Updated 2026-12-30 17:15 · claude 5ea090bd · host cachyos · branch main_

## Status
Three rev A carrier boards were ordered from OSH Park on 2026-12-30 (0.8 mm service, 12-21 days plus holiday delays). The case for them
(`pcb_version/`) is ready to print but not printed. The hand-wired version in `cad/` is unchanged.

## Verify
`pcb_version/run.sh`: 0 design-rule errors, 0 unconnected; the case checks only hit where lid screws bite into plastic on purpose (run this session,
before the order; only comments and notes changed since).

## Done
- Order details, what was measured first, and which commit was sent: `pcb_version/README.md`, "Rev A".

## Next steps
1. Print `pcb_version/stl/print_plate_1.stl` and see if the power button slides freely in its tube. Then plate 2: button nuts, upper lid screws.
2. When the boards arrive: solder in the order given in `pcb_version/README.md`, and test on USB before the battery.
3. Hand-wired version: print plate 1 and try the fits listed in `cad/README.md`, then print plate 2.

## Key files
- `pcb_version/README.md`, `pcb_version/case.py`, `pcb_version/dims.py`

## Open questions
- Which side START is on: both versions assume right. It can be swapped in code.
- Not measured yet: where the battery's leads exit, pot thread length, buzzer diameter.
- Not tested: Wi-Fi range with the case closed, charging through the latch.

## Suggestions (not discussed)
- Add the OSH Park prices, limits and plated-slot notes to the shared PCB guide.

<!-- ctx:sessions -->
## Sessions since last handoff
Ran on host `cachyos`. Their transcripts exist only on that machine: elsewhere, this summary is all there is, so don't search for them.
- 2026-12-30 17:15 · claude `5ea090bd` (this session; summarized above) · Tomagotchi enclosure with XIAO S3
<!-- /ctx:sessions -->
