"""Printable soldering sheet: order, connections and cut lengths, straight from wiring.py.
  ~/.local/venvs/cad/bin/python soldering.py     (writes soldering.pdf, two Letter pages; needs chromium)
"""
import subprocess
import tempfile
from pathlib import Path

import wiring as w

GPIO = dict(D0=1, D1=2, D2=3, D3=4, D4=5, D5=6, D6=43, D7=44, D8=7, D9=8, D10=9)
CUT = {n: v[2] for n, v in w.cut_list().items()}
RIBBON = max(v for n, v in CUT.items() if n.startswith("tft_"))
G, V = "ESP GND", "ESP 3V3"

# name, from, pad. In the order they go on the XIAO: the layer nearest the board first
ESP = [("pot_3V3", "Pot, outer leg nearest the screen", "3V3"), ("tft_VCC", "Screen VCC", "3V3"),
       ("pot_GND", "Pot, outer leg nearest the back", "GND"), ("tft_GND", "Screen GND", "GND"),
       ("tft_CS", "Screen CS", "D7"), ("tft_BLK", "Screen BLK (backlight)", "D9"), ("tft_RES", "Screen RES", "D6"),
       ("pot_wiper", "Pot, middle leg", "D2"), ("buzzer", "Buzzer +", "D4"),
       ("tft_SCL", "Screen SCL", "D8"), ("tft_SDA", "Screen SDA", "D10"), ("tft_DC", "Screen DC", "D5"),
       ("button_left", "Left button, inner leg", "D3"), ("button_right", "Right button, inner leg", "D1")]
OTHER = [("gnd_b", "Left button, outer leg", "Right button, outer leg", "1"),
         ("gnd_c", "Left button, outer leg", "Buzzer &minus;", "1"),
         ("gnd_a", "Left button, outer leg", "Switch board OUT &minus;", "3"),
         ("out_a", "Switch board OUT +", "ESP <b>BAT +</b> (underside)", "3"),
         ("out_b", "Switch board OUT &minus;", "ESP <b>BAT &minus;</b> (underside)", "3"),
         ("bat_b", "Battery &minus;", "Switch board IN &minus;", "6"),
         ("bat_a", "Battery +", "Switch board IN +", "6")]


def check():
    """The sheet must list every modelled wire once, on the pad the model uses."""
    names = [e[0] for e in ESP] + [o[0] for o in OTHER]
    assert sorted(names) == sorted(w.W), set(names) ^ set(w.W)
    z = {**w.LEFT, **w.RIGHT}
    for n, _, pad in ESP:
        x, _, zz = w.W[n][-1]
        assert abs(zz - z[pad]) < 1e-6 and (x > 0) == (pad in w.RIGHT), n
    gp = [p for _, _, p in ESP if p in GPIO]
    assert len(gp) == len(set(gp))
    assert dict((n, p) for n, _, p in ESP)["pot_wiper"] not in ("D6", "D7")     # needs ADC1


def esp_rows():
    out = []
    for n, a, pad in ESP:
        g = f"ESP GPIO <span class=line></span>" if pad in GPIO else f"<b>ESP {pad}</b>"
        s = f"<b>{pad}</b> = GPIO {GPIO[pad]}" if pad in GPIO else f"<b>{pad}</b>"
        out.append(f"<tr><td class=box></td><td>{a}</td><td>{g}</td><td>{s}</td><td class=n>{CUT[n]}</td><td></td></tr>")
    return "".join(out)


def other_rows():
    return "".join(f"<tr><td class=box></td><td>{a}</td><td>{b}</td><td class=n>{s}</td><td class=n>{CUT[n]}</td><td></td></tr>"
                   for n, a, b, s in OTHER)


