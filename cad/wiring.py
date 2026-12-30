"""Every wire in the case, solder joint to solder joint, as 1.0 mm round leads (28 AWG ribbon cable,
1.27 mm pitch, split where needed). refs.py exports them for the viewer and checks them.
Print the wire-to-wire check and cut lengths:  ~/.local/venvs/cad/bin/python wiring.py

The XIAO pins are the ones the firmware uses. D2 and D9 are free. soldering.py turns this into the printed soldering sheet.
"""
from itertools import combinations
from math import ceil, dist

import case as c

D = 1.0
PITCH = 1.27
COL = [2.75 + PITCH * i for i in range(4)]     # risers beside the stop screw boss, under the XIAO
L1, L2 = 20.2, 21.6                            # two layers between the XIAO and the lid
PIN_Z = [c.XI_TOP - 10.53 + 2.54 * k for k in range(-3, 4)]     # bottom pin first
RIGHT = dict(zip(("D7", "D8", "D9", "D10", "3V3", "GND", "5V"), PIN_Z))
LEFT = dict(zip(("D6", "D5", "D4", "D3", "D2", "D1", "D0"), PIN_Z))

# BAT pads on the back of the S3 *Plus* (Seeed footprint): side by side at the end away from the USB,
# minus towards the 5V side, plus towards the D0 side. The plain XIAO S3 has them elsewhere.
BAT_PADS = (1.0, c.XI_TOP - 16.0)              # +-x, z
YP = c.XI_BACK + 0.8                           # a lead lying on a pad


def pin(side, name, col, layer, z_in, y_in):
    """From (col, y_in, z_in) back to the layer, up to the pin, out to its stub."""
    z, x = (RIGHT if side > 0 else LEFT)[name], side * COL[col - 1]
    pts = [(x, y_in, z_in), (x, layer, z_in), (x, layer, z)]
    if layer == L2 and name not in ("3V3", "GND"):
        pts.append((x, L1, z))
    return pts + [(side * 6.8, pts[-1][1], z)]


W = {}
YF = 4.4                       # behind the TFT board
YA, YB, YC = 14.7, 16.0, 17.3  # planes behind the battery, below the XIAO
YT = 17.6                      # TFT leads turn sideways here
YR = 20.9                      # leads past the buzzer, along the lid
zl, zb, zz, yp = c.POT_Z + 14.24, c.BTN[0][1], c.BUZ_Z, c.POT_Y    # pot lugs, button tabs, buzzer
# --- TFT: ribbon flat behind the board, under the tray. Signals go on to the XIAO, power to the pot ---
tft = [None, None, ("SCL", 1, "D8", 3, L1, 4),
       ("SDA", 1, "D10", 3, L2, 6), ("RES", -1, "D6", 4, L1, 3), ("DC", -1, "D4", 3, L1, 5),
       ("CS", -1, "D5", 4, L2, 7)]
for k, t in enumerate(tft):
    if t is None:
        continue
    n, side, p, col, layer, row = t
    xh, xr, z = -8.89 + 2.54 * k, PITCH * (k - 3.5), -8.0 - 1.3 * row
    W[f"tft_{n}"] = [(xh, YF, 18.2), (xh, YF, 15), (xr, YF, 6), (xr, YF, z), (xr, YT, z)] + \
        pin(side, p, col, layer, z, YT)
# backlight always on: a jumper across the screen's own pins, no wire of its own
W["tft_BLK"] = [(8.89, YF, 18.2), (8.89, YF + 1.2, 18.2), (-6.35, YF + 1.2, 18.2), (-6.35, YF, 18.2)]
# the pot's outer legs are the 3V3 and ground bus: one lead each to the XIAO
W["tft_GND"] = [(-8.89, YF, 18.2), (-8.89, YF, 15), (-3.5 * PITCH, YF, 6), (-3.5 * PITCH, YF, -8), (-3.5 * PITCH, YF + 1.2, -8),
                (11.4, YF + 1.2, -8), (11.4, yp + 5, -8), (9.4, yp + 5, -8), (10.0, yp + 5, zl)]
W["tft_VCC"] = [(-6.35, YF, 18.2), (-6.35, YF, 15), (-2.5 * PITCH, YF, 6), (-2.5 * PITCH, YF, -9.3), (-2.5 * PITCH, YF + 1.2, -9.3),
                (10.0, YF + 1.2, -9.3), (10.0, yp - 5, zl)]
