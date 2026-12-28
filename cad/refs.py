"""Place the bought parts from the original Onshape export (original/) in the case, export ref/*.stl
for the viewer, and check clearances and assembly moves (in parallel, under a minute):
  ~/.local/venvs/cad/bin/python refs.py
"""
import multiprocessing as mp
import os
import sys
import time
from build123d import *
import case as c
import wiring

SRC = c.HERE / "original"
S = {}


def load(name):
    return import_step(str(SRC / f"Assembly 1 - {name}.step"))


def at(origin, x_dir, z_dir, s):
    """Put s's local frame at origin with these axis directions."""
    return Plane(origin=origin, x_dir=x_dir, z_dir=z_dir).location * s


def build_refs():
    r = {}
    face = dict(x_dir=(1, 0, 0), z_dir=(0, -1, 0))        # local z points out of the front
    r["tft_board"] = at((0, 2.75, -1.275), s=load("1.54 TFT IPS - Module - Board"), **face)
    r["tft_glass"] = at((0, 1.45, -18.0), s=load("1.54 TFT IPS - 12P - Flat Flush Mount"), **face)
    for i, (x, z) in enumerate(c.BTN):
        o = (x, 8.25, z)                                  # flange + 1.25 washer against the web
        r[f"button{i}_body"] = at(o, s=load("Casing-1__Body1"), **face)
        r[f"button{i}_cap"] = at(o, s=load("Button-1__Body1"), **face)
        r[f"button{i}_nut"] = at(o, s=load("Nut-1__Body1"), **face)
        r[f"button{i}_washer"] = at(o, s=load("Washer-1__Body1"), **face)
    pot = dict(x_dir=(0, -1, 0), z_dir=(1, 0, 0))         # shaft to the right, terminals up
    o = (c.X_POT - 3.4, c.POT_Y, c.POT_Z)
    r["pot"] = at(o, s=load("1") & c.box(-20, 20, -20, 20, -10, 10.3 + c.SHAFT_OUT), **pot)   # shaft cut
    # anti-rotation post, missing from the pot model: 90 deg from the terminals, reaching 2.5 past the shoulder
    r["pot_post"] = c.box(c.X_POT - 1.8, c.X_POT + 2.5, c.POT_Y + 6.9, c.POT_Y + 8.4, c.POT_Z - 1.4, c.POT_Z + 1.4)
    r["pot_nut"] = at((c.X_POT + c.POT_WEB - 11.25, c.POT_Y, c.POT_Z), s=load("Nut-1__Body1"), **pot)
    r["buzzer"] = at((-c.XI + 8.0, c.BUZ_Y, c.BUZ_Z), (0, 0, 1), (-1, 0, 0), load("Part 1 (1)"))
    xiao = []
    for f in sorted(SRC.glob("Assembly 1 - Part *.step")):
        if "Part 1 (1)" not in f.name:
            xiao += import_step(str(f)).solids()
    r["xiao"] = at((6.105, c.XI_BACK - 0.23, c.XI_TOP - 12.27), (0, 0, 1), (1, 0, 0), Compound(children=xiao))
    # clipped header pins, 0.64 square
    q = 0.32
    r["xiao_pins"] = Compound(children=[c.box(x - q, x + q, c.XI_BACK, c.XI_BACK + c.STUB, z - q, z + q)
        for x in (-7.62, 7.62) for z in [c.XI_TOP - 10.53 + 2.54 * k for k in range(-3, 4)]])
    # what rides along when the XIAO is slid in: solder on the stubs (1.8 blobs) and the wires under the board
    r["xiao_solder"] = Compound(children=[c.ycyl(1.8, x, z, c.XI_BACK, c.XI_BACK + c.STUB)
        for x in (-7.62, 7.62) for z in [c.XI_TOP - 10.53 + 2.54 * k for k in range(-3, 4)]])
    r["xiao_wires"] = Compound(children=[s for w in [wiring.solids(only_lid=True) & c.box(-9, 9, 18, 23, 0.3, 20)] for s in w.solids()])
    r["tft_pins"] = Compound(children=[c.box(x - q, x + q, c.Y_TFT, c.Y_TFT + c.STUB, 19.16 - q, 19.16 + q)
        for x in [-8.89 + 2.54 * k for k in range(8)]])
    x1, y0, z = c.LAT_X1, c.LAT_Y0, c.PL_Z
    r["latch"] = Compound(children=[c.box(x1 - c.LAT, x1, y0, y0 + c.LAT_T, z - c.LAT / 2, z + c.LAT / 2),
        c.box(c.PL_X - 2.5, c.PL_X + 2.5, y0 + c.LAT_T, y0 + c.LAT_H - 0.4, z - 2.5, z + 2.5),
        c.ycyl(2.2, c.PL_X, z, y0 + c.LAT_H - 0.4, y0 + c.LAT_H)])
    r["wires"] = wiring.solids()
    r["wires_lid"] = wiring.solids(only_lid=True)
    r["slack"] = c.box(*wiring.SLACK)
    # antenna film in BACK's pocket, its plug on the XIAO, the cable, and room to fold the spare cable
    w, h, t = c.ANT
    y = c.Y_SEAM + c.ANT_POCKET[2]
    r["antenna"] = c.box(-w / 2, w / 2, y - t, y, c.ANT_Z - h / 2, c.ANT_Z + h / 2)
    r["ant_plug"] = c.box(-6.3, -3.1, 15.0, 16.2, 0.2, 3.4)       # 2.5 over the board when mated
    r["ant_cable"] = tube([(-4.7, 15.6, 0.2), (-4.7, 15.6, -1), (-13, 15.6, -1), (-13, 18.5, -1.4), (-8, 18.5, -2.8),
                           (-8, 18.5, -10), (-8, y - t - 0.6, -12), (-8, y - t - 0.6, -14)], 1.13)
    r["ant_spare"] = c.box(-17.6, -11.7, 14.6, 22.2, 0, 14)
    w, h, t = c.BAT
    r["battery"] = c.box(-w / 2, w / 2, c.Y_BAT, c.Y_BAT + t, c.BAT_Z - h / 2, c.BAT_Z + h / 2)
    # screws and nuts, modelled (M2, head 3.8 x 1.4 envelope)
    seat = c.Y_BACK - c.HEAD_H
    r["case_screws"] = Compound(children=[s for x, z in c.SCREWS for s in (
        c.ycyl(2.0, x, z, seat - 8, seat + 0.1), c.ycyl(3.8, x, z, seat, seat + 1.4))])
    r["tft_screws"] = Compound(children=[s for x, z in c.TFT_HOLES for s in (
        (c.ycyl(1.7, x, z, -3, 3), c.ycyl(3.8, x, z, -4.4, -3)) if (x, z) == c.TFT_PILOT_HOLE else
        (c.ycyl(2.0, x, z, -3, 5), c.ycyl(3.8, x, z, -4.4, -3), c.ycyl(4.6, x, z, 2.8, 4.4)))])
    y = c.XI_BACK - 0.1                       # bottoms out in its hole with the head across the board's edge
    r["stop_screw"] = Compound(children=[c.ycyl(3.8, 0, c.STOP_Z, y - 1.4, y), c.ycyl(1.6, 0, c.STOP_Z, y, y + 5)])
    return r