def xiao_svg():
    """Underside, USB up: the 5V side is on the left."""
    use = {}
    for _, a, p in ESP:
        use.setdefault(p, []).append(a.split(",")[0].replace(" (backlight)", "") if "button" not in a else a.split(",")[0])
    left = ["5V", "GND", "3V3", "D10", "D9", "D8", "D7"]
    right = ["D0", "D1", "D2", "D3", "D4", "D5", "D6"]
    s = ['<svg viewBox="0 0 560 262" width="100%">',
         '<rect x="190" y="22" width="180" height="222" rx="16" fill="#eee" stroke="#000" stroke-width="1.5"/>',
         '<rect x="235" y="6" width="90" height="34" rx="6" fill="#fff" stroke="#000" stroke-width="1.5"/>',
         '<text x="280" y="27" text-anchor="middle" font-size="11">USB-C</text>',
         '<text x="280" y="66" text-anchor="middle" font-size="12" font-weight="700">XIAO S3 Plus</text>',
         '<text x="280" y="81" text-anchor="middle" font-size="11">UNDERSIDE</text>']
    for i in range(7):
        y = 58 + 27 * i
        for pad, x, tx, anc, ox, oa in ((left[i], 200, 212, "start", 182, "end"), (right[i], 360, 348, "end", 378, "start")):
            s.append(f'<circle cx="{x}" cy="{y}" r="6" fill="#fff" stroke="#000" stroke-width="1.5"/>')
            s.append(f'<text x="{tx}" y="{y + 4}" text-anchor="{anc}" font-size="11.5" font-weight="700">{pad}</text>')
            t = " + ".join(use.get(pad, ["not used"]))
            col = "#000" if pad in use else "#777"
            s.append(f'<text x="{ox}" y="{y + 4}" text-anchor="{oa}" font-size="11.5" fill="{col}">{t}</text>')
    # pads at 1 mm either side of the middle; spread a little here so they read
    for x, sign, name in ((264, "&#8722;", "BAT &#8722;"), (296, "+", "BAT +")):
        s.append(f'<rect x="{x - 9}" y="168" width="18" height="34" rx="3" fill="{"#fff" if sign != "+" else "#000"}" stroke="#000" stroke-width="1.5"/>')
        s.append(f'<text x="{x}" y="190" text-anchor="middle" font-size="16" font-weight="700" fill="{"#000" if sign != "+" else "#fff"}">{sign}</text>')
    s.append('<text x="280" y="160" text-anchor="middle" font-size="11.5" font-weight="700">BAT</text>')
    s.append('<text x="280" y="218" text-anchor="middle" font-size="10.5">from switch OUT</text></svg>')
    return "".join(s)


def power_svg():
    b = lambda x, wd, t, u: (f'<rect x="{x}" y="14" width="{wd}" height="62" rx="6" fill="#fff" stroke="#000" stroke-width="1.5"/>'
                             f'<text x="{x + wd / 2}" y="41" text-anchor="middle" font-size="13" font-weight="700">{t}</text>'
                             f'<text x="{x + wd / 2}" y="58" text-anchor="middle" font-size="11">{u}</text>')
    s = ['<svg viewBox="0 0 700 92" width="100%">', b(5, 120, "Battery", "3.7 V cell"), b(270, 160, "Power switch", "IN &#160;&#8594;&#160; OUT"),
         b(575, 120, "ESP", "BAT pads")]
    for x0, x1, a, z in ((125, 270, "+ to IN +", "&#8722; to IN &#8722;"), (430, 575, "OUT + to BAT +", "OUT &#8722; to BAT &#8722;")):
        for y, t, wd in ((32, a, 3), (60, z, 1.5)):
            s.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#000" stroke-width="{wd}"/>')
            s.append(f'<text x="{(x0 + x1) / 2}" y="{y - 6}" text-anchor="middle" font-size="11.5">{t}</text>')
    return "".join(s) + "</svg>"


CSS = """@page{size:letter;margin:11mm 13mm}*{box-sizing:border-box}
body{font:10.6pt/1.33 'Noto Sans','DejaVu Sans',Arial,sans-serif;color:#000;margin:0}
h1{font-size:19pt;margin:0 0 1mm}h2{font-size:12.5pt;margin:3.5mm 0 1.2mm;break-after:avoid}p{margin:0 0 1.5mm}
table{border-collapse:collapse;width:100%}th{text-align:left;font-size:9pt;border-bottom:1.5pt solid #000;padding:.6mm 1.5mm}
td{border-bottom:.5pt solid #888;padding:.75mm 1.5mm}.n{text-align:right;white-space:nowrap}th.n{text-align:right}
.box{width:6mm}.box::before{content:"";display:inline-block;width:3.2mm;height:3.2mm;border:1pt solid #000;vertical-align:-.4mm}
.line{display:inline-block;width:14mm;border-bottom:1pt solid #000}
.warn{border:1.5pt solid #000;padding:1.6mm 3mm;margin:2mm 0}.new{break-before:page}
ol{margin:0;padding-left:6mm}li{margin:0 0 1mm}.fig{width:138mm;margin:0 auto}section{break-inside:avoid}"""


