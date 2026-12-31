"""Case for the carrier-board version: FRONT + BACK + TRAY + PLUNGER + KNOB. Same style as ../cad/case.py, whose helpers and
fit-tested values (nut slots, lid gap, knob bore, screw pilot) are reused; ../cad is not changed by this.
Run: ~/.local/venvs/cad/bin/python case.py     (writes stl/ and step/), then check.py
"""
import importlib.util
from math import cos, sin, radians, sqrt
from pathlib import Path
from build123d import *
import dims as d

HERE = Path(__file__).parent
_s = importlib.util.spec_from_file_location("handwired_case", HERE.parent / "cad" / "case.py")
c = importlib.util.module_from_spec(_s)          # a private copy: the overrides below stay in here
_s.loader.exec_module(c)

FLOOR = 2.4
Z0, Z1 = -41.7, 26.6                  # the top wall is 5.3 thick: room for two screws above the battery
c.Z0, c.Z1, c.ZI0, c.ZI1 = Z0, Z1, Z0 + c.WALL, 21.26
c.POT_Y, c.POT_Z, c.BUZ_Y, c.BUZ_Z = d.POT_Y, d.POT_Z, d.BUZ_Y, d.BUZ_Z
X, XI, ZI0, ZI1, Y_FACE, Y_SEAM = c.X, c.XI, c.ZI0, c.ZI1, c.Y_FACE, d.Y_SEAM
Y_BACK = Y_SEAM + FLOOR
Y_POST = Y_SEAM - 2.4
NUT_Y = (Y_POST - 4.0, Y_POST - 2.0)
SCREWS = [(sx * c.SX, Z0 + c.SCREW_IN) for sx in (-1, 1)]      # M2 x 8 into nuts
TOP_SCREWS = [(sx * c.SX, Z1 - 3.6) for sx in (-1, 1)]  # M2 x 8 straight into the top wall (the fit-tested pilot)
BTN = [(-9.2, d.BTN_Z), (9.2, d.BTN_Z)]
box, ycyl, xcyl, ycone, yprism = c.box, c.ycyl, c.xcyl, c.ycone, c.yprism

# plunger: guided by a tube on the lid, pushes the latch's button
SW_TOP = d.P1 + c.LAT_H                          # 8.58
PL_D, PL_HOLE = 7.5, 8.0                 # slimmer than the hand-wired one: lets the antenna and the lower screws move up
PL_FL, PL_FL_D, PL_PLAY = 1.2, 10.0, 0.15
TUBE_OD, TUBE_Y0 = 10.2, SW_TOP + PL_FL + PL_PLAY + 0.15
# antenna film (40 x 20 measured), in the lid between the plunger tube and the screws
ANT_POCKET = (40.4, 20.4, 1.4)
ANT_Z = -25.2
PLUG_W, PLUG_T = c.PLUG_W, c.PLUG_T


