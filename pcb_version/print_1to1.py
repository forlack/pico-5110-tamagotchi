"""True-size sheet of both board sides, to lay the real parts on before ordering:  python3 print_1to1.py [scale]
Measure the printed 50 mm ruler. The HP LaserJet here prints about 1.7 % small: use 1.0173 for it (see ~/Programming/PCB.md)."""
import subprocess
import sys
import tempfile
from pathlib import Path
import dims as d

H = Path(__file__).parent
B = H / "tamagotchi-carrier.kicad_pcb"
k = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
w, h = 2 * d.BX + 0.1, d.BZ1 - d.TONGUE[1] + 0.1
with tempfile.TemporaryDirectory() as t:
    pics = []
    for side, extra in (("F", []), ("B", ["--mirror"])):
        f = Path(t) / f"{side}.svg"
        subprocess.run(["kicad-cli", "pcb", "export", "svg", "--mode-single", "--page-size-mode", "2", "--exclude-drawing-sheet", "--black-and-white",
                        "--drill-shape-opt", "2", "-l", f"{side}.Mask,{side}.SilkS,{side}.Fab,Edge.Cuts", *extra, "-o", str(f), str(B)], check=True, capture_output=True)
        pics.append(f.name)
    ticks = "".join(f'<div style="position:absolute;left:{i * k}mm;height:{4 if i % 10 == 0 else 2}mm;border-left:.2mm solid"></div>' for i in range(51))
    page = Path(t) / "p.html"
    page.write_text(f"""<meta charset=utf-8><style>@page{{size:letter;margin:15mm}}body{{font:10pt sans-serif}}img{{width:{w * k}mm;height:{h * k}mm;margin:4mm 14mm 0 0}}
td{{vertical-align:top}}</style><h3>Tamagotchi carrier board, true size</h3><p>The ruler must measure 50 mm.</p><div style="position:relative;height:6mm">{ticks}</div>
<table><tr><td>Screen side<br><img src="{pics[0]}"><td>ESP side<br><img src="{pics[1]}"></table>
<p>Lay on it: the screen's 8 pins, the ESP's 14 pins (USB at the top), and the latch's four corner holes.</p>""")
    subprocess.run(["chromium", "--headless", "--disable-gpu", f"--user-data-dir={t}/c", "--no-pdf-header-footer", f"--print-to-pdf={H / 'print-1to1.pdf'}", page.as_uri()],
                   check=True, capture_output=True, timeout=50)