def tube(pts, d):
    s = []
    for p, q in zip(pts, pts[1:]):
        v = Vector(*q) - Vector(*p)
        s += (Plane(origin=(Vector(*p) + Vector(*q)) * 0.5, z_dir=v).location * Cylinder(d / 2, v.length)).solids()
        s += (Pos(*q) * Sphere(d / 2)).solids()
    return Compound(children=s)


def hit(a, b):
    v, lo = 0.0, None
    for sa in a.solids():
        ba = sa.bounding_box()
        for sb in b.solids():
            bb = sb.bounding_box()
            if any(getattr(ba.max, k) <= getattr(bb.min, k) or getattr(bb.max, k) <= getattr(ba.min, k) for k in "XYZ"):
                continue
            i = sa & sb
            for s in (i.solids() if i else []):
                if s.volume > 1e-3:
                    v += s.volume
                    lo = lo or s.bounding_box()
    return v, lo


def tilt(s, deg, dz=0.0, pull=0.0):
    """Cell/tray tilted about the tray's top front edge, lowered by dz, pulled out along itself."""
    ax = Axis((0, c.Y_TRAY, c.TRAY_Z1), (1, 0, 0))
    a = Pos(0, 0, -dz) * s.rotate(ax, deg)
    d = Vector(0, 0, -1).rotate(Axis.X, deg)
    return Pos(*(d * pull)) * a


