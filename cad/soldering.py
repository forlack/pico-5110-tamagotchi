"""Printable soldering sheet: connections and cut lengths in working order, straight from wiring.py.
  ~/.local/venvs/cad/bin/python soldering.py     (writes soldering.pdf, Letter; needs chromium)
"""
import subprocess
import tempfile
from pathlib import Path

import case as c
import wiring as w

GPIO = dict(D0=1, D1=2, D2=3, D3=4, D4=5, D5=6, D6=43, D7=44, D8=7, D9=8, D10=9)
CUT = {n: v[2] for n, v in w.cut_list().items()}
RIBBON = max(v for n, v in CUT.items() if n.startswith("tft_"))

# tag, wire, part, leg, pad. Tags follow the order they go on the ESP: the layer nearest the board first
ESP = [("1", "pot_3V3", "Pot", "outer leg nearest the screen", "3V3"), ("2", "tft_VCC", "Screen", "VCC", "3V3"),
       ("3", "pot_GND", "Pot", "outer leg nearest the back", "GND"), ("4", "tft_GND", "Screen", "GND", "GND"),
       ("5", "tft_CS", "Screen", "CS", "D7"), ("6", "tft_BLK", "Screen", "BLK", "D9"), ("7", "tft_RES", "Screen", "RES", "D6"),
       ("8", "pot_wiper", "Pot", "middle leg", "D2"), ("9", "buzzer", "Buzzer", "+", "D4"),
       ("10", "tft_SCL", "Screen", "SCL", "D8"), ("11", "tft_SDA", "Screen", "SDA", "D10"), ("12", "tft_DC", "Screen", "DC", "D5"),
       ("13", "button_left", "Left button", "inner leg", "D3"), ("14", "button_right", "Right button", "inner leg", "D1")]
POWER = {"A": "gnd_b", "B": "gnd_c", "C": "gnd_a", "D": "out_a", "E": "out_b", "F": "bat_b", "G": "bat_a"}
MINUS = "&#8722;"


def check():
    """The sheet must use every modelled wire once, on the pad the model uses."""
    assert sorted([x[1] for x in ESP] + list(POWER.values())) == sorted(w.W)
    z = {**w.LEFT, **w.RIGHT}
    for _, n, _, _, pad in ESP:
        x, _, zz = w.W[n][-1]
        assert abs(zz - z[pad]) < 1e-6 and (x > 0) == (pad in w.RIGHT), n
    gp = [x[4] for x in ESP if x[4] in GPIO]
    assert len(gp) == len(set(gp))
    assert next(x[4] for x in ESP if x[1] == "pot_wiper") not in ("D6", "D7")     # needs ADC1


def table(head, rows):
    h = "".join(f"<th{' class=n' if x.endswith("mm") else ''}>{x}</th>" for x in head)
    r = "".join("<tr><td class=box></td>" + "".join(
        f"<td{' class=n' if x.endswith("mm") else ''}>{v}</td>" for x, v in zip(head, row)) + "</tr>" for row in rows)
    return f"<table><tr><th></th>{h}</tr>{r}</table>"


def tag(t):
    return f"<span class=tag>{t}</span>"


def cut(k):
    return CUT[POWER[k]]


def bench_rows(part):
    return [(tag(t), f"{p}, <b>{leg}</b>", CUT[n]) for t, n, p, leg, _ in ESP if part in p]


def esp_rows():
    out = []
    for t, n, p, leg, pad in ESP:
        to = f"<b>{pad}</b>" + (f" &nbsp;(GPIO {GPIO[pad]})" if pad in GPIO else "")
        note = {"1": "twist 1 + 2 together", "2": "one joint with 1", "3": "twist 3 + 4 together", "4": "one joint with 3"}.get(t, "")
        out.append((tag(t), f"{p}, {leg}", f"ESP {to}", CUT[n] if p == "Screen" else "&ndash;", note))
    return out


def do(*items):
    return "<ul class=do>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