# --- pot: over the ribbon, between the tray and the lid ---
W["pot_3V3"] = [(10.0, yp - 5, zl), (8.8, yp - 5, zl), (8.6, yp - 5, zl - 1.4), (8.6, YB, zl - 1.4), (8.6, YB, -5.2)] + \
    pin(1, "3V3", 2, L1, -5.2, YB)
W["pot_GND"] = [(10.0, yp + 5, zl), (9.4, yp + 5, zl), (9.4, yp + 5, -3.8), (9.4, YB, -3.8)] + pin(1, "GND", 1, L1, -3.8, YB)
W["pot_wiper"] = [(10.0, yp, zl), (7.2, yp, zl), (7.2, YA, zl), (7.2, YA, -2.4)] + pin(-1, "D1", 2, L1, -2.4, YA)
# --- buttons and buzzer: up the middle, then up the left ---
W["buzzer"] = [(-5.5, yp - 0.6, zz + 2.6), (-5.3, 12.6, zz + 0.9), (4.4, 12.6, zz + 0.9), (4.4, 12.6, -17)] + pin(1, "D7", 4, L1, -17, 12.6)     # over the pot body
W["button_left"] = [(-6.85, 12.6, zb), (-2.5, 14.3, zb), (-2.5, 14.3, zz - 0.5)] + pin(-1, "D3", 3, L2, zz - 0.5, 14.3)
W["button_right"] = [(6.85, 12.6, zb), (3.5, 12.9, zb), (3.5, 12.9, zz - 1.9)] + pin(-1, "D0", 2, L2, zz - 1.9, 12.9)
# --- ground chain: pot to buzzer to both buttons ---
zp, yl = c.PL_Z, c.LAT_Y0 + 0.85
W["gnd_a"] = [(-5.5, yp - 0.6, zz - 4.5), (-5.5, 15.6, zz - 4.5), (4.5, 15.6, zz - 4.5), (4.5, 15.6, -11.2), (10.0, yp + 5, zl)]
W["gnd_b"] = [(-11.5, 11.2, zb), (-11.5, 11.2, zb - 3.4), (11.5, 11.2, zb - 3.4), (11.5, 11.2, zb)]
W["gnd_c"] = [(-5.5, yp - 0.6, zz - 4.5), (-5.5, 14.4, zz - 7.6), (-11.5, 14.4, zz - 7.6), (-11.5, 13.4, zb)]
# --- power: battery to latch IN, latch OUT+ (out_a) and OUT- (out_b) to the BAT pads ---
W["bat_a"] = [(-1, 10.8, -5.3), (-1, YA, -5.3), (-10.9, YA, -5.3), (-10.9, YA, -7.6), (-14.35, YA, -7.6),
              (-14.35, YR, -7.6), (-14.35, YR, zp + 3.6), (-12.7, yl, zp + 3.6)]
W["bat_b"] = [(0.5, 10.8, -5.3), (0.5, YB, -5.3), (-9.6, YB, -5.3), (-9.6, YB, -7.6), (-13, YB, -7.6),
              (-13, YR, -7.6), (-13, YR, zp + 5.6), (-12.7, yl, zp + 5.6)]
W["out_a"] = [(-12.7, yl, zp - 1.6), (-15.7, YR, zp - 1.6), (-15.7, YR, -10.4), (-15.7, YC, -10.4), (-8.2, YC, -10.4),
              (-8.2, YC, -5.4), (-COL[0], YC, -5.4), (-COL[0], L2, -5.4), (-COL[0], L2, BAT_PADS[1] + 1), (-1, YP, BAT_PADS[1] + 1)]
W["out_b"] = [(-12.7, yl, zp - 3.8), (-17.05, YR, zp - 3.8), (-17.05, YR, -9.0), (-17.05, YC, -9.0), (-9.5, YC, -9.0),
              (-9.5, YC, -4.0), (-COL[0], YC, -4.0), (-COL[0], L1, -4.0), (-COL[0], L1, BAT_PADS[1] - 0.9), (1, YP, BAT_PADS[1] - 0.9)]

# same net: these may touch
SAME = [{"tft_VCC", "pot_3V3", "tft_BLK"}, {"tft_GND", "pot_GND", "gnd_a", "gnd_b", "gnd_c"}]
# spare length from cut_list() folds up between the pot and the buzzer
SLACK = (-3.6, 4.8, 3.3, 12.0, -32.0, -19.0)


