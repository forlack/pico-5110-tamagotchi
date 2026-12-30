"""One-page wire list: the ESP's pads and every wire's ends and cut length, straight from wiring.py.
  ~/.local/venvs/cad/bin/python soldering.py     (writes soldering.pdf, Letter; needs chromium)
"""
import subprocess
import tempfile
from pathlib import Path

import wiring as w

CUT = {n: v[2] for n, v in w.cut_list().items()}
M = "&#8722;"

# wire, from, to an ESP pad, name on the drawing
ESP = [("tft_GND", "Screen GND", "GND", "Screen GND"), ("tft_VCC", "Screen VCC", "3V3", "Screen VCC"),
       ("tft_SCL", "Screen SCL", "D8", "Screen SCL"), ("tft_SDA", "Screen SDA", "D10", "Screen SDA"),
       ("tft_RES", "Screen RES", "D6", "Screen RES"), ("tft_DC", "Screen DC", "D4", "Screen DC"),
       ("tft_CS", "Screen CS", "D5", "Screen CS"),
       ("pot_3V3", "Pot, 3V3 leg", "3V3", "Pot"), ("pot_wiper", "Pot, middle leg (D1)", "D1", "Pot middle"),
       ("pot_GND", "Pot, GND leg", "GND", "Pot"), ("buzzer", "Buzzer +", "D7", "Buzzer +"),
       ("button_right", "START button (right), D0 leg", "D0", "START"),
       ("button_left", "SELECT button (left), D3 leg", "D3", "SELECT")]
# wire, from, to
OTHER = [("gnd_b", "START button, GND leg", "SELECT button, GND leg"), ("gnd_c", f"Buzzer {M}", "SELECT button, GND leg"),
         ("gnd_a", "SELECT button, GND leg", f"Switch OUT {M}"), ("out_a", "Switch OUT +", "ESP BAT +"),
         ("out_b", f"Switch OUT {M}", f"ESP BAT {M}"), ("bat_b", f"Battery {M}", f"Switch IN {M}"), ("bat_a", "Battery +", "Switch IN +")]
JUMPER = ("tft_BLK", "Screen BLK", "Screen VCC")


def rows():
    r = [(n, a, f"ESP {pad}") for n, a, pad, _ in ESP]
    return r[:7] + [JUMPER] + r[7:] + OTHER


def check():
    """The sheet must use every modelled wire once, on the pad the model uses."""
    assert sorted(r[0] for r in rows()) == sorted(w.W)
    z = {**w.LEFT, **w.RIGHT}
    for n, _, pad, _ in ESP:
        x, _, zz = w.W[n][-1]
        assert abs(zz - z[pad]) < 1e-6 and (x > 0) == (pad in w.RIGHT), n


def xiao_svg():
    """Underside, USB up: the 5V side is on the left."""
    use = {}
    for _, _, pad, name in ESP:
        use.setdefault(pad, []).append(name)
    left = ["5V", "GND", "3V3", "D10", "D9", "D8", "D7"]
    right = ["D0", "D1", "D2", "D3", "D4", "D5", "D6"]
    s = ['<svg viewBox="0 0 440 250" width="112mm">',
         '<rect x="130" y="20" width="180" height="222" rx="16" fill="#eee" stroke="#000" stroke-width="1.5"/>',
         '<rect x="175" y="4" width="90" height="34" rx="6" fill="#fff" stroke="#000" stroke-width="1.5"/>',
         '<text x="220" y="25" text-anchor="middle" font-size="11">USB-C</text>',
         '<text x="220" y="70" text-anchor="middle" font-size="13" font-weight="700">UNDERSIDE</text>']
    for i in range(7):
        y = 56 + 27 * i
        for pad, x, tx, a, ox, oa in ((left[i], 140, 152, "start", 122, "end"), (right[i], 300, 288, "end", 318, "start")):
            s.append(f'<circle cx="{x}" cy="{y}" r="6" fill="#fff" stroke="#000" stroke-width="1.5"/>')
            s.append(f'<text x="{tx}" y="{y + 4}" text-anchor="{a}" font-size="12" font-weight="700">{pad}</text>')
            style = 'font-weight="700"' if pad in use else 'fill="#666"'
            s.append(f'<text x="{ox}" y="{y + 5}" text-anchor="{oa}" font-size="13" {style}>{" + ".join(use.get(pad, ["empty"]))}</text>')
    s.append('<text x="220" y="136" text-anchor="middle" font-size="12" font-weight="700">BAT</text>')
    for x, sign in ((200, M), (240, "+")):
        dark = sign == "+"
        s.append(f'<rect x="{x - 10}" y="142" width="20" height="34" rx="3" fill="{"#000" if dark else "#fff"}" stroke="#000" stroke-width="1.5"/>')
        s.append(f'<text x="{x}" y="164" text-anchor="middle" font-size="16" font-weight="700" fill="{"#fff" if dark else "#000"}">{sign}</text>')
        s.append(f'<text x="{x}" y="192" text-anchor="middle" font-size="11" font-weight="700">Switch</text>')
        s.append(f'<text x="{x}" y="206" text-anchor="middle" font-size="11" font-weight="700">OUT {sign}</text>')
    return "".join(s) + "</svg>"