def build_front():
    p = c.slab(Y_FACE, Y_SEAM)
    p = chamfer(p.faces().sort_by(Axis.Y)[0].edges(), c.CH_FACE)
    p -= box(-XI, XI, 0, Y_SEAM, ZI0, ZI1)
    for sx in (-1, 1):
        p += c.corner(sx, -1, c.POST_LEG, 0, Y_POST)
        p += box(*sorted((sx * (XI + 0.2), sx * 17.2)), -0.2, d.Y_TRAY, -4.6, 15.0)       # ledges carry the tray
        p += box(*sorted((sx * 17.3, sx * 16.4)), -0.2, d.Y_TFT, 5.0, 15.0)               # keep the screen centred
    for x, z in SCREWS:                                    # side-loaded nuts, as fit-tested
        p -= ycyl(c.M2_CLEAR, x, z, NUT_Y[0] - 1.6, Y_SEAM + 1)
        sx, k, r = (1 if x > 0 else -1), 1 / sqrt(2), c.NUT_AF / 2
        to = lambda u, v: (x + (-sx * k) * u + (-sx * k) * v, z + k * u + (-k) * v)
        hexa = [(c.NUT_AF / sqrt(3) * sin(radians(30 + 60 * i)), c.NUT_AF / sqrt(3) * cos(radians(30 + 60 * i))) for i in range(6)]
        p -= yprism([to(u, v) for u, v in hexa], *NUT_Y)
        p -= yprism([to(0, -r), to(8, -r), to(8, r), to(0, r)], *NUT_Y)
    for x, z in c.TFT_HOLES:
        p += ycyl(6.0, x, z, -0.2, d.Y_TFT - 1.32) - box(-X, X, -1, 3, -18.6, 16.0)
    p -= box(-c.WIN, c.WIN, Y_FACE - 1, 1, -c.WIN, c.WIN)
    b = 0.6
    pl = lambda y: Plane(origin=(0, y, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    p -= loft([pl(Y_FACE) * Rectangle(2 * (c.WIN + b), 2 * (c.WIN + b)), pl(Y_FACE + b) * Rectangle(2 * c.WIN, 2 * c.WIN)])
    for x, z in c.TFT_HOLES:                               # the pot covers one: that screw cuts into the face
        q = c.TFT_PILOT if (x, z) == d.PILOT else c.M2_CLEAR
        p -= ycyl(q, x, z, Y_FACE - 1, 3) + ycone(q + 0.6, q, x, z, Y_FACE, Y_FACE + 0.3)
    for x, z in BTN:
        # nut (10 across the flats) sunk flush in a hex pocket; the 2 mm web moves in by as much
        y0 = Y_FACE + d.BTN_IN
        p += ycyl(12.6, x, z, -0.1, y0 + c.BTN_WEB)
        af = 10.4
        p -= yprism([(x + af / sqrt(3) * sin(radians(60 * i)), z + af / sqrt(3) * cos(radians(60 * i))) for i in range(6)], Y_FACE - 1, y0)
        p -= ycyl(c.BTN_D, x, z, y0 + 0.2, 2)               # a 0.2 skin bridges the pocket: push it out after printing
    # post for our board's tab, pilot hole for one M2 x 5
    p += box(-d.TONGUE[0], d.TONGUE[0], -0.2, d.P0, -27.4, -23.4)
    p -= ycyl(c.TFT_PILOT, *d.SCREW, -0.8, d.P0 + 1)
    # pot: pad, bushing hole, nut counterbore, anti-rotation slot
    pad = make_face(Polyline((XI + 0.2, 0.8, d.POT_Z - 8.9), (c.X_POT, 1.0 + c.POT_IN, d.POT_Z - 8.9),
                             (c.X_POT, Y_SEAM, d.POT_Z - 8.9), (XI + 0.2, Y_SEAM, d.POT_Z - 8.9), close=True))
    p += extrude(pad, amount=17.8, dir=(0, 0, 1))
    p -= xcyl(c.POT_D, d.POT_Y, d.POT_Z, c.X_POT - 1, X + 1)
    p -= xcyl(c.POT_CB_D, d.POT_Y, d.POT_Z, c.X_POT + c.POT_WEB, X + 1)
    p -= box(c.X_POT - 1, c.X_POT + 3, d.POT_Y + 6.6, Y_SEAM + 1, d.POT_Z - 1.5, d.POT_Z + 1.5)
    # buzzer recess and grille
    p -= xcyl(c.BUZ_D, d.BUZ_Y, d.BUZ_Z, -XI - 1, -XI + 1)
    p -= box(-XI - 1, -XI + 1, d.BUZ_Y, Y_SEAM + 1, d.BUZ_Z - c.BUZ_D / 2, d.BUZ_Z + c.BUZ_D / 2)    # open to the back: it drops in
    for i in range(5):
        a = radians(90 + 72 * i)
        p -= xcyl(2.0, d.BUZ_Y + 3.6 * cos(a), d.BUZ_Z + 3.6 * sin(a), -X - 1, -XI)
    star = [((1.3 if i % 2 else 1.1) * cos(radians(90 + 36 * i)), (1.3 if i % 2 else 1.1) * sin(radians(90 + 36 * i))) for i in range(10)]
    p -= extrude(make_face(Polyline(*[(-X - 1, d.BUZ_Y + a, d.BUZ_Z + b) for a, b in star], close=True)), amount=4, dir=(1, 0, 0))
    # USB: the plug's moulding passes the wall, the ESP drops in from the back
    p -= c.slot_z(PLUG_W, PLUG_T, d.USB_Y, ZI1 - 1, Z1 + 1)
    # a wider mouth outside, so a thick plug still reaches the socket through the 6 mm wall
    y = d.USB_Y
    p -= c.slot_z(PLUG_W + 3, PLUG_T + 3, y, ZI1 + 2.6, Z1 + 1)
    e = [q for q in p.edges().filter_by(lambda q: abs(q.bounding_box().min.Z - Z1) < 1e-3 and abs(q.bounding_box().max.Z - Z1) < 1e-3)
         if abs(q.center().X) < 9 and abs(q.center().Y - y) < 5.2]
    p = p.chamfer(0.6, None, e) if hasattr(p, "chamfer") else chamfer(e, 0.6)
    for x, z in TOP_SCREWS:
        p -= ycyl(c.TFT_PILOT, x, z, Y_SEAM - 8.4, Y_SEAM + 1) + ycone(c.TFT_PILOT, c.TFT_PILOT + 0.8, x, z, Y_SEAM - 0.4, Y_SEAM + 0.01)
    return p


def build_tray():
    """Plate between the ESP and the cell, on the side ledges."""
    x = XI - 0.3
    p = chamfer(box(-x, x, d.Y_TRAY, d.Y_BAT, -5.4, 20.9).edges().filter_by(Axis.Y), 1.5)
    p += box(-x + 1.5, x - 1.5, d.Y_BAT - 0.2, 19.6, -5.4, -4.5)
    p -= box(-9.4, 9.4, d.Y_BAT, 21, -6, -4.4)              # lip only at the sides: the cell's wires pass here
    p -= box(9, 12.2, 0, 21, -6, -4.4)                      # the pot's legs
    return p - box(-9.4, 4.2, 0, 21, -6, -4.35)             # and the plunger's tube


def build_back():
    p = c.slab(Y_SEAM, Y_BACK)
    p = chamfer(p.faces().sort_by(Axis.Y)[-1].edges(), c.CH_FACE)
    w, hh, t = ANT_POCKET
    pocket = box(-w / 2, w / 2, 0, Y_SEAM + t, ANT_Z - hh / 2, ANT_Z + hh / 2)
    g = c.BOSS_GAP
    for sx in (-1, 1):
        q = [(sx * (XI - g), ZI0 + g), (sx * (XI - c.POST_LEG), ZI0 + g), (sx * (XI - g), ZI0 + c.POST_LEG)]
        p += yprism(q, Y_POST + 0.1, Y_SEAM + 0.2) - pocket
        p += box(*sorted((sx * 12.7, sx * 15.7)), 19.8, Y_SEAM + 0.2, -5.4, -4.6)       # pegs: hold the tray by its lip
    p -= box(-w / 2, w / 2, Y_SEAM, Y_SEAM + t, ANT_Z - hh / 2, ANT_Z + hh / 2)
    seat = Y_BACK - c.HEAD_H
    for x, z in SCREWS + TOP_SCREWS:
        p -= ycyl(c.M2_CLEAR, x, z, Y_POST - 1, seat - 0.2)
        p -= ycyl(c.HEAD_D, x, z, seat, Y_BACK + 1)
    # two loose tabs under the top wall: they only line the lid up, the screws hold it
    for sx in (-1, 1):
        t = box(sx * 9 - 4, sx * 9 + 4, Y_SEAM - 0.8, Y_SEAM + 0.2, ZI1 - 1.4, ZI1 - 0.25)
        p += chamfer(t.faces().sort_by(Axis.Y)[0].edges().sort_by(Axis.Z)[-1], 0.5)
    # plunger tube
    x, z = d.BTN_PWR
    p += ycyl(TUBE_OD, x, z, TUBE_Y0, Y_SEAM + 0.2)
    p -= ycyl(PL_HOLE, x, z, TUBE_Y0 - 1, Y_BACK + 1)
    p -= ycone(PL_HOLE, PL_HOLE + 1.6, x, z, Y_BACK - 0.8, Y_BACK)
    return p


def build_plunger():
    x, z = d.BTN_PWR
    y = SW_TOP
    p = ycyl(PL_FL_D, x, z, y, y + PL_FL) + ycyl(PL_D, x, z, y + PL_FL - 0.1, Y_BACK - 0.5)
    return p + ycone(PL_D, PL_D - 1, x, z, Y_BACK - 0.5, Y_BACK)


def build_board():
    """Our board with its drilled holes (copper is in board.py)."""
    p = box(-d.BX, d.BX, d.P0, d.P1, d.BZ0, d.BZ1) - box(d.NOTCH_X, 30, 0, 9, -60, d.NOTCH_Z)
    p += box(-d.TONGUE[0], d.TONGUE[0], d.P0, d.P1, d.TONGUE[1], d.BZ0 + 1)
    p = fillet([e for e in p.edges().filter_by(Axis.Y)], 0.5)
    for hs, dia in ((d.SCREEN_HOLES, 1.0), (d.ESP_HOLES, 1.0), (d.LATCH_HOLES, 1.0), (d.WIRE_HOLES, 0.8)):
        for x, z in hs.values():
            p -= ycyl(dia, x, z, 0, 9)
    p -= ycyl(2.2, *d.SCREW, 0, 9)
    w, l = d.SLOT
    for x, z in d.BAT_HOLES.values():
        p -= ycyl(w, x, z + (l - w) / 2, 0, 9) + ycyl(w, x, z - (l - w) / 2, 0, 9) + box(x - w / 2, x + w / 2, 0, 9, z - (l - w) / 2, z + (l - w) / 2)
    return p


def build_pads(board):
    """The board's bare pads, a thin skin on both faces (viewer only)."""
    q = []
    def oval(x0, x1, z0, z1):
        r, t = min(x1 - x0, z1 - z0) / 2, 0.04
        for y0, y1 in ((d.P0 - t, d.P0), (d.P1, d.P1 + t)):
            if x1 - x0 > z1 - z0 + 0.01:
                q.append(ycyl(2 * r, x0 + r, z0 + r, y0, y1) + ycyl(2 * r, x1 - r, z0 + r, y0, y1) + box(x0 + r, x1 - r, y0, y1, z0, z1))
            elif z1 - z0 > x1 - x0 + 0.01:
                q.append(ycyl(2 * r, x0 + r, z0 + r, y0, y1) + ycyl(2 * r, x0 + r, z1 - r, y0, y1) + box(x0, x1, y0, y1, z0 + r, z1 - r))
            else:
                q.append(ycyl(2 * r, x0 + r, z0 + r, y0, y1))
    for x, z in d.SCREEN_HOLES.values():
        oval(x - 0.65, x + 0.65, *d.SCREEN_PAD)
    for x, z in d.ESP_HOLES.values():
        a, b = d.ESP_PAD_X
        oval(*((a, b) if x > 0 else (-b, -a)), z - 0.8, z + 0.8)
    for hs, w, l in ((d.BAT_HOLES, *d.SLOT_PAD), (d.LATCH_HOLES, 2.0, 2.0), (d.WIRE_HOLES, 1.3, 1.7)):
        for x, z in hs.values():
            oval(x - w / 2, x + w / 2, z - l / 2, z + l / 2)
    keep = extrude(board.faces().sort_by(Axis.Y)[0], amount=1, dir=(0, -1, 0)) + extrude(board.faces().sort_by(Axis.Y)[-1], amount=1, dir=(0, 1, 0))
    return Compound(children=[s for p in q for s in (p & keep).solids()])


BED = {"front": lambda p: Pos(0, 0, -Y_FACE) * Rot(90, 0, 0) * p, "tray": lambda p: Pos(0, 0, -d.Y_TRAY) * Rot(90, 0, 0) * p,
       "back": lambda p: Pos(0, 0, Y_BACK) * Rot(-90, 0, 0) * p, "plunger": lambda p: Pos(0, 0, -SW_TOP) * Rot(90, 0, 0) * p,
       "knob": lambda p: Pos(0, 0, -X - c.KNOB_GAP) * Rot(0, -90, 0) * p}
PLATES = {1: {"back": (0, 0), "plunger": (33, 12), "knob": (35, -10)}, 2: {"front": (0, 0), "tray": (44, 0)}}


def build_all():
    return {"front": build_front(), "tray": build_tray(), "back": build_back(), "plunger": build_plunger(), "knob": c.build_knob()}


if __name__ == "__main__":
    for q in ("stl", "step", "ref"):
        (HERE / q).mkdir(exist_ok=True)
    placed = {}
    for n, p in build_all().items():
        q = BED[n](p)
        bb = q.bounding_box()
        print(f"{n:7s} solids={len(q.solids())} valid={q.is_valid} vol={q.volume / 1000:.2f} cm3 "
              f"size={bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} zmin={bb.min.Z:.3f}")
        export_stl(p, str(HERE / f"ref/{n}.stl"))            # in place, for the viewer
        export_stl(q, str(HERE / f"stl/{n}.stl"))            # on the bed, for printing
        export_step(q, str(HERE / f"step/{n}.step"))
        x, y = next(pl[n] for pl in PLATES.values() if n in pl)
        placed[n] = Pos(x - bb.center().X, y - bb.center().Y, 0) * q
    for i, pl in PLATES.items():
        export_stl(Compound(children=[placed[n] for n in pl]), str(HERE / f"stl/print_plate_{i}.stl"))
    export_stl(build_board(), str(HERE / "ref/board.stl"))
    export_stl(build_pads(build_board()), str(HERE / "ref/pads.stl"))
    export_stl(build_front() & box(-3.7, 3.7, -0.5, 6, -27.5, -23.3), str(HERE / "ref/hold.stl"))      # the post, for the mounting view
    print(f"case {2 * X:.1f} x {Z1 - Z0:.1f} x {Y_BACK - Y_FACE:.1f} mm")