def xiao_svg():
    """Underside, USB up: the 5V side is on the left. Numbers are the wire tags."""
    use = {}
    for t, _, _, _, p in ESP:
        use.setdefault(p, []).append(t)
    left = ["5V", "GND", "3V3", "D10", "D9", "D8", "D7"]
    right = ["D0", "D1", "D2", "D3", "D4", "D5", "D6"]
    s = ['<svg viewBox="0 0 400 250" width="100%">',
         '<rect x="110" y="20" width="180" height="222" rx="16" fill="#eee" stroke="#000" stroke-width="1.5"/>',
         '<rect x="155" y="4" width="90" height="34" rx="6" fill="#fff" stroke="#000" stroke-width="1.5"/>',
         '<text x="200" y="25" text-anchor="middle" font-size="11">USB-C</text>',
         '<text x="200" y="66" text-anchor="middle" font-size="13" font-weight="700">UNDERSIDE</text>']
    for i in range(7):
        y = 56 + 27 * i
        for pad, x, tx, a, ox, oa in ((left[i], 120, 132, "start", 102, "end"), (right[i], 280, 268, "end", 298, "start")):
            s.append(f'<circle cx="{x}" cy="{y}" r="6" fill="#fff" stroke="#000" stroke-width="1.5"/>')
            s.append(f'<text x="{tx}" y="{y + 4}" text-anchor="{a}" font-size="12" font-weight="700">{pad}</text>')
            t = ("wires " if len(use.get(pad, [])) > 1 else "wire ") + " + ".join(use[pad]) if pad in use else "leave empty"
            s.append(f'<text x="{ox}" y="{y + 5}" text-anchor="{oa}" font-size="13" {"font-weight=\'700\'" if pad in use else "fill=\'#666\'"}>{t}</text>')
    s.append('<text x="200" y="152" text-anchor="middle" font-size="12" font-weight="700">BAT</text>')
    for x, sign, t in ((184, MINUS, "E"), (216, "+", "D")):
        dark = sign == "+"
        s.append(f'<rect x="{x - 10}" y="158" width="20" height="34" rx="3" fill="{"#000" if dark else "#fff"}" stroke="#000" stroke-width="1.5"/>')
        s.append(f'<text x="{x}" y="180" text-anchor="middle" font-size="16" font-weight="700" fill="{"#fff" if dark else "#000"}">{sign}</text>')
        s.append(f'<text x="{x}" y="208" text-anchor="middle" font-size="13" font-weight="700">{t}</text>')
    return "".join(s) + "</svg>"


class Draw:
    """Outline drawing in case millimetres. flip: seen from the back, so +x is on the left."""

    def __init__(self, x0, x1, z0, z1, flip=False):
        self.x0, self.x1, self.z0, self.z1, self.k, self.s = x0, x1, z0, z1, -1 if flip else 1, []

    def rect(self, x0, x1, z0, z1, fill="#fff", rx=0.0, dash=False, lw=0.35):
        a, b = sorted((self.k * x0, self.k * x1))
        d = ' stroke-dasharray="1.4 1"' if dash else ""
        self.s.append(f'<rect x="{a}" y="{-z1}" width="{b - a}" height="{z1 - z0}" rx="{rx}" fill="{fill}" stroke="#000" stroke-width="{lw}"{d}/>')

    def circ(self, x, z, d, fill="#fff", dash=False):
        q = ' stroke-dasharray="1.2 .9"' if dash else ""
        self.s.append(f'<circle cx="{self.k * x}" cy="{-z}" r="{d / 2}" fill="{fill}" stroke="#000" stroke-width=".35"{q}/>')

    def line(self, *pts, lw=0.35, dash=False):
        q = ' stroke-dasharray="1.4 1"' if dash else ""
        self.s.append(f'<polyline points="{" ".join(f"{self.k * x},{-z}" for x, z in pts)}" fill="none" stroke="#000" stroke-width="{lw}"{q}/>')

    def text(self, x, z, t, size=2.6, bold=False, anchor="middle", fill="#000"):
        self.s.append(f'<text x="{self.k * x}" y="{-z + size * .35}" font-size="{size}" text-anchor="{anchor}" fill="{fill}"{" font-weight=\'700\'" if bold else ""}>{t}</text>')

    def note(self, side, z, x_to, z_to, t):
        """Label outside the drawing, side -1 left or 1 right as printed, with a line to the part."""
        x = self.k * side * (c.X + 3)
        self.line((x, z), (x_to, z_to), lw=0.25)
        self.circ(x_to, z_to, 0.9, "#000")
        for i, row in enumerate(t.split("|")):
            self.text(x + self.k * side * 0.8, z - 3.1 * i, row, 2.6, i == 0, "start" if side > 0 else "end")

    def svg(self):
        return (f'<svg viewBox="{self.x0} {-self.z1} {self.x1 - self.x0} {self.z1 - self.z0}" width="100%">' + "".join(self.s) + "</svg>")


