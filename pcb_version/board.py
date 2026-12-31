"""Carrier board: writes tamagotchi-carrier.kicad_pcb from dims.py (holes, nets, routing, silkscreen).
Run with the system Python (KiCad's pcbnew):  python3 board.py     then the DRC and renders in README.md
Two layers, all through-hole, soldered by hand. F.Cu faces the screen, B.Cu carries the ESP and the latch.
"""
import heapq
import json
import multiprocessing as mp
import random
from pathlib import Path

import pcbnew as k
import dims as d

HERE = Path(__file__).parent
NAME = "tamagotchi-carrier"
REV = "A"
MM = k.FromMM
P = lambda x, z: k.VECTOR2I(MM(100 + x), MM(100 - z))           # seen from the front, like the case
CLEAR, SIG, PWR = 0.22, 0.25, 0.5
WIDTH = {"CELL": PWR, "CELLN": PWR, "VSW": PWR, "3V3": 0.4, "GND": 0.4}
EDGE = 0.45                                                      # OSH Park asks 0.381
PIN = {"BUZ+": "+D7", "BUZ-": "-", "SEL": "D3", "SEL GND": "G", "CELL+": "+", "CELL-": "-", "START": "D0", "START GND": "G",
       "POT 3V3": "3V3", "POT D1": "D1", "POT GND": "G"}
GROUP = {"BZ": ("BUZ+", "BUZ-"), "SEL": ("SEL", "SEL GND"), "CELL": ("CELL+", "CELL-"), "START": ("START", "START GND"), "POT": ("POT 3V3", "POT GND")}

b = k.CreateEmptyBoard()
b.SetCopperLayerCount(2)
ds = b.GetDesignSettings()
ds.SetBoardThickness(MM(d.PCB_T))
ds.m_TrackMinWidth, ds.m_MinClearance = MM(0.1524), MM(0.1524)
ds.m_CopperEdgeClearance, ds.m_ViasMinSize, ds.m_MinThroughDrill = MM(0.381), MM(0.508), MM(0.254)
ds.m_SolderMaskExpansion = MM(0.0508)
tb = b.GetTitleBlock()
tb.SetTitle("Tamagotchi carrier board"); tb.SetRevision(REV)

net_of = {pin: net for net, pins in d.NETS.items() for pin in pins}
nets = {}
for n in d.NETS:
    nets[n] = k.NETINFO_ITEM(b, n)
    b.Add(nets[n])
pads = []                                                        # x, z, half width, half height, net


def text(owner, s, x, z, size, layer, angle=0, bold=False):
    t = k.PCB_TEXT(owner)
    t.SetText(s); t.SetPosition(P(x, z)); t.SetLayer(layer); t.SetTextAngleDegrees(angle)
    t.SetTextSize(k.VECTOR2I(MM(size), MM(size))); t.SetTextThickness(MM(max(0.13, size * 0.16)))
    t.SetMirrored(layer in (k.B_SilkS, k.B_Fab))
    b.Add(t)


def line(pts, layer, w=0.15):
    for p, q in zip(pts, pts[1:]):
        s = k.PCB_SHAPE(b, k.SHAPE_T_SEGMENT)
        s.SetStart(P(*p)); s.SetEnd(P(*q)); s.SetLayer(layer); s.SetWidth(MM(w))
        b.Add(s)


def rect(x0, x1, z0, z1, layer, w=0.15):
    line([(x0, z0), (x1, z0), (x1, z1), (x0, z1), (x0, z0)], layer, w)


def footprint(ref, value, prefix, holes, drill, size, first, on_back):
    fp = k.FOOTPRINT(b)
    fp.SetReference(ref); fp.SetValue(value)
    fp.SetFPID(k.LIB_ID("carrier", value.replace(" ", "_")))
    fp.SetAttributes(k.FP_THROUGH_HOLE)
    fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    x0, z0 = next(iter(holes.values()))
    fp.SetPosition(P(x0, z0))
    for name, (x, z) in holes.items():
        p = k.PAD(fp)
        p.SetNumber(name); p.SetAttribute(k.PAD_ATTRIB_PTH); p.SetLayerSet(k.PAD.PTHMask())
        w, h = size
        p.SetShape(k.PAD_SHAPE_RECTANGLE if name == first else k.PAD_SHAPE_CIRCLE if w == h else k.PAD_SHAPE_OVAL)
        p.SetSize(k.VECTOR2I(MM(w), MM(h)))
        p.SetDrillSize(k.VECTOR2I(MM(drill), MM(drill)))
        p.SetPosition(P(x, z))
        net = net_of.get(f"{prefix} {name}")
        if net:
            p.SetNet(nets[net])
        fp.Add(p)
        pads.append((x, z, w / 2, h / 2, net))
    b.Add(fp)


