# tamagotchi (Pico 5110)

Raspberry Pi Pico (RP2040) + Nokia 5110 LCD firmware (PlatformIO, env `pico`), plus
**Pico 5110 Studio**, a custom TurboWarp Desktop (`pico-studio/`, `turbowarp/`).
README.md has wiring, build/flash and Studio instructions.

- Firmware: `pio run -e pico` (upload with `-t upload`). Studio: `./launch-pico-studio.sh`.
- Repo: github.com/forlack/pico-5110-tamagotchi (**public**).
- Case (`cad/`): build123d parts in `cad/case.py`, viewer `cad/case.scad`; `cad/README.md` has the checks, hardware and
  assembly. After changing wires or pads in `cad/wiring.py`, rerun `cad/refs.py` and `cad/soldering.py` (the printed sheet).
- Alternative with a small carrier board (`pcb_version/`, KiCad board and its own case; rev A boards ordered 2026-12-30): positions and nets live in
  `pcb_version/dims.py`; the board file is generated, so never edit it by hand. After any change run `pcb_version/run.sh`.
- The case is for a XIAO ESP32-S3 Plus and a 1.54" TFT; the firmware here still targets the Pico and Nokia 5110.