def front_svg():
    """Front half lying on its face: inside view, so left and right swap."""
    d = Draw(-50, 50, c.Z0 - 1, c.Z1 + 4, flip=True)
    d.rect(-c.X, c.X, c.Z0, c.Z1, "#ddd", 1.5)
    d.rect(-c.XI, c.XI, c.ZI0, c.ZI1, "#fff")
    d.rect(-4.8, 4.8, c.ZI1, c.Z1, "#fff")                          # USB slot
    d.rect(-16.1, 16.1, -23.1, 20.6, "#eee")                        # screen board
    for k in range(8):
        x = -8.89 + 2.54 * k
        d.circ(x, 19.16, 1.3, "#000")
        d.line((x, 18.4), (w.PITCH * (k - 3.5), 9), (w.PITCH * (k - 3.5), -7), lw=0.5)
    d.rect(-c.TRAY_X, c.TRAY_X, c.TRAY_Z0, c.TRAY_Z1, "none", 1, dash=True, lw=0.5)
    d.text(0, -12, "SCREEN", 2.8, True)
    d.rect(5.3, c.X_POT, c.POT_Z - 8.5, c.POT_Z + 8.5, "#ccc")
    d.rect(c.X_POT, c.X + 2, c.POT_Z - 3, c.POT_Z + 3, "#ccc")
    d.rect(8.6, 11.4, c.POT_Z + 8.5, c.POT_Z + 15.5, "#fff")
    d.text(9.8, c.POT_Z, "POT", 2.8, True)
    d.rect(-c.XI, -c.XI + 8, c.BUZ_Z - 6, c.BUZ_Z + 6, "#ccc")
    for z in (2.6, -4.5):
        d.rect(-c.XI + 8, -4.2, c.BUZ_Z + z - .4, c.BUZ_Z + z + .4, "#000")
    d.text(-14.2, c.BUZ_Z, "BUZZ", 2.4, True)
    for x, z in c.BTN:
        d.circ(x, z, 9.5, "#ccc")
        for o in (-2.35, 2.35):
            d.rect(x + o - .35, x + o + .35, z - 1.5, z + 1.5, "#000")
    d.text(0, 23, "USB", 2.4)
    d.note(-1, 19, 8.89, 19.16, "Screen pins|at the top")
    d.note(1, 8, -c.TRAY_X, 5, "Battery tray|(dashed), over|the ribbon")
    d.note(-1, -6, 10, c.POT_Z + 14, "Pot legs|point up at|the screen")
    d.note(-1, -20, c.X + 1, c.POT_Z + 1, "Shaft out|this side")
    d.note(1, -16, -5, c.BUZ_Z + 2.6, "Buzzer legs|point to|the middle")
    y = c.BTN[0][1]
    d.note(1, -36, -10.5, y + 3, "LEFT button|wire 13 on the leg|nearer the middle")
    d.note(-1, -36, 10.5, y + 3, "RIGHT button|wire 14 on the leg|nearer the middle")
    return d.svg()


