"""Collisions between every part, and the assembly moves. Bought parts are the models from ../cad (run its case.py once).
Run: ~/.local/venvs/cad/bin/python check.py     (writes ref/*.stl for the viewer; about half a minute)
"""
import importlib.util
import multiprocessing as mp
import sys
import time
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parent / "cad"), str(HERE)]
import dims as d                                   # noqa: E402
_c = sys.path.pop(1)                               # so that `case` below is the hand-wired one, as refs.py expects
import refs as hw                                  # noqa: E402
from build123d import *                            # noqa: E402,F403
sp = importlib.util.spec_from_file_location("carrier_case", HERE / "case.py")
sys.path.insert(1, str(HERE))
m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
box, ycyl = m.box, m.ycyl
S = {}


def bought():
    hw.c.BTN, hw.c.POT_Y, hw.c.POT_Z, hw.c.BUZ_Y, hw.c.BUZ_Z = m.BTN, d.POT_Y, d.POT_Z, d.BUZ_Y, d.BUZ_Z
    a = hw.build_refs()
    r = {n: a[n] for n in ("tft_board", "tft_glass", "pot_post", "pot_nut", "button0_body", "button1_body", "button0_nut",
                           "button1_nut", "button0_cap", "button1_cap", "button0_washer", "button1_washer")}
    for n in list(r):
        if n.startswith("button"):
            r[n] = Pos(0, d.BTN_IN, 0) * r[n]
    r["pot"] = a["pot"] & box(-30, 40, -10, 40, -90, d.POT_Z + 16.0 - d.LUG_TRIM)
    spin = Pos(0, d.BUZ_Y, d.BUZ_Z) * Rot(90, 0, 0) * Pos(0, -d.BUZ_Y, -d.BUZ_Z)       # its legs one behind the other
    r["buzzer"] = (spin * a["buzzer"]) & box(-30, -9.0, -10, 40, -60, 30)                      # legs cut short
    turn = Pos(0, hw.c.XI_BACK + d.ESP_Y, d.ESP_TOP - hw.c.XI_TOP) * Rot(0, 0, 180)     # the ESP faces the other way here
    r["esp"] = turn * a["xiao"]
    q = 0.32
    r["esp_pins"] = Compound(children=[box(x - q, x + q, d.ESP_Y - 2.5, d.ESP_Y, z - q, z + q) for x, z in d.ESP_HOLES.values()])
    r["screen_pins"] = Compound(children=[box(x - q, x + q, d.Y_TFT, d.Y_TFT + d.SCREEN_PIN, z - q, z + q) for x, z in d.SCREEN_HOLES.values()])
    x, z, h = d.LATCH_X, d.LATCH_Z, 7.5
    bx, bz = d.BTN_PWR
    r["latch"] = Compound(children=[box(x - h, x + h, d.P1, d.P1 + 1.6, z - h, z + h), box(bx - 2.6, bx + 2.6, d.P1 + 1.6, m.SW_TOP - 0.4, bz - 2.6, bz + 2.6),
                                    ycyl(2.2, bx, bz, m.SW_TOP - 0.4, m.SW_TOP), box(x - 4.4, x + 4.4, d.P1 + 1.6, d.P1 + 2.8, z - 7, z + 1.4)])
    r["battery"] = box(-17.5, 17.5, d.Y_BAT, d.Y_BAT + 6, d.BAT_Z0, d.BAT_Z1)
    r["swollen"] = box(-17.5, 17.5, d.Y_BAT, d.Y_BAT + 6.9, d.BAT_Z0, d.BAT_Z1)
    y = d.Y_SEAM + m.ANT_POCKET[2]
    r["antenna"] = box(-20, 20, y - 0.2, y, m.ANT_Z - 10, m.ANT_Z + 10)
    seat = m.Y_BACK - m.c.HEAD_H
    r["case_screws"] = Compound(children=[s for x, z in m.SCREWS + m.TOP_SCREWS for s in (ycyl(2.0, x, z, seat - 8, seat + 0.1), ycyl(3.8, x, z, seat, seat + 1.4))])
    r["screen_screws"] = Compound(children=[s for x, z in m.c.TFT_HOLES for s in (
        (ycyl(1.7, x, z, -3, 3), ycyl(3.8, x, z, -4.4, -3)) if (x, z) == d.PILOT else
        (ycyl(2.0, x, z, -3, 5), ycyl(3.8, x, z, -4.4, -3), ycyl(4.6, x, z, d.Y_TFT + 0.02, 4.4)))])
    x, z = d.SCREW
    r["board_screw"] = ycyl(1.6, x, z, d.P1 - 5, d.P1) + ycyl(3.8, x, z, d.P1, d.P1 + 1.4)
    # USB-C plug pushed home: 12.35 x 6.2 moulding stopping at the socket, 8.3 x 2.5 shell inside it is not modelled
    r["usb_plug"] = Pos(0, d.USB_Y, d.ESP_TOP + 1.6) * extrude(SlotOverall(12.35, 6.2), amount=20)
    x, z = d.LATCH_X, d.LATCH_Z
    r["foam"] = box(x - 4.5, x + 4.5, d.Y_TFT, d.P0, z - 7, z + 7)                    # foam tape behind the latch
    r["esp_tape"] = box(-6, 6, d.P1, d.ESP_Y, d.ESP_BOT + 6, d.ESP_TOP - 1) - box(-2.5, 2.5, 0, 20, d.ESP_TOP - 18, d.ESP_TOP - 14)
    # solder: 1 mm bumps on the wire row and latch corners, both sides
    r["solder"] = Compound(children=[ycyl(1.5, x, z, d.P0 - 0.8, d.P0) for hs in (d.WIRE_HOLES, d.LATCH_HOLES, d.BAT_HOLES, d.ESP_HOLES) for x, z in hs.values()]
                           + [ycyl(1.4, x, z, d.P1, d.P1 + 1.0) for x, z in d.WIRE_HOLES.values()])
    return r