def run(job):
    kind, tag, a, b, move = job
    t = time.time()
    A = S[a]
    if move:
        A = tilt(A, *move[1:]) if move[0] == "tilt" else Pos(*move) * A
    if kind == "dist":
        out = f"  {a} - {b}: {A.distance_to(S[b]):.2f}"
    else:
        v, bb = hit(A, S[b])
        f = lambda p: f"({p.X:.2f},{p.Y:.2f},{p.Z:.2f})"
        out = f"  HIT {tag} {a} / {b}: {v:.2f} mm3 {f(bb.min)}..{f(bb.max)}" if v else ""
    return kind, tag, out, time.time() - t, f"{tag} {a}/{b}"


def setup():
    """Each worker builds its own shapes: OCCT hangs in forked processes."""
    global S
    refs = build_refs()
    S = {**c.build_all(), **refs}
    bb = refs["tft_board"].bounding_box()     # silkscreen makes exact distances slow: use the envelope
    for i, (x, z) in enumerate(c.BTN):        # threads too: envelope is a bit larger than the button
        env = c.ycyl(8.0, x, z, 2, 8.25) + c.ycyl(9.5, x, z, 0.25, 2.1) + c.ycyl(6.4, x, z, -6.4, 0.3) \
            + c.box(x - 1.8, x + 1.8, 8.2, 14.25, z - 1.3, z + 1.3)
        S[f"button{i}_env"] = env
    S["tft_plate"] = c.box(bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z)