footprint("J1", "Screen 1.54 ST7789", "scr", d.SCREEN_HOLES, 1.0, (1.6, 1.6), "GND", False)
footprint("U1", "XIAO ESP32-S3 Plus", "esp", {**d.ESP_HOLES, **d.BAT_HOLES}, 1.0, (1.6, 1.6), "5V", True)
footprint("SW1", "YR-1006 latch", "lat", d.LATCH_HOLES, 1.0, (2.0, 2.0), "IN+", True)
footprint("J2", "Wires", "w", d.WIRE_HOLES, 0.8, (1.3, 1.7), None, True)
# the ESP's battery pads are 2.5 x 1.1, 0.9 apart: a 1.0 x 2.4 plated slot under each, to solder through from the screen side.
# Its 14 pads run 0.65 past the module's edge, so it can also be soldered from outside with its pins removed.
SLOT, SLOT_PAD, ESP_OUT = d.SLOT, d.SLOT_PAD, d.ESP_PAD_X[1]
for p in b.FindFootprintByReference("U1").Pads():
    if p.GetNumber().startswith("BAT"):
        p.SetShape(k.PAD_SHAPE_OVAL); p.SetSize(k.VECTOR2I(MM(SLOT_PAD[0]), MM(SLOT_PAD[1])))
        p.SetDrillShape(k.PAD_DRILL_SHAPE_OBLONG); p.SetDrillSize(k.VECTOR2I(MM(SLOT[0]), MM(SLOT[1])))
    else:
        side = 1 if p.GetPosition().x > MM(100) else -1
        p.SetShape(k.PAD_SHAPE_OVAL)
        p.SetSize(k.VECTOR2I(MM(ESP_OUT - 6.82), MM(1.6))); p.SetOffset(k.VECTOR2I(MM(side * ((ESP_OUT + 6.82) / 2 - 7.62)), 0))
for i, q in enumerate(pads):
    if (q[0], q[1]) in d.ESP_HOLES.values():
        pads[i] = ((1 if q[0] > 0 else -1) * (ESP_OUT + 6.82) / 2, q[1], (ESP_OUT - 6.82) / 2, 0.8, q[4])
z0, z1 = d.SCREEN_PAD
for p in b.FindFootprintByReference("J1").Pads():
    if p.GetNumber() != "GND":
        p.SetShape(k.PAD_SHAPE_OVAL)
    p.SetSize(k.VECTOR2I(MM(1.3), MM(z1 - z0))); p.SetOffset(k.VECTOR2I(0, MM(19.16 - (z0 + z1) / 2)))
for i, q in enumerate(pads):
    if q[1] == 19.16:
        pads[i] = (q[0], (z0 + z1) / 2, 0.65, (z1 - z0) / 2, q[4])
for i, q in enumerate(pads):
    if (q[0], q[1]) in d.BAT_HOLES.values():
        pads[i] = (q[0], q[1], SLOT_PAD[0] / 2 + 0.4, SLOT_PAD[1] / 2 + 0.4, q[4])      # 0.4 more room: much solder goes here

