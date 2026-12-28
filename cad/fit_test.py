"""Small fit test, to print before the case. Pieces are cut from the real parts in their real print
orientation, and engraved with the size.
  ~/.local/venvs/cad/bin/python fit_test.py     (writes stl/fit_test.stl; how to judge it: README.md)
"""
from pathlib import Path

from build123d import *

import case as c

FONT = "/usr/share/fonts/liberation/LiberationSans-Bold.ttf"
KW = {"font_path": FONT} if Path(FONT).exists() else {}
# one of each at the case's own value. To retry a fit, change the value here (several print side by side)
# and empty the others: ()
RAILS = (c.SLIDE,)             # SLIDE, per side: XIAO and latch rails
GAPS = (c.BOSS_GAP,)           # lid corner in the front's corner
NUTS = (c.NUT_AF,)             # M2 nut slot in the front's corner
BORES = (c.KNOB_BORE,)
PILOTS = (c.TFT_PILOT,)        # M2 cutting its own thread
PIN_ROOM = 6.0                 # XIAO rails stand this much higher, so a board with header pins still goes in


def label(p, text, x, y, z, size=5.0):
    return p - extrude(Pos(x, y, z - 0.6) * Text(text, font_size=size, **KW), amount=1)


def with_value(name, v, build):
    old = getattr(c, name)
    setattr(c, name, v)
    try:
        return build()
    finally:
        setattr(c, name, old)


def on_bed(p):
    b = p.bounding_box()
    return Pos(-b.center().X, -b.center().Y, -b.min.Z) * p


def fused(p, what):
    assert len(p.solids()) == 1 and p.is_valid, (what, len(p.solids()))
    return p


def rail_pieces(v):
    back = with_value("SLIDE", v, c.build_back)
    y = c.Y_SEAM
    x = c.XI_W / 2 + v + 1.8
    rails = back & c.box(-x, x, 10, y, 5.6, 11.6)
    rails += c.box(-x, x, y + PIN_ROOM, y + PIN_ROOM + 1.6, 5.6, 11.6)
    for sx in (-1, 1):
        # taller than on the case, for PIN_ROOM
        rails += c.box(*sorted((sx * x, sx * (x - 1.8 - c.XI_LEDGE))), c.XI_BACK + 0.1, y + PIN_ROOM + 0.1, 5.6, 11.6)
    rails = label(on_bed(Rot(-90, 0, 0) * rails), f"{v}", 0, 0, 1.6)
    zh = c.LAT / 2 + v + 1.6
    # clear of the plunger hole: the rails are the same all along
    latch = back & c.box(c.LAT_X1 - c.LAT + 1, c.LAT_X1 - c.LAT + 7.0, 10, y, c.PL_Z - zh, c.PL_Z + zh)
    latch += c.box(c.LAT_X1 - c.LAT + 1, c.LAT_X1 - c.LAT + 7.0, y - 0.01, y + 1.6, c.PL_Z - zh, c.PL_Z + zh)
    latch = label(on_bed(Rot(0, 0, 90) * Rot(-90, 0, 0) * latch), f"{v}", 0, 0, 1.6)
    return [fused(rails, "rails"), fused(latch, "latch")]


def lid_corner(v):
    back = with_value("BOSS_GAP", v, c.build_back)
    lid = back & c.box(c.XI - 13, c.X, 10, c.Y_BACK, c.Z0, c.ZI0 + 7.5)
    return fused(label(on_bed(Rot(-90, 0, 0) * lid), f"{v}", -4.2, 1.6, c.FLOOR, 4.2), "lid")


def front_corner(v):
    front = with_value("NUT_AF", v, c.build_front)
    y0 = c.NUT_Y[0] - 1.4
    p = front & c.box(c.XI - 6.6, c.X, y0, c.Y_SEAM, c.Z0, c.ZI0 + 6.6)
    p += c.box(c.XI - 13, c.XI + 0.1, y0, y0 + 1.2, c.ZI0 - 0.1, c.ZI0 + 6.6)      # label tab, below the nut slot
    p = on_bed(Rot(90, 0, 0) * p)
    return fused(label(p, f"{v}", -4.6, 0.3, 1.2, 4.2), "front corner")


def knob_sleeve(v):
    """The knob's bore and key without the roof, so it goes on an uncut shaft too."""
    low = (Align.CENTER, Align.CENTER, Align.MIN)
    h = c.KNOB_H - c.KNOB_ROOF
    p = Cylinder(5.2, h, align=low) + Pos(0, -8.4, 0) * Box(10, 7.4, 1.6, align=low)
    p -= Cylinder(v / 2, h, align=low) - Pos(0, 0, 2.4 - c.KNOB_GAP) * Box(c.KNOB_KEY, 9, h, align=low)
    return fused(label(p, f"{v}", 0, -8.7, 1.6), "sleeve")


def pilots():
    low = (Align.CENTER, Align.CENTER, Align.MIN)
    p = Box(12 * len(PILOTS), 14, 1.6, align=low)
    for i, v in enumerate(PILOTS):
        x = 12 * (i - (len(PILOTS) - 1) / 2)
        p += Pos(x, 3.5, 0) * Cylinder(2.2, 6.0, align=low)
        p -= Pos(x, 3.5, 1.8) * Cylinder(v / 2, 5, align=low)
        p = label(p, f"{v}"[1:], x, -3, 1.6)
    return fused(p, "pilots")


def main():
    rows, y = [], 0.0
    layout = [[p for v in RAILS for p in rail_pieces(v)],
              [lid_corner(v) for v in GAPS] + [front_corner(v) for v in NUTS] + [knob_sleeve(v) for v in BORES]
              + ([pilots()] if PILOTS else [])]
    for row in filter(None, layout):
        x, hgt = 0.0, max(p.bounding_box().size.Y for p in row)
        for p in row:
            b = p.bounding_box()
            rows.append(Pos(x - b.min.X, y - b.max.Y, -b.min.Z) * p)
            x += b.size.X + 3
        y -= hgt + 3
    out = c.HERE / "stl"
    out.mkdir(exist_ok=True)
    plate = Compound(children=rows)
    b = plate.bounding_box()
    print(f"{len(rows)} pieces, {b.size.X:.0f} x {b.size.Y:.0f} x {b.size.Z:.1f} mm, {sum(p.volume for p in rows) / 1000:.1f} cm3")
    export_stl(plate, str(out / "fit_test.stl"))


if __name__ == "__main__":
    main()