if __name__ == "__main__":
    t0 = time.time()
    parts, refs = c.build_all(), build_refs()
    out = c.HERE / "ref"
    out.mkdir(exist_ok=True)
    for n, s in refs.items():
        export_stl(s, str(out / f"{n}.stl"), 0.02, 0.2)
        b = s.bounding_box()
        print(f"{n:15s} x[{b.min.X:6.2f},{b.max.X:6.2f}] y[{b.min.Y:6.2f},{b.max.Y:6.2f}] z[{b.min.Z:6.2f},{b.max.Z:6.2f}]")
    solid = sum(p.volume for n, p in parts.items() if n != "knob") + sum(
        refs[n].volume for n in ("tft_board", "tft_glass", "pot", "buzzer", "xiao", "latch", "battery"))
    box_v = 2 * c.X * (c.Z1 - c.Z0) * (c.Y_BACK - c.Y_FACE)
    print(f"free space inside: about {(box_v - solid) / 1000:.0f} cm3")
    names = [n for n in list(parts) + list(refs) if n not in ("wires_lid", "xiao_wires", "xiao_solder")]
    jobs = [("hit", "sanity", "front", "front", None)]
    jobs += [("hit", "static", a, b, None) for i, a in enumerate(names) for b in names[i + 1:]]
    jobs += [("hit", "static", m, f, None) for m in ("xiao_solder", "xiao_wires") for f in ("back", "stop_screw")]
    jobs += [("dist", "gap", a, b, None) for a, b in [
        ("xiao", "pot"), ("xiao", "buzzer"), ("xiao", "battery"), ("xiao", "tray"), ("battery", "pot"),
        ("battery", "case_screws"), ("battery", "tft_screws"), ("battery", "front"), ("battery", "back"),
        ("tray", "pot"), ("tray", "buzzer"), ("tray", "tft_plate"), ("tray", "tft_screws"), ("tray", "front"),
        ("tray", "back"), ("pot", "tft_plate"), ("pot", "tft_screws"), ("pot", "buzzer"), ("pot", "button1_env"),
        ("pot", "back"), ("buzzer", "tft_plate"), ("buzzer", "back"), ("front", "tft_plate"), ("front", "xiao"),
        ("front", "button1_env"), ("front", "back"),
        ("latch", "pot"), ("latch", "buzzer"), ("latch", "button0_env"), ("latch", "back"), ("latch", "plunger"),
        ("back", "button0_env"), ("tray", "tft_pins"), ("xiao_pins", "back"), ("knob", "front"), ("knob", "pot"),
        ("plunger", "back"), ("pot_nut", "front"), ("pot", "front"),
        ("pot_post", "front"), ("wires", "back"), ("wires", "front"), ("wires", "pot"), ("wires", "tray"),
        ("wires", "battery"), ("wires", "buzzer"), ("wires", "xiao"), ("wires", "slack"),
        ("antenna", "pot"), ("antenna", "wires"), ("antenna", "back"), ("ant_plug", "battery"), ("ant_plug", "wires"),
        ("ant_plug", "tray"), ("ant_cable", "wires"), ("ant_cable", "back"), ("ant_cable", "stop_screw"),
        ("ant_cable", "buzzer"), ("ant_cable", "battery"), ("ant_spare", "wires"), ("ant_spare", "back")]]
    # BACK with the XIAO lowered onto everything else
    for dy in (0.5, 1, 2, 3, 4, 6, 8, 12):
        jobs += [("hit", f"close dy={dy}", m, f, (0, dy, 0)) for m in ("back", "xiao", "stop_screw", "latch", "wires_lid", "antenna", "ant_plug", "ant_cable")
                 for f in ("front", "pot", "buzzer", "battery", "tray")]
    # XIAO slid into BACK, before the stop screw
    jobs += [("hit", f"slide dz=-{dz}", "xiao", "back", (0, 0, -dz)) for dz in (0.2, 1, 3, 6, 10, 15, 20)]
    jobs += [("hit", f"slide dz=-{dz}", m, "back", (0, 0, -dz))
             for m in ("ant_plug", "xiao_solder", "xiao_wires") for dz in (0.2, 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 18, 20)]
    jobs += [("hit", f"slide dx=-{dx}", "latch", "back", (-dx, 0, 0)) for dx in (0.2, 1, 3, 6, 10, 14)]
    jobs += [("hit", "pressed", "plunger", f, (0, -0.45, 0)) for f in ("back", "front")]
    # pot pushed out through its hole, before the buzzer
    jobs += [("hit", f"pot dx=-{dx}", "pot", f, (-dx, 0, 0)) for dx in (0.5, 2, 5, 9, 13) for f in ("front", "tray", "tft_screws")]
    jobs += [("hit", f"pot dx=-{dx}", "pot_post", "front", (-dx, 0, 0)) for dx in (0.5, 1, 2, 3)]
    # tray, then cell, tilted in under the top posts with the pot already fitted
    for m in ("tray", "battery"):
        path = [(d, dz, 0) for d, dz in ((2, .3), (5, .6), (10, 1.2), (15, 1.8), (20, 2.4), (25, 3), (30, 3.4), (35, 3.8), (40, 4.2))]
        path += [(40, 4.2, p) for p in (2, 5, 10, 15, 20)]
        jobs += [("hit", f"tilt {q}", m, f, ("tilt", *q)) for q in path for f in ("front", "pot", "buzzer", "tft_screws")]
    n = max(1, min(8, (os.cpu_count() or 2) - 2))
    with mp.get_context("spawn").Pool(n, initializer=setup) as pool:
        res = pool.map_async(run, jobs, chunksize=1).get(timeout=240)
    bad = [g for g in wiring.wire_gaps() if g[0] < 0]
    print(f"wire/wire: {len(bad)} overlapping of {len(wiring.W)} wires", *bad)
    for r in res:
        if r[2]:
            print(r[2])
    if not any(r[1] == "sanity" and r[2] for r in res):
        sys.exit("sanity pair did not hit: the check is broken")
    print("slowest:", ", ".join(f"{r[4]} {r[3]:.0f}s" for r in sorted(res, key=lambda r: -r[3])[:4]),
          f"| {len(jobs)} checks, {time.time() - t0:.0f}s")