# --- outline ---
r = 0.5
tw, tz = d.TONGUE
main = [(-d.BX, d.BZ0), (d.NOTCH_X, d.BZ0), (d.NOTCH_X, d.NOTCH_Z), (d.BX, d.NOTCH_Z), (d.BX, d.BZ1), (-d.BX, d.BZ1), (-d.BX, d.BZ0)]
out = [main[0], (-tw, d.BZ0), (-tw, tz), (tw, tz), (tw, d.BZ0)] + main[1:]      # with the screw tab; no copper on it
line(out, k.Edge_Cuts, 0.1)
fp = k.FOOTPRINT(b)
fp.SetReference("H1"); fp.SetValue("M2"); fp.SetFPID(k.LIB_ID("carrier", "M2_hole")); fp.SetPosition(P(*d.SCREW))
fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
fp.SetAttributes(k.FP_EXCLUDE_FROM_BOM | k.FP_EXCLUDE_FROM_POS_FILES)
p = k.PAD(fp)
p.SetAttribute(k.PAD_ATTRIB_NPTH); p.SetLayerSet(k.PAD.UnplatedHoleMask()); p.SetShape(k.PAD_SHAPE_CIRCLE)
p.SetSize(k.VECTOR2I(MM(2.2), MM(2.2))); p.SetDrillSize(k.VECTOR2I(MM(2.2), MM(2.2))); p.SetPosition(P(*d.SCREW))
fp.Add(p); b.Add(fp)

# --- routing: negotiated congestion on a 0.15 mm grid. Nets may overlap at first; every shared cell gets dearer each
# round and only nets in conflict are torn up, until none is left. 
G = 0.15
NX, NZ = int(2 * d.BX / G) + 1, int((d.BZ1 - d.BZ0) / G) + 1
N = NX * NZ
gx = lambda i: -d.BX + i * G
gz = lambda j: d.BZ0 + j * G
VIA_R, VIA_COST = 0.3, 30


def on_board(x, z, m):
    return -d.BX + m <= x <= d.BX - m and d.BZ0 + m <= z <= d.BZ1 - m and not (x > d.NOTCH_X - m and z < d.NOTCH_Z + m)


def pad_gap(x, z, p):
    rr = min(p[2], p[3])
    dx, dz = max(abs(x - p[0]) - (p[2] - rr), 0), max(abs(z - p[1]) - (p[3] - rr), 0)
    return (dx * dx + dz * dz) ** 0.5 - rr


def seg(x, z, a, c_):
    vx, vz = c_[0] - a[0], c_[1] - a[1]
    t = max(0, min(1, ((x - a[0]) * vx + (z - a[1]) * vz) / ((vx * vx + vz * vz) or 1)))
    return ((x - a[0] - t * vx) ** 2 + (z - a[1] - t * vz) ** 2) ** 0.5


def static_map(net, half):
    """Cells where copper of this half width would hit the edge or another net's pad (pads go through both layers)."""
    bad = bytearray(N)
    others = [p for p in pads if p[4] != net or net is None]
    for i in range(NX):
        x = gx(i)
        near = [p for p in others if abs(x - p[0]) < p[2] + half + CLEAR]
        for j in range(NZ):
            z = gz(j)
            if not on_board(x, z, EDGE + half) or any(pad_gap(x, z, p) < half + CLEAR - 1e-6 for p in near):
                bad[i * NZ + j] = 1
    return bad


DIRS = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]


def disc(rad):
    q = int(rad / G) + 1
    return [a * NZ + c_ for a in range(-q, q + 1) for c_ in range(-q, q + 1) if (a * a + c_ * c_) ** 0.5 * G < rad - 1e-6]


def search(starts, goal, bad, badv, occ, hist, press):
    """occ[l][cell]: how many other nets' keep-outs cover it (for this net's width)."""
    ti, tj = divmod(goal, NZ)
    pq, prev, best = [], {}, {}
    for s in starts:
        best[s] = 0
        i, j = divmod(s[0], NZ)
        heapq.heappush(pq, (max(abs(i - ti), abs(j - tj)), 0, s, -1, None))
    while pq:
        f, g, s, dr, pv = heapq.heappop(pq)
        if s in prev:
            continue
        prev[s] = pv
        n, l = s
        if n == goal:
            path = []
            while s is not None:
                path.append(s); s = prev[s]
            return path[::-1]
        i, j = divmod(n, NZ)
        for nd, (di, dj, cost) in enumerate(DIRS):
            a, c_ = i + di, j + dj
            if not (0 <= a < NX and 0 <= c_ < NZ):
                continue
            m = a * NZ + c_
            if bad[m] or (m, l) in prev:
                continue
            ng = g + cost * (1 + hist[l][m] + press * occ[l][m]) + (0 if dr in (-1, nd) else 0.6)
            if ng < best.get((m, l), 1e9):
                best[m, l] = ng
                heapq.heappush(pq, (ng + max(abs(a - ti), abs(c_ - tj)), ng, (m, l), nd, s))
        o = (n, 1 - l)
        if not badv[n] and o not in prev:
            ng = g + VIA_COST + 3 * press * (occ[0][n] + occ[1][n])
            if ng < best.get(o, 1e9):
                best[o] = ng
                heapq.heappush(pq, (ng + max(abs(i - ti), abs(j - tj)), ng, o, -1, s))
    return None