def back_svg():
    """Back cover lying outside down: inside view, buzzer side on the left."""
    d = Draw(-50, 50, c.Z0 - 1, c.Z1 + 4)
    d.rect(-c.X, c.X, c.Z0, c.Z1, "#ddd", 1.5)
    for sx in (-1, 1):
        d.rect(*sorted((sx * 8.4, sx * 11)), 1, 19.5, "#fff")
    x = c.XI_W / 2
    d.rect(-x, x, c.XI_BOT, c.XI_TOP, "#fff", 1.5)
    d.rect(-6.6, 6.6, 4, 14, "#bbb", .5)
    d.rect(-4.5, 4.5, 14.5, c.XI_TOP + 1.6, "#eee", 1)
    d.text(0, 18.5, "USB-C", 2.2, True)
    d.text(0, 10.6, "ESP", 3, True)
    d.text(0, 7, "metal can up", 2)
    d.rect(-6.3, -3.1, .2, 3.4, "#000")
    d.circ(0, c.STOP_Z, 3.8, "#999")
    w_, h, _ = c.ANT
    d.rect(-w_ / 2, w_ / 2, c.ANT_Z - h / 2, c.ANT_Z + h / 2, "#fff")
    d.line((-4.7, .2), (-4.7, -1), (-13, -1), (-13, 8), (-14.5, 8), (-14.5, -2), (-8, -3), (-8, -12), lw=0.8)
    d.text(3, c.ANT_Z, "ANTENNA", 3, True)
    d.rect(c.LAT_X1 - c.LAT, c.LAT_X1, c.PL_Z - c.LAT / 2, c.PL_Z + c.LAT / 2, "#fff")
    d.circ(c.PL_X, c.PL_Z, 9, "none", dash=True)
    for z in (5.6, 3.6, -1.6, -3.8):
        d.circ(-10.9, c.PL_Z + z, 1.3, "#000")
    d.text(-4.6, c.PL_Z + 5.6, "SWITCH", 2.2, True)
    d.text(-4.6, c.PL_Z - 6, "BOARD", 2.2, True)
    d.note(1, 20, 4, c.XI_TOP + .8, "USB at the top")
    d.note(1, 10, 8, 9, "Solder joints|face DOWN,|to the cover")
    d.note(1, -4, 1.2, c.STOP_Z, "Stop screw")
    d.note(-1, 13, -5.4, 2.2, "Antenna plug")
    d.note(-1, 4, -14.5, 3, "Spare cable")
    d.note(1, -34, c.PL_X + 2, c.PL_Z, "Button faces|DOWN, into|the plunger")
    d.note(-1, -31, -10.9, c.PL_Z + 3.6, "Pads on the|buzzer side")
    d.text(-c.X - 1.5, -16, "BUZZER", 2.6, True, "end")
    d.text(-c.X - 1.5, -19, "SIDE", 2.6, True, "end")
    d.text(c.X + 1.5, -16, "POT", 2.6, True, "start")
    d.text(c.X + 1.5, -19, "SIDE", 2.6, True, "start")
    return d.svg()


def switch_svg():
    """Switch board, button side up: pads away from the button."""
    s = ['<svg viewBox="0 0 330 128" width="100%">',
         '<rect x="105" y="8" width="112" height="112" fill="#eee" stroke="#000" stroke-width="1.5"/>',
         '<rect x="118" y="44" width="40" height="40" fill="#ccc" stroke="#000" stroke-width="1.5"/>',
         '<circle cx="138" cy="64" r="9" fill="#fff" stroke="#000" stroke-width="1.5"/>']
    for y, n, t in ((20, "IN", ("F and G", "from battery")), (78, "OUT", ("D and E to ESP,", "C from button"))):
        for i in (0, 1):
            s.append(f'<circle cx="205" cy="{y + 6 + 18 * i}" r="5" fill="#fff" stroke="#000" stroke-width="1.5"/>')
            s.append(f'<text x="226" y="{y + 11 + 15 * i}" font-size="11">{t[i]}</text>')
        s.append(f'<text x="192" y="{y + 19}" text-anchor="end" font-size="12" font-weight="700">{n}</text>')
    s.append('<text x="96" y="60" text-anchor="end" font-size="11" font-weight="700">Button near</text>')
    s.append('<text x="96" y="74" text-anchor="end" font-size="11" font-weight="700">this edge</text></svg>')
    return "".join(s)