def txt(x, y, t, anchor="middle", size=12, bold=True):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}"{" font-weight=\'700\'" if bold else ""}>{t}</text>'


def shape(kind, fill="#fff", **k):
    return f'<{kind} {" ".join(f"{a}=\'{v}\'" for a, v in k.items())} fill="{fill}" stroke="#000" stroke-width="1.5"/>'


def switch_svg():
    """Button side up. Pad positions are not measured: the names on the board decide."""
    s = [txt(110, 14, "POWER SWITCH"), shape("rect", "#eee", x=20, y=24, width=112, height=112),
         shape("rect", "#ccc", x=32, y=60, width=40, height=40), shape("circle", cx=52, cy=80, r=9)]
    for y, name, to in ((40, f"IN {M}", f"Battery {M}"), (64, "IN +", "Battery +"), (96, "OUT +", "ESP BAT +"),
                        (120, f"OUT {M}", f"ESP BAT {M}")):
        s += [shape("circle", cx=121, cy=y, r=5), txt(111, y + 4, name, "end", 10), txt(140, y + 4, to, "start")]
    s += [txt(140, 138, "SELECT GND", "start"), txt(110, 154, "Match the names printed on the board", size=10, bold=False)]
    return '<svg viewBox="0 0 226 160" width="66mm">' + "".join(s) + "</svg>"


def legs(title, body, pins, note):
    """A part with its legs up; pins = (x, where it goes)."""
    s = [txt(75, 12, title)] + [shape("rect", x=x - 3, y=38, width=6, height=24) for x, _ in pins]
    s += [txt(x, 32, t) for x, t in pins] + [body, txt(75, 124, note, size=10, bold=False)]
    return '<svg viewBox="0 0 150 128" width="45mm">' + "".join(s) + "</svg>"


def parts_svg():
    pot = shape("rect", "#ccc", x=30, y=62, width=90, height=48) + shape("circle", cx=75, cy=86, r=14)
    btn = shape("circle", "#ccc", cx=75, cy=86, r=26)
    buz = shape("circle", "#ccc", cx=75, cy=86, r=26) + txt(63, 84, "+", size=16) + txt(87, 84, M, size=16)
    return (legs("POT", pot, ((40, "3V3"), (75, "D1"), (110, "GND")), "shaft facing you, legs up")
            + legs("START", btn, ((55, "D0"), (95, "GND")), "")
            + legs("SELECT", btn, ((55, "D3"), (95, "GND")), "")
            + legs("BUZZER", buz, ((55, "D7"), (95, "GND")), ""))


CSS = """@page{size:letter;margin:9mm 14mm}body{font:11pt/1.2 'Noto Sans','DejaVu Sans',Arial,sans-serif;color:#000;margin:0}
.d{display:flex;justify-content:space-between;align-items:center;margin-bottom:2mm}table{border-collapse:collapse;width:100%}
th{text-align:left;border-bottom:1.5pt solid #000;padding:1mm 2mm}td{border-bottom:.5pt solid #888;padding:.85mm 2mm}
.n{text-align:right;font-weight:700}.c{width:38mm;border-left:.5pt solid #888}"""


def html():
    body = "".join(f"<tr><td>{a}<td>{b}<td class=n>{CUT[n]}<td class=c></tr>" for n, a, b in rows())
    return (f"<!doctype html><html lang=en><meta charset=utf-8><title>Tamagotchi wire list</title><style>{CSS}</style>"
            f"<div class=d>{xiao_svg()}{switch_svg()}</div><div class=d>{parts_svg()}</div><table><tr><th>From<th>To<th class=n>Cut, mm<th class=c>Color</tr>{body}</table></html>")


if __name__ == "__main__":
    check()
    out = Path(__file__).parent / "soldering.pdf"
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "s.html"
        f.write_text(html())
        subprocess.run(["chromium", "--headless", "--disable-gpu", f"--user-data-dir={t}/p", "--no-pdf-header-footer",
                        f"--print-to-pdf={out}", f.as_uri()], check=True, capture_output=True, timeout=50)
    print(out)