def solve(seed=0, rounds=45):
    """One attempt. The seed shuffles the order and changes how dear a via is. None if nets still clash at the end."""
    global VIA_COST
    rnd_ = random.Random(seed)
    VIA_COST = rnd_.choice((14, 20, 30, 45))
    order = [n for n in d.NETS if n != "GND"]
    if seed:
        rnd_.shuffle(order)
    order = order + ["GND"]      # ground is routed too, then poured: no pad hangs on one spoke
    half = {n: WIDTH.get(n, SIG) / 2 for n in order}
    classes = sorted(set(half.values()))
    stat = {n: static_map(n, half[n]) for n in order}
    statv = {}
    for n in order:                                              # vias also keep off every pad, their own net's too
        v = static_map(n, VIA_R)
        for p in pads:
            for i in range(max(0, int((p[0] - 2 + d.BX) / G)), min(NX, int((p[0] + 2 + d.BX) / G) + 1)):
                for j in range(max(0, int((p[1] - 2 - d.BZ0) / G)), min(NZ, int((p[1] + 2 - d.BZ0) / G) + 1)):
                    if pad_gap(gx(i), gz(j), p) < VIA_R + 0.1:
                        v[i * NZ + j] = 1
        statv[n] = v
    cell = lambda p: round((p[0] + d.BX) / G) * NZ + round((p[1] - d.BZ0) / G)
    occ = {h: [[0] * N, [0] * N] for h in classes}
    hist = [[0.0] * N, [0.0] * N]
    cover, paths = {}, {}

    def stamp(n, sign):
        for h in classes:
            for l, m in cover[n][h]:
                occ[h][l][m] += sign

    def cover_of(n):
        res = {}
        for h in classes:
            dt, dv, cs = disc(half[n] + CLEAR + h), disc(VIA_R + CLEAR + h), set()
            for path in paths[n]:
                for (m, l), nxt in zip(path, path[1:] + [None]):
                    cs.update((l, m + o) for o in dt if 0 <= m + o < N)
                    if nxt and nxt[1] != l:
                        cs.update((q, m + o) for o in dv for q in (0, 1) if 0 <= m + o < N)
            res[h] = cs
        return res

    todo, press = list(order), 0.5
    for rnd in range(rounds):
        for n in todo:
            if n in cover:
                stamp(n, -1)
            pts = [cell(p) for p in pads if p[4] == n]
            tree, left, paths[n] = {(pts[0], 0), (pts[0], 1)}, pts[1:], []
            left.sort(key=lambda m: abs(m // NZ - pts[0] // NZ) + abs(m % NZ - pts[0] % NZ))
            for t in left:
                path = search(tree, t, stat[n], statv[n], occ[half[n]], hist, press)
                if path is None:
                    raise SystemExit(f"{n}: pads boxed in even with nothing else routed")
                paths[n].append(path)
                tree.update(path); tree.update({(t, 0), (t, 1)})
            cover[n] = cover_of(n); stamp(n, 1)
        clash = {}
        for n in order:
            o = occ[half[n]]
            own = cover[n][half[n]]
            hit = [(m, l) for path in paths[n] for m, l in path if o[l][m] - ((l, m) in own) > 0]
            for m, l in hit:
                hist[l][m] += 0.6
            if hit:
                clash[n] = len(hit)
        if not clash:
            break
        todo, press = sorted(clash, key=lambda n: (rnd + order.index(n)) % len(order)), press * 1.3
    else:
        return None
    tracks, vias = [], []
    xy = {(cell(p), p[4]): (p[0], p[1]) for p in pads}
    for n in order:
        at = lambda m: xy.get((m, n), (gx(m // NZ), gz(m % NZ)))
        for path in paths[n]:
            run = [path[0]]
            for a, c_ in zip(path, path[1:] + [None]):
                if c_ is None or c_[1] != a[1]:
                    keep = [run[0]] + [run[q] for q in range(1, len(run) - 1) if run[q][0] - run[q - 1][0] != run[q + 1][0] - run[q][0]] + run[-1:]
                    tracks += [(n, a[1], at(p[0]), at(q[0]), WIDTH.get(n, SIG)) for p, q in zip(keep, keep[1:]) if p != q]
                    if c_:
                        vias.append((n, *at(a[0]))); run = [c_]
                else:
                    run.append(c_)
    return tracks, vias


def best_route(tries=48):
    """Many attempts side by side; fewest vias wins, then the shortest copper."""
    with mp.get_context("fork").Pool(min(10, mp.cpu_count())) as pool:
        res = [(len(q[1]), sum(((a[0] - c_[0]) ** 2 + (a[1] - c_[1]) ** 2) ** 0.5 for _, _, a, c_, _ in q[0]), n, q)
               for n, q in enumerate(pool.imap(solve, range(tries))) if q]
    if not res:
        raise SystemExit("no attempt could be routed: give the board more room")
    v, l, n, q = min(res, key=lambda t: t[:3])
    print(f"  {len(res)} of {tries} attempts routed; best is no. {n}: {v} vias, {l:.0f} mm")
    return q


def ground():
    for layer in (k.F_Cu, k.B_Cu):
        z = k.ZONE(b)
        z.SetLayer(layer); z.SetNet(nets["GND"]); z.SetZoneName("GND " + ("front" if layer == k.F_Cu else "back"))
        ch = k.SHAPE_LINE_CHAIN()
        for x, y in main[:-1]:
            ch.Append(P(x, y))
        ch.SetClosed(True)
        z.Outline().AddOutline(ch)
        z.SetLocalClearance(MM(0.25)); z.SetMinThickness(MM(0.25))
        z.SetPadConnection(k.ZONE_CONNECTION_THERMAL)            # ground pins stay easy to solder by hand
        z.SetThermalReliefGap(MM(0.3)); z.SetThermalReliefSpokeWidth(MM(0.4))
        b.Add(z)
    # no pour under the ESP's own underside pads
    z = k.ZONE(b)
    z.SetIsRuleArea(True); z.SetLayer(k.B_Cu); z.SetZoneName("under ESP")
    z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False)
    z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    ch = k.SHAPE_LINE_CHAIN()
    for x, y in ((-6.4, d.ESP_BOT + 0.4), (6.4, d.ESP_BOT + 0.4), (6.4, d.ESP_TOP), (-6.4, d.ESP_TOP)):
        ch.Append(P(x, y))
    ch.SetClosed(True); z.Outline().AddOutline(ch); b.Add(z)


def silk():
    B, F = k.B_SilkS, k.F_SilkS
    e = 8.9
    line([(-e, d.ESP_BOT + 1.6), (-e, d.ESP_BOT), (e, d.ESP_BOT), (e, d.ESP_BOT + 1.6)], B)
    rect(-e, e, d.ESP_BOT, d.ESP_TOP, k.B_Fab, 0.1)
    text(b, "ESP", 0, 13.4, 1.0, B); text(b, "USB up", 0, 11.9, 0.9, B); text(b, "parts out", 0, 10.5, 0.9, B)
    # latch outline and names (on the board under the module's corners, and beside them on the screen side)
    x, z, q = d.LATCH_X, d.LATCH_Z, 7.5
    rect(x - q, x + q, z - q, z + q, k.B_Fab, 0.1)
    bx, bz = d.BTN_PWR
    for lay in (B,):
        c_ = k.PCB_SHAPE(b, k.SHAPE_T_CIRCLE)
        c_.SetCenter(P(bx, bz)); c_.SetEnd(P(bx + 1.6, bz)); c_.SetLayer(lay); c_.SetWidth(MM(0.15)); b.Add(c_)
    text(b, "LATCH YR-1006", x, z - 1.2, 0.9, B); text(b, "button this end", x, z + 1.6, 0.8, B)
    for lay in (B, F):
        for n, (hx, hz) in d.LATCH_HOLES.items():
            s = 1 if n.startswith("IN") else -1
            text(b, n, hx + (2.9 if hx < x else -2.9), hz, 0.8, lay)
        for n, (hx, hz) in d.WIRE_HOLES.items():
            text(b, PIN[n], hx + (0.25 if n == "BUZ+" else 0.12 if n == "BUZ-" else 0), hz - 1.36, 0.8 if len(PIN[n]) < 3 else 0.6, lay)
        for n, (p, q) in GROUP.items():                          # each part's holes side by side, bracketed, under its name
            (x0, hz), (x1, _) = d.WIRE_HOLES[p], d.WIRE_HOLES[q]
            line([(x0 - 0.5, hz - 1.92), (x1 + 0.5, hz - 1.92)], lay)
            text(b, n, (x0 + x1) / 2, hz - 2.48, 0.7, lay)
        for n, (hx, hz) in d.ESP_HOLES.items():
            text(b, n, hx + (1.95 if hx < 0 else -1.95), hz, 0.8, lay)
        for n, (hx, hz) in d.BAT_HOLES.items():
            text(b, n[-1], hx * 2.45, hz, 1.2, lay)
    text(b, "ESP BAT", 0, d.ESP_TOP - 18.3, 0.8, F); text(b, "solder here", 0, d.ESP_TOP - 19.4, 0.7, F)
    for n, (hx, hz) in d.SCREEN_HOLES.items():
        text(b, n, hx, hz - 1.45, 0.7, F)
    text(b, "SCREEN", 0, 13.6, 1.0, F); text(b, "this side", 0, 12.2, 0.8, F)
    text(b, f"tamagotchi carrier {REV}", x, z - 3.0, 0.8, F); text(b, "2026-12", x, z - 4.4, 0.8, F)
    text(b, "foam tape here", x, z + 1.0, 0.9, F)


if __name__ == "__main__":
    tracks, vias = best_route()
    lay = {0: k.F_Cu, 1: k.B_Cu}
    for net, l, a, c_, w in tracks:
        t = k.PCB_TRACK(b)
        t.SetStart(P(*a)); t.SetEnd(P(*c_)); t.SetWidth(MM(w)); t.SetLayer(lay[l]); t.SetNet(nets[net]); b.Add(t)
    for net, x, z in vias:
        v = k.PCB_VIA(b)
        v.SetPosition(P(x, z)); v.SetWidth(MM(2 * VIA_R)); v.SetDrill(MM(0.3)); v.SetNet(nets[net]); b.Add(v)
    ground(); silk()
    f = str(HERE / f"{NAME}.kicad_pcb")
    b.BuildConnectivity()
    k.ZONE_FILLER(b).Fill(b.Zones())
    k.SaveBoard(f, b)
    pro = HERE / f"{NAME}.kicad_pro"
    pro.write_text(json.dumps({"board": {"design_settings": {"rules": {
        "min_clearance": 0.1524, "min_track_width": 0.1524, "min_via_diameter": 0.508, "min_through_hole_diameter": 0.254,
        "min_via_annular_width": 0.127, "min_copper_edge_clearance": 0.381, "min_hole_to_hole": 0.25, "min_hole_clearance": 0.2, "min_resolved_spokes": 1,
        "min_text_height": 0.6, "min_text_thickness": 0.1}, "rule_severities": {"lib_footprint_issues": "ignore"}}},
        "net_settings": {"classes": [{"name": "Default", "clearance": 0.2, "track_width": SIG, "via_diameter": 0.6, "via_drill": 0.3}]},
        "meta": {"filename": pro.name, "version": 3}, "pcbnew": {}, "schematic": {}}, indent=1))
    a = 2 * d.BX * (d.BZ1 - d.TONGUE[1])
    print(f"{f}\n{len(tracks)} tracks, {len(vias)} vias; board {2 * d.BX:.1f} x {d.BZ1 - d.TONGUE[1]:.1f} mm, {a / 645.16:.2f} sq in = ${a / 645.16 * 5:.2f} for three at OSH Park")