CSS = """@page{size:letter;margin:11mm 14mm}*{box-sizing:border-box}
body{font:10.4pt/1.3 'Noto Sans','DejaVu Sans',Arial,sans-serif;color:#000;margin:0}
h1{font-size:19pt;margin:0 0 1mm}h2{font-size:13.5pt;margin:3.5mm 0 1.2mm;padding-top:1.6mm;border-top:2pt solid #000;break-after:avoid}
p{margin:0 0 1.5mm}table{border-collapse:collapse;width:100%;margin:1mm 0 2mm}
th{text-align:left;font-size:9pt;border-bottom:1.2pt solid #000;padding:.5mm 1.5mm}
td{border-bottom:.5pt solid #888;padding:.7mm 1.5mm}.n{text-align:right;white-space:nowrap}tr{break-inside:avoid}
.box{width:7mm}.box::before,.do li::before{content:"";display:inline-block;width:3.3mm;height:3.3mm;border:1pt solid #000;vertical-align:-.4mm}
.do{list-style:none;margin:0 0 1.5mm;padding:0}.do li{padding-left:7mm;margin:0 0 1.1mm}.do li::before{margin-left:-5.5mm;margin-right:2.2mm}
.tag{display:inline-block;min-width:6.5mm;text-align:center;border:1pt solid #000;border-radius:3mm;font-weight:700;font-size:9.5pt;padding:0 1mm}
.stop{border:2pt solid #000;padding:1.5mm 3mm;margin:2mm 0;break-inside:avoid}.new{break-before:page;border-top:0;margin-top:0;padding-top:0}
.two{display:grid;grid-template-columns:1fr 1fr;gap:0 8mm}.pic{width:118mm;margin:0 auto 1.5mm;break-inside:avoid}.side{display:grid;grid-template-columns:78mm 1fr;gap:5mm;align-items:center}.fig{width:100mm;margin:1mm auto}"""