def seg_gap(p1, q1, p2, q2):
    """Shortest distance between two segments."""
    sub = lambda a, b: [x - y for x, y in zip(a, b)]
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    cl = lambda v: max(0.0, min(1.0, v))
    d1, d2, r = sub(q1, p1), sub(q2, p2), sub(p1, p2)
    a, e, b = dot(d1, d1), dot(d2, d2), dot(d1, d2)
    cc, f = dot(d1, r), dot(d2, r)
    den = a * e - b * b
    s = cl((b * f - cc * e) / den) if den > 1e-9 else 0.0
    t = (b * s + f) / e
    if t < 0:
        s, t = cl(-cc / a), 0.0
    elif t > 1:
        s, t = cl((b - cc) / a), 1.0
    return dist([p + s * d for p, d in zip(p1, d1)], [p + t * d for p, d in zip(p2, d2)])


def wire_gaps():
    """(gap between insulation, wire, wire, where) for every pair, smallest first."""
    out = []
    for (na, a), (nb, b) in combinations(W.items(), 2):
        if any({na, nb} <= s for s in SAME):
            continue
        g = min((seg_gap(p, q, r, s), p, q) for p, q in zip(a, a[1:]) for r, s in zip(b, b[1:]))
        out.append((g[0] - D, na, nb, g[1:]))
    return sorted(out)


LID_ONLY, FRONT_ONLY = ("out_a", "out_b"), ("gnd_a", "gnd_b", "gnd_c", "tft_BLK", "tft_VCC", "tft_GND")
END, SPARE = 3, 6              # stripped at each end; extra for hand soldering


def length(pts):
    return sum(dist(p, q) for p, q in zip(pts, pts[1:]))


def cut_list():
    """{wire: (routed length, extra to open the lid flat, length to cut)}, mm.

    The lid opens like a book, 180 degrees about the buzzer side (-x). From where a wire leaves the
    front half it must reach its joint on the opened lid in a straight line."""
    out = {}
    for n, pts in W.items():
        extra = 0.0
        if n not in LID_ONLY + FRONT_ONLY:
            i = max([k for k, q in enumerate(pts[:-1]) if q[1] <= YT + 0.01] or [0])
            x, y, z = pts[-1]
            extra = max(0.0, dist(pts[i], (-2 * c.X - x, 2 * c.Y_SEAM - y, z)) - length(pts[i:]))
        out[n] = (length(pts), extra, 5 * ceil((length(pts) + extra + 2 * END + SPARE) / 5))
    return out


def solids(names=None, only_lid=False):
    """Tubes with ball joints. only_lid: the parts that travel with the lid."""
    from build123d import Compound, Cylinder, Plane, Pos, Sphere, Vector
    s = []
    for n, pts in W.items():
        if names and n not in names:
            continue
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            if only_lid and min(p[1], q[1]) < 17:
                continue
            v = Vector(*q) - Vector(*p)
            if v.length < 1e-6:
                continue
            mid = (Vector(*p) + Vector(*q)) * 0.5
            s += (Plane(origin=mid, z_dir=v).location * Cylinder(D / 2, v.length)).solids()
            if i:
                s += (Pos(*p) * Sphere(D / 2)).solids()
    return Compound(children=s)


if __name__ == "__main__":
    g = wire_gaps()
    print("overlapping pairs:", sum(x[0] < -1e-6 for x in g))
    for x in g[:12]:
        print(f"  {x[0]:+.2f}  {x[1]} / {x[2]}  near {x[3]}")
    cuts = cut_list()
    print("routed + to open the lid = cut")
    for n, (a, b, cut) in cuts.items():
        print(f"  {n:13s} {a:4.0f} + {b:3.0f}  cut {cut}")
    x0, x1, y0, y1, z0, z1 = SLACK
    # stripped ends do not fold; the out_ leads stay on the lid
    spare = sum(cut - a - 2 * END for n, (a, b, cut) in cuts.items() if n not in LID_ONLY + FRONT_ONLY)
    print(f"spare to fold: {spare:.0f} mm, {spare * D * D * 0.785 / ((x1 - x0) * (y1 - y0) * (z1 - z0)):.0%} of the slack box")