def html():
    return f"""<!doctype html><html lang=en><meta charset=utf-8><title>Tamagotchi soldering sheet</title><style>{CSS}</style>
<h1>Tamagotchi soldering sheet</h1>
<p>Lengths are in mm and include stripping 3 mm at each end and slack to open the case. Tick each joint as you go.</p>
<h2>Wires to the ESP</h2>
<div class=fig>{xiao_svg()}</div>
<table><tr><th></th><th>From</th><th>Goes to</th><th>Suggested pad</th><th class=n>Cut (mm)</th><th style="width:21mm">Wire colour</th></tr>{esp_rows()}</table>
<p style="margin-top:1.5mm"><b>GPIO numbers:</b> old pin numbers from another board won't match this one. Easiest is to use the suggested pads and
put those GPIO numbers in the code. If you pick another pad, write it on the line and cut that wire 25 mm longer.
The pot's middle leg can't go on D6 or D7. Go by the names printed on the boards, not by position.</p>
<p><b>Nothing goes to ESP 5V.</b> It has no power when running on the battery.</p>

<h2 class=new>Power and ground wires</h2>
{power_svg()}
<table><tr><th></th><th>From</th><th>Goes to</th><th class=n>Step</th><th class=n>Cut (mm)</th><th style="width:21mm">Wire colour</th></tr>{other_rows()}</table>
<div class=warn><b>Battery last, one wire at a time.</b> Tape over the other bare end. Never let the two battery wires touch, and never
cut both at once. Check + and &minus; with a meter: wire colours on small cells can be wrong.</div>

<h2>Order</h2>
<ol>
<li><b>Parts on the bench.</b> Screen: solder an 8-wire ribbon, {RIBBON} mm long, to its pins; trim each wire to length later. Pot: 3 wires.
Buttons and buzzer: signal wires, then the two short ground links.</li>
<li><b>Into the front half.</b> Screen, buttons, pot, buzzer. Lay the ribbon flat behind the screen, then fit the <b>empty</b> battery tray over it.
The tray has to go in before the ESP is soldered on.</li>
<li><b>Switch to ESP.</b> Solder OUT + and OUT &minus; to the BAT pads under the ESP, before other wires cover them. Then the ground wire
from the left button to OUT &minus;.</li>
<li><b>ESP.</b> Tape it on a piece of card over the empty tray, underside up, USB at the top. Solder the wires in the order of the table on page 1.
Two wires share 3V3 and two share GND: twist each pair and solder it once.</li>
<li><b>Test on USB, no battery yet.</b> First, with a meter: no beep between 3V3 and GND, or between BAT + and BAT &minus;.
Then plug in USB and try the screen, both buttons, the pot and the buzzer.</li>
<li><b>Battery.</b> Unplug USB. Solder battery &minus; to IN &minus;, then battery + to IN +. Press the switch: the ESP should run without USB. Switch it off.</li>
<li><b>Close it up.</b> Battery into the tray. Stick the antenna in the pocket inside the back: <b>don't trim it</b>. Snap its
plug onto the ESP. Plunger, switch board and ESP into the back, then the small stop screw. Fold the spare antenna cable beside the ESP,
on the buzzer side. Open and close the case like a book,
hinged on the <b>buzzer side</b>. Fold the other spare wire between the pot and the buzzer. Nothing should be pinched.</li>
</ol>
<p style="margin-top:2mm"><b>To charge:</b> plug in USB with the power switch <b>on</b>. <b>Antenna:</b> try Wi-Fi and Bluetooth with the case closed before gluing anything.</p>
</html>"""


if __name__ == "__main__":
    check()
    out = Path(__file__).parent / "soldering.pdf"
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "s.html"
        f.write_text(html())
        subprocess.run(["chromium", "--headless", "--disable-gpu", f"--user-data-dir={t}/p", "--no-pdf-header-footer",
                        f"--print-to-pdf={out}", f.as_uri()], check=True, capture_output=True, timeout=50)
    print(out)