def html():
    lk = [(tag("A"), f"Left button, <b>outer leg</b> &rarr; right button, <b>outer leg</b>", cut("A")),
          (tag("B"), f"Left button, <b>outer leg</b> &rarr; buzzer <b>{MINUS}</b>", cut("B")),
          (tag("C"), "Left button, <b>outer leg</b>. Other end stays loose until step 3", cut("C"))]
    return f"""<!doctype html><html lang=en><meta charset=utf-8><title>Tamagotchi soldering guide</title><style>{CSS}</style>
<h1>Tamagotchi soldering guide</h1>
<p><b>Start here and work down. Don't skip ahead.</b> Tick each box when it's done. Every wire has a tag: put a bit of tape with that number or letter
on the wire's loose end as soon as you solder it. &ldquo;mm&rdquo; is the length to cut; strip 3 mm at each end.</p>
<h2>Before you start</h2>
{do("Screen and ESP: header plastic pulled off, pins clipped to 1.5 mm.", "Pot: shaft cut to 5 mm past the end of the thread.",
    f"Switch board: find the pads marked <b>IN +</b>, <b>IN {MINUS}</b>, <b>OUT +</b> and <b>OUT {MINUS}</b>.",
    f"Battery: check which wire is + with a meter. Colours can be wrong. Tape both ends and put it away until step 6.",
    "Code: use the GPIO numbers in step 4. Pin numbers from another board won't work.")}
<h2>Step 1. Solder wires to the parts, on the bench</h2>
<p><b>Left and right always mean from the front</b> of the finished toy, screen facing you. The buzzer is on the left and the pot on the right.</p>
<p><b>Screen:</b> cut one 8-wire ribbon <b>{RIBBON} mm</b> long and solder it straight across the 8 pins,
in this order. Split the last 15 mm so the wires can spread. If the names printed on the board are in another order, go by the names.</p>
<div class=two>{table(("Tag", "Screen pin"), [(tag(t), f"<b>{leg}</b>") for t, n, p, leg, _ in
    sorted(ESP, key=lambda x: list(w.W).index(x[1])) if p == "Screen"])}
<div>{table(("Tag", "Other parts", "mm"), bench_rows("Pot") + bench_rows("Buzzer") + bench_rows("button"))}</div></div>
<p><b>Ground wires.</b> A, B and C all share the left button's outer leg: twist them together and make one joint.</p>
{table(("Tag", "From and to", "mm"), lk)}

<h2 class=new>Step 2. Put the parts in the front half</h2>
<p>Lay the front half <b>on its face</b>, USB slot at the top. You are looking at the inside,
so <b>left and right are swapped</b>: the left button is on your right.</p>
<div class=pic>{front_svg()}</div>
{do("Case nuts into the four corner slots.", "Screen, with its screws, then buttons, pot and buzzer.",
    "Lay the screen ribbon flat behind the screen, pointing down.", "Fit the <b>empty</b> battery tray over the ribbon. No battery yet.")}
<div class=stop><b>STOP.</b> Is the tray in? It can't go in after the ESP is soldered.</div>
<h2>Step 3. Switch board to ESP</h2>
<p>Turn the ESP <b>underside up, USB at the top</b>, like the picture in step 4 on the next page. BAT {MINUS} is then on the left and BAT + on the right.</p>
{table(("Tag", "From", "To", "mm"), [(tag("D"), "Switch board <b>OUT +</b>", "ESP <b>BAT +</b>", cut("D")),
    (tag("E"), f"Switch board <b>OUT {MINUS}</b>", f"ESP <b>BAT {MINUS}</b>", cut("E")),
    (tag("C"), "Loose end from the left button", f"Switch board <b>OUT {MINUS}</b>, one joint with E", "&ndash;")])}
<div class=side><div class=sw>{switch_svg()}</div><p>C and E share OUT {MINUS}: twist them together and make one joint.<br>
<b>Switch board, button side up.</b> All its wires leave from the edge away from the button. The pads on yours may sit in a different order:
<b>go by the names printed on it.</b></p></div>
<h2 class=new>Step 4. Wires to the ESP</h2>
<p>Tape the ESP on a piece of card over the empty tray, still underside up with USB at the top. Solder in this order, because later wires
cover earlier ones. <b>One wire at a time:</b> find its tag, trim it if a length is shown
(measured from the screen), strip, solder, tick.</p>
<div class=fig>{xiao_svg()}</div>
{table(("Tag", "Wire from", "Solder to", "Trim to, mm", "Note"), esp_rows())}
<p><b>5V and D0 stay empty.</b> 5V has no power when running on the battery.</p>

<h2>Step 5. Test on USB, with no battery</h2>
{do("Meter on beep: <b>3V3 to GND</b> must not beep steadily.", f"<b>BAT + to BAT {MINUS}</b> must not beep steadily. A short chirp is fine for both.",
    "Look for solder touching two pads.", "Plug in USB and load the code. Screen, both buttons, pot and buzzer all work.")}
<div class=stop><b>STOP.</b> Don't connect the battery until everything above works. If the ESP gets hot, unplug it straight away.</div>
<h2 class=new>Step 6. Battery</h2>
<div class=stop><b>One wire at a time.</b> Keep tape on the other bare end. The two battery wires must never touch, and never cut both at once.</div>
{do("<b>Unplug USB.</b>")}
{table(("Tag", "From", "To", "mm"), [(tag("F"), f"Battery <b>{MINUS}</b>", f"Switch board <b>IN {MINUS}</b>", cut("F")),
    (tag("G"), "Battery <b>+</b>", "Switch board <b>IN +</b>", cut("G"))])}
{do("Press the switch. The ESP runs without USB.", "Press it again so it's <b>off</b>.")}
<h2>Step 7. Close it up</h2>
<p>Lay the back cover <b>outside down</b>, USB end at the top. <b>Turn the ESP over</b> from how you soldered it: metal can up, solder joints down.</p>
<div class=pic>{back_svg()}</div>
{do("Battery into the tray.", "Stick the antenna in the pocket inside the back. <b>Don't trim it.</b>", "Snap the antenna's plug onto the ESP.",
    "Drop the plunger into the back, then slide in the switch board, button facing the plunger.",
    "Slide the ESP up its rails, USB first. Fit the small stop screw below it.",
    "Fold the spare antenna cable beside the ESP, on the buzzer side. Fold the other spare wire between the pot and the buzzer.",
    "Close it like a book, hinged on the <b>buzzer side</b>. Nothing is pinched.",
    "Hold it closed and try everything again, Wi-Fi and Bluetooth too. Then fit the four screws and the knob.")}
<p style="margin-top:3mm"><b>To charge:</b> plug in USB with the power switch <b>on</b>.</p>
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