def vol(a, b):
    A, B = a.bounding_box(), b.bounding_box()
    if min(A.max.X, B.max.X) - max(A.min.X, B.min.X) <= 0 or min(A.max.Y, B.max.Y) - max(A.min.Y, B.min.Y) <= 0 or min(A.max.Z, B.max.Z) - max(A.min.Z, B.min.Z) <= 0:
        return 0, None
    t, bb = 0, None
    for p in a.solids():
        for q in b.solids():
            x = p & q
            if x is not None and getattr(x, "volume", 0) and x.volume > 0.02:
                t += x.volume; bb = x.bounding_box()
    return t, bb


def run(job):
    kind, a, b, mv = job
    t = time.time()
    A = S[a] if mv is None else mv_loc(mv) * S[a]
    if kind == "gap":
        return job, A.distance_to(S[b]), round(time.time() - t, 1)
    v, bb = vol(A, S[b])
    return job, v, bb and tuple(round(q, 1) for q in (bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z))


def timed(job):
    t = time.time()
    return run(job), time.time() - t


def mv_loc(mv):
    if mv[0] == "tilt":                            # the lid swings about its top edge
        return Pos(0, 20.7, 24.26) * Rot(mv[1], 0, 0) * Pos(0, -20.7, -24.26)
    return Pos(*mv)


def setup(export=False):
    S.update(m.build_all())
    for x, z in m.BTN:                             # the bridging skins are pushed out after printing
        S["front"] -= ycyl(m.c.BTN_D, x, z, -4, 2)
    S["board"] = m.build_board(); S.update(bought())
    for n, s in S.items() if export else ():
        export_stl(s if isinstance(s, Compound) else Compound(children=s.solids()), str(HERE / f"ref/{n}.stl"))
    bb = S["tft_board"].bounding_box()               # detailed models are for the viewer; check with simpler solids
    S["tft_board"] = box(bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z)
    boxes = []
    for q in S["esp"].solids():
        bb = q.bounding_box()
        if bb.size.X * bb.size.Y * bb.size.Z > 1:
            boxes.append(box(bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z))
    S["esp"] = Compound(children=boxes)


def names_only(_):
    setup(True)
    return list(S)


if __name__ == "__main__":
    t0 = time.time()
    # the CAD library hangs if it was used before a fork: every worker loads its own copy
    with mp.get_context("fork").Pool(1) as one:
        names = one.map(names_only, [0])[0]
    skip = {frozenset(q) for q in (("battery", "swollen"), ("esp", "esp_pins"), ("solder", "esp_pins"), ("solder", "screen_pins"), ("solder", "latch"),
            ("tft_board", "tft_glass"), ("pot", "pot_post"), ("esp", "usb_plug"), ("tft_board", "screen_pins"), ("tft_board", "screen_screws"))}
    jobs = [("hit", a, b, None) for a, b in combinations(names, 2) if frozenset((a, b)) not in skip]
    onboard, fixed = ("board", "esp", "latch", "esp_pins", "solder"), ("front", "pot", "button0_body", "button1_body", "screen_screws", "tft_board")
    for dy in (0.5, 1, 2, 4, 7, 11, 16):                                    # the finished board drops in from the back
        jobs += [("hit", a, b, (0, dy, 0)) for a in onboard for b in fixed]
        jobs += [("hit", a, b, (0, dy, 0)) for a in ("tray", "battery") for b in fixed + ("board", "esp", "latch")]
    for dx in (0.5, 2, 4, 6, 8, 10, 12):                                   # the pot goes in from the inside, before the board
        jobs += [("hit", "pot", b, (-dx, 0, 0)) for b in ("front", "tft_board", "screen_screws")]
    for dy in (0.5, 2, 4, 7, 11):                                          # the buzzer goes in after the board, beside the latch
        jobs += [("hit", "buzzer", b, (0, dy, 0)) for b in ("board", "latch", "solder", "pot", "front")]
    for dy in (0.3, 1, 2, 4, 7, 11):                                       # the lid drops straight on
        jobs += [("hit", a, b, (0, dy, 0)) for a in ("back", "plunger") for b in fixed + ("board", "esp", "latch", "tray", "battery", "solder", "buzzer")]
    jobs += [("gap", a, b, None) for a, b in (("pot", "antenna"), ("pot", "board"), ("esp", "tray"), ("battery", "back"), ("back", "pot"), ("latch", "plunger"),
             ("buzzer", "latch"), ("usb_plug", "tray"), ("usb_plug", "front"), ("usb_plug", "board"), ("solder", "tft_board"), ("esp_pins", "tft_board"), ("knob", "front"),
             ("back", "tray"), ("antenna", "button0_body"), ("antenna", "battery"), ("latch", "screen_screws"), ("board", "screen_screws"), ("back", "latch"), ("back", "buzzer"), ("pot", "battery"), ("board_screw", "latch"))]
    with mp.get_context("fork").Pool(min(10, mp.cpu_count()), initializer=setup) as pool:
        print(f"setup {time.time() - t0:.0f} s, {len(jobs)} checks", flush=True)
        res = []
        for q in pool.imap_unordered(timed, jobs, chunksize=4):
            res.append(q[0])
            if q[1] > 5:
                print(f"slow {q[1]:.0f} s: {q[0][0]}", flush=True)
    bad = [q for q in res if q[0][0] == "hit" and q[1] > 0.02]
    for (k, a, b, mv), v, bb in bad:
        print(f"HIT {a} / {b} {mv or ''}: {v:.2f} mm3 {bb}")
    for (k, a, b, mv), v, _ in res:
        if k == "gap":
            print(f"gap {a} - {b}: {v:.2f}")
    print(f"{len(jobs)} checks, {len(bad)} hits, {time.time() - t0:.0f} s")
