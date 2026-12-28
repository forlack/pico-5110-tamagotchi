"""Tamagotchi case, thin version: FRONT + TRAY (battery) + BACK (lid with the XIAO and
the power latch) + KNOB + PLUNGER.

Iteration on the original Onshape case (39 x 64 mm, stacked slabs, 45 deg corner posts, M2 screws
into side-loaded nuts). Same layout: TFT behind the window, pot right, buzzer grille left, two
buttons below. 42.4 x 74 x 27.9 mm: the battery lies sideways behind the TFT, above the pot,
instead of behind everything.
  X = width, Y = depth (front face -3, back 24.9), Z = height (0 = window centre).
Each part is modelled in place, then turned so its bed face is Z=0 for export.
Run: ~/.local/venvs/cad/bin/python case.py     (writes stl/ and step/)
"""
from math import cos, sin, radians, sqrt
from pathlib import Path
from build123d import *

HERE = Path(__file__).parent

BAT = (35.0, 25.0, 6.0)        # X, Z, Y: nominal cell, "about": MEASURE YOURS
BAT_GAP = 0.6                  # each side; also in thickness, for swelling

# --- outline ---
WALL = 3.0
DROP = 10.0                    # buttons, pot and buzzer sit this much lower than the original
XI = BAT[0] / 2 + 0.7          # 18.2 (was 16.5): inside 36.4 x 68 mm
X = XI + WALL                  # 21.2: 42.4 mm wide (was 39)
Z0, Z1 = -39.74 - DROP, 24.26  # 74 mm tall (was 64)
ZI0, ZI1 = Z0 + WALL, Z1 - WALL

# --- depth stack: TFT, wires, tray, battery, XIAO, wires. Room for hand soldering at both wire gaps ---
Y_FACE = -3.0
Y_TFT = 2.78                   # back of the TFT board
Y_TRAY = 6.1                   # tray front: 3.3 mm for the TFT solder joints and wires
TRAY_T = 1.2
Y_BAT = Y_TRAY + TRAY_T        # 7.3
Y_BAT1 = Y_BAT + BAT[2] + BAT_GAP   # 13.9
Y_SEAM = 22.5                  # FRONT | BACK
FLOOR = 2.4
Y_BACK = Y_SEAM + FLOOR        # 24.9

# --- edges ---
CH_EDGE = 1.5                  # the four long edges
CH_FACE = 1.0                  # around the front and back faces

# --- corner screws: M2 x 8 from the back into M2 nuts ---
SCREW_IN = 4.0                 # from both outside faces (was 3.09: 0.69 mm wall at the nut)
POST_LEG = 5.7                 # corner post (was 3.0: 0.8 mm wall at the hole)
Y_POST = Y_SEAM - 2.4          # FRONT posts end here, BACK's corner bosses drop in on top
BOSS_GAP = 0.2                 # BACK's corner bosses to FRONT's walls
Y_POST_TOP = 13.2              # top posts start here at the wall, sloping 45 deg over the battery
M2_CLEAR = 2.4
NUT_AF = 4.3                   # M2 nut 4.0
NUT_Y = (Y_POST - 4.0, Y_POST - 2.0)
HEAD_D, HEAD_H = 4.4, 2.0      # counterbore, M2 head up to 3.8
SX = X - SCREW_IN
SCREWS = [(sx * SX, z) for sx in (-1, 1) for z in (Z0 + SCREW_IN, Z1 - SCREW_IN)]

# --- front face (original positions; buttons lowered by DROP) ---
WIN = 15.26                    # half window
TFT_HOLES = [(sx * 13.5, z) for sx in (-1, 1) for z in (-20.54, 17.99)]
TFT_PILOT_HOLE, TFT_PILOT = (13.5, -20.54), 1.75
BTN = [(-9.2, -29.26 - DROP), (9.2, -29.26 - DROP)]
BTN_D, BTN_CB_D, BTN_WEB = 8.0, 11.0, 2.0

# --- sides ---
POT_Y, POT_Z = Y_TFT + 1.55 + 8.55, -16.74 - DROP    # 12.88: 1.5 mm behind the TFT board
POT_D = 7.4                    # M7 bushing (hole was 7.0)
POT_WEB = 2.0                  # was 1.15
POT_CB_D = 14.6                # nut counterbore, room for a 10 mm socket (was 12.7)
POT_IN = 4.0                   # pad inside the wall: the 7 mm bushing ends flush with the outside
X_POT = XI - POT_IN            # 14.2: the pot's shoulder sits here
SHAFT_OUT = 5.0                # CUT the shaft to this, measured from the end of the bushing (was 9.2)
BUZ_Y, BUZ_Z, BUZ_D = POT_Y, -9.74 - DROP, 12.4   # buzzer 12.0 (recess was 12.0)

# --- battery tray ---
BAT_Z = 7.7                    # cell spans -4.8..20.2
TRAY_X = XI - 0.3
TRAY_Z0, TRAY_Z1 = BAT_Z - BAT[1] / 2 - 0.3 - 1.3, ZI1 - 0.4   # -6.4 .. 20.86
TRAY_RIB = 14.0                # Y of the bottom rib's top, just above the cell

# --- XIAO ESP32-S3 Plus: 21 x 17.8, back towards the lid, USB-C out of the top ---
XI_W, XI_T = 17.8, 1.2
XI_BACK = 18.7                 # Y of the board's back: 3.8 mm above the lid for joints and two layers of wire
XI_TOP = 20.96                 # Z of the USB end of the board
XI_BOT = XI_TOP - 21.07        # -0.11
USB_Y = XI_BACK - 2.8          # 15.9, centre of the connector
USB_W, USB_T = 9.6, 3.8        # shell 8.94 x 3.2
PLUG_W, PLUG_T, USB_WEB = 13.0, 7.2, 1.4   # recess for the plug's moulding (max 12.35 x 6.5)
SLIDE = 0.1                    # board to rail, each side (0.2 printed a little loose)
SLIDE_T = 0.15                 # play in thickness, XIAO and latch (0.25 and 0.3 printed a little loose)
STOP_Z = XI_BOT - 0.2 - 1.9    # M2 x 5 stop screw, 3.8 head
STOP_Y = 21.0                  # its post stays low: the wires soldered under the board slide in over it
STOP_RIB = 6.2                 # post length along Z
XI_LEDGE = 0.45                # the board rests on this much of its edge, clear of the solder on the pins


# --- header stubs: strip the plastic, clip the pins to this. Wires solder to the stubs ---
STUB = 1.5

# --- knob: low cap, flush to the wall ---
# The original knob's style (six flutes, pointer fin on both sides, rounded top) without the skirt:
# the body itself is wide enough to cover the 14.6 nut counterbore.
KNOB_BODY_D, KNOB_FIN, KNOB_GAP = 16.0, 19.0, 0.3
KNOB_FLUTE_R, KNOB_BASE = 1.1, 1.0              # flutes stop 1 mm above the wall side, so no gaps show
KNOB_BORE, KNOB_KEY = 6.2, 0.8                  # original knob's bore and key (shaft slot)
KNOB_ROOF = 1.4
KNOB_H = SHAFT_OUT + 0.3 + KNOB_ROOF - KNOB_GAP  # 6.4; stands 6.7 off the wall (was 15)

# --- power latch: YR-1006, 15 x 15 PCB, switch 3 mm from one edge, 3 mm tall over the PCB's underside
# (measured for the openrower case). Component side towards the lid, slides in from the left.
LAT, LAT_T, LAT_H, LAT_SW = 15.0, 1.6, 3.0, 3.0
PL_X, PL_Z = 0.0, -36.0        # plunger and switch
PL_D, PL_HOLE = 9.0, 9.5       # flush with the back
PL_FL_D, PL_FL_T = 12.0, 1.2   # flange keeps it inside
PL_PLAY = 0.15
LAT_SW_Y = Y_SEAM - PL_FL_T - PL_PLAY    # 21.15: top of the switch
LAT_Y0 = LAT_SW_Y - LAT_H      # 18.15: underside of the PCB
LAT_X1 = PL_X + LAT_SW         # right edge; left edge is LAT_X1 - 15


# --- Wi-Fi / Bluetooth antenna: 40 x 20 film (measured), stuck in a pocket inside BACK between the
# XIAO's stop post and the latch rails. It runs 2 mm under FRONT's side walls, so the film fits uncut.
ANT = (40.0, 20.0, 0.2)
ANT_POCKET = (40.4, 20.4, 1.2)           # deep, to keep the film off the pot; leaves a 1.2 floor
ANT_Z = -16.5                            # centre


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def ycyl(d, x, z, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0)


def xcyl(d, y, z, x0, x1):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(d / 2, x1 - x0)


def ycone(d0, d1, x, z, y0, y1):
    """Diameter d0 at y0, d1 at y1."""
    return Pos(x, (y0 + y1) / 2, z) * Rot(-90, 0, 0) * Cone(d0 / 2, d1 / 2, y1 - y0)


def yprism(pts, y0, y1):
    """Extrude an (x, z) polygon from y0 to y1."""
    f = make_face(Polyline(*[(x, y0, z) for x, z in pts], close=True))
    return extrude(f, amount=y1 - y0, dir=(0, 1, 0))


def slab(y0, y1):
    b = box(-X, X, y0, y1, Z0, Z1)
    return chamfer(b.edges().filter_by(Axis.Y), CH_EDGE)


def corner(sx, sz, leg, y0, y1):
    """45 deg corner post, a hair into the walls so it fuses."""
    zc, e = (ZI1 if sz > 0 else ZI0), 0.2
    return yprism([(sx * (XI + e), zc + sz * e), (sx * (XI - leg - e), zc + sz * e),
                   (sx * (XI + e), zc - sz * (leg + e))], y0, y1)


def slot_z(w, t, y, z0, z1):
    """Obround through the top wall."""
    return Pos(0, y, z0) * extrude(SlotOverall(w, t), amount=z1 - z0)


def plug_recess():
    return slot_z(PLUG_W, PLUG_T, USB_Y, ZI1 + USB_WEB, Z1 + 1)


def build_front():
    p = slab(Y_FACE, Y_SEAM)
    p = chamfer(p.faces().sort_by(Axis.Y)[0].edges(), CH_FACE)
    p -= box(-XI, XI, 0, Y_SEAM, ZI0, ZI1)
    # posts: bottom pair full depth; top pair start behind the battery on a 45 deg slope
    # ledges carry the tray and keep the TFT board centred
    for sx in (-1, 1):
        p += corner(sx, -1, POST_LEG, 0, Y_POST)
        post = corner(sx, 1, POST_LEG, Y_POST_TOP - 1, Y_POST)
        # slope: remove everything in front of y = Y_POST_TOP + distance from the corner
        n = Vector(sx, 0, 1).normalized()
        pl = Plane(origin=(sx * XI, Y_POST_TOP, ZI1), z_dir=(n.X, 1, n.Z))
        post = split(post, bisect_by=pl, keep=Keep.TOP)
        p += post
        p += box(*sorted((sx * (XI + 0.2), sx * 16.5)), -0.2, Y_TRAY, -5.0, 15.0)
    # screws and side-loaded nuts
    for x, z in SCREWS:
        p -= ycyl(M2_CLEAR, x, z, NUT_Y[0] - 1.6, Y_SEAM + 1)
        sx, sz = (1 if x > 0 else -1), (1 if z > 0 else -1)
        k = 1 / sqrt(2)
        r = NUT_AF / 2
        hexa = []
        for i in range(6):
            t = radians(30 + 60 * i)                   # flats perpendicular to u
            u, v = NUT_AF / sqrt(3) * sin(t), NUT_AF / sqrt(3) * cos(t)
            hexa.append((u, v))
        to = lambda u, v: (x + (-sx * k) * u + (-sx * k) * v, z + (-sz * k) * u + (sz * k) * v)
        p -= yprism([to(u, v) for u, v in hexa], *NUT_Y)
        p -= yprism([to(0, -r), to(8, -r), to(8, r), to(0, r)], *NUT_Y)
    # spacers under the TFT board's corners, clear of the glass
    for x, z in TFT_HOLES:
        p += ycyl(6.0, x, z, -0.2, Y_TFT - 1.32) - box(-X, X, -1, 3, -18.6, 16.0)
    # window with a bevel, TFT screws, buttons
    p -= box(-WIN, WIN, Y_FACE - 1, 1, -WIN, WIN)
    b = 0.6
    bev = loft([Plane(origin=(0, Y_FACE, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * Rectangle(2 * (WIN + b), 2 * (WIN + b)),
                Plane(origin=(0, Y_FACE + b, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * Rectangle(2 * WIN, 2 * WIN)])
    p -= bev
    for x, z in TFT_HOLES:                  # the pot covers one nut: that screw cuts into the face
        p -= ycyl(TFT_PILOT if (x, z) == TFT_PILOT_HOLE else M2_CLEAR, x, z, Y_FACE - 1, 3)
        p -= ycone(M2_CLEAR + 0.6, M2_CLEAR, x, z, Y_FACE, Y_FACE + 0.3) if (x, z) != TFT_PILOT_HOLE else \
            ycone(TFT_PILOT + 0.6, TFT_PILOT, x, z, Y_FACE, Y_FACE + 0.3)
    for x, z in BTN:
        p -= ycyl(BTN_D, x, z, Y_FACE - 1, 1)
        p -= ycyl(BTN_CB_D, x, z, Y_FACE + BTN_WEB, 1)
        p -= ycone(BTN_D + 0.8, BTN_D, x, z, Y_FACE, Y_FACE + 0.4)
    # pot: 45 deg pad on the inside, bushing hole, deep nut counterbore, anti-rotation slot (inside only)
    pad = make_face(Polyline((XI + 0.2, 0.8, POT_Z - 8.9), (X_POT, 1.0 + POT_IN, POT_Z - 8.9),
                             (X_POT, Y_SEAM, POT_Z - 8.9), (XI + 0.2, Y_SEAM, POT_Z - 8.9), close=True))
    p += extrude(pad, amount=17.8, dir=(0, 0, 1))
    p -= xcyl(POT_D, POT_Y, POT_Z, X_POT - 1, X + 1)
    p -= xcyl(POT_CB_D, POT_Y, POT_Z, X_POT + POT_WEB, X + 1)
    p -= box(X_POT - 1, X_POT + 3, POT_Y + 6.6, Y_SEAM + 1, POT_Z - 1.5, POT_Z + 1.5)
    # buzzer recess and grille: five holes round a five-point centre (webs were 0.5, now 1.4)
    p -= xcyl(BUZ_D, BUZ_Y, BUZ_Z, -XI - 1, -XI + 1)
    for i in range(5):
        a = radians(90 + 72 * i)
        p -= xcyl(2.0, BUZ_Y + 3.6 * cos(a), BUZ_Z + 3.6 * sin(a), -X - 1, -XI)
    star = [((1.3 if i % 2 else 1.1) * cos(radians(90 + 36 * i)),
             (1.3 if i % 2 else 1.1) * sin(radians(90 + 36 * i))) for i in range(10)]
    f = make_face(Polyline(*[(-X - 1, BUZ_Y + a, BUZ_Z + b) for a, b in star], close=True))
    p -= extrude(f, amount=4, dir=(1, 0, 0))
    # USB-C: slot open to the seam (BACK's tongue closes it), plug recess outside
    p -= slot_z(USB_W, USB_T, USB_Y, ZI1 - 1, Z1 + 1)
    p -= box(-USB_W / 2, USB_W / 2, USB_Y, Y_SEAM + 1, ZI1 - 1, Z1 + 1)
    p -= plug_recess()
    return p


def build_tray():
    """Keeps the cell off the TFT's solder joints. Tilts in under the top posts, with the cell."""
    p = box(-TRAY_X, TRAY_X, Y_TRAY, Y_BAT, TRAY_Z0, TRAY_Z1)
    p = chamfer(p.edges().filter_by(Axis.Y), 1.5)
    p += box(-TRAY_X + 1.5, TRAY_X - 1.5, Y_BAT - 0.2, TRAY_RIB, TRAY_Z0, TRAY_Z0 + 1.3)
    # notch for the battery leads
    p -= box(-4, 4, Y_BAT + 2, TRAY_RIB + 1, TRAY_Z0 - 1, TRAY_Z0 + 2)
    return p


def build_back():
    p = slab(Y_SEAM, Y_BACK)
    p = chamfer(p.faces().sort_by(Axis.Y)[-1].edges(), CH_FACE)
    # corner bosses locate the lid and carry the screw heads
    g = BOSS_GAP
    for sx in (-1, 1):
        for zc, sz in ((ZI0, -1), (ZI1, 1)):
            q = [(sx * (XI - g), zc - sz * g), (sx * (XI - POST_LEG), zc - sz * g),
                 (sx * (XI - g), zc - sz * POST_LEG)]
            p += yprism(q, Y_POST + 0.1, Y_SEAM + 0.2)
    seat = Y_BACK - HEAD_H
    for x, z in SCREWS:
        p -= ycyl(M2_CLEAR, x, z, Y_POST - 1, seat - 0.2)    # 0.2 skin bridges the counterbore
        p -= ycyl(HEAD_D, x, z, seat, Y_BACK + 1)            # no edge chamfer: only 0.8 to the outer one
    # rails: the XIAO slides in from below towards the USB slot
    zr0, zr1 = 1.0, 19.5
    xs = XI_W / 2 + SLIDE                   # 9.0 slot wall
    y_top = XI_BACK - XI_T - SLIDE_T           # top of the board slot
    lip = 0.7                               # clears the header solder on the component side
    for sx in (-1, 1):
        rail = [(xs + 1.8, Y_SEAM + 0.2), (xs - XI_LEDGE, Y_SEAM + 0.2), (xs - XI_LEDGE, XI_BACK), (xs, XI_BACK),
                (xs, y_top), (xs - lip, y_top - lip), (xs - lip, y_top - lip - 0.8),
                (xs + 1.3, y_top - lip - 0.8), (xs + 1.8, y_top - lip - 0.3)]
        f = make_face(Polyline(*[(sx * a, y, zr0) for a, y in rail], close=True))
        p += extrude(f, amount=zr1 - zr0, dir=(0, 0, 1))
    # stop screw post
    # a rib along the push of the USB plug, as wide as the gap between the wires
    z1 = STOP_Z - (STOP_RIB - 4.4)
    rib = box(-2.2, 2.2, STOP_Y, Y_SEAM + 0.2, z1, STOP_Z)
    rib += ycyl(4.4, 0, STOP_Z, STOP_Y, Y_SEAM + 0.2) + ycyl(4.4, 0, z1, STOP_Y, Y_SEAM + 0.2)
    p += chamfer(rib.faces().sort_by(Axis.Y)[0].edges(), 0.4)
    p -= ycyl(TFT_PILOT, 0, STOP_Z, STOP_Y - 1, Y_BACK - 1.2)
    # pegs hold the tray down by its bottom rib, not by the cell
    for sx in (-1, 1):
        p += box(*sorted((sx * 11.6, sx * 14.4)), TRAY_RIB + 0.2, Y_SEAM + 0.2, TRAY_Z0 + 0.2, TRAY_Z0 + 2.8)
    # latch rails along X, end stops on the right; the lips take the push of the plunger
    zh = LAT / 2 + SLIDE                    # 7.6
    comp, under = LAT_Y0 + LAT_T + SLIDE_T / 2, LAT_Y0 - SLIDE_T / 2
    for sz in (-1, 1):
        prof = [(Y_SEAM + 0.2, zh + 1.6), (Y_SEAM + 0.2, zh - 0.7), (comp, zh - 0.7), (comp, zh), (under, zh),
                (under - 1.0, zh - 1.0), (under - 1.8, zh - 1.0), (under - 1.8, zh + 1.1), (under - 1.3, zh + 1.6)]
        x0, x1 = LAT_X1 - LAT + 1, LAT_X1 + 0.2
        f = make_face(Polyline(*[(x0, y, PL_Z + sz * z) for y, z in prof], close=True))
        p += extrude(f, amount=x1 - x0 + 0.1, dir=(1, 0, 0))
        p += box(x1, x1 + 1.3, under - 1.3, Y_SEAM + 0.2, *sorted((PL_Z + sz * 6.4, PL_Z + sz * (zh + 1.6))))
    p -= ycyl(PL_HOLE, PL_X, PL_Z, Y_SEAM - 0.01, Y_BACK + 1)
    p -= ycyl(PL_FL_D + 0.6, PL_X, PL_Z, Y_SEAM - 3, Y_SEAM)
    p -= ycone(PL_HOLE, PL_HOLE + 1.6, PL_X, PL_Z, Y_BACK - 0.8, Y_BACK)
    w, h, d = ANT_POCKET
    p -= box(-w / 2, w / 2, Y_SEAM, Y_SEAM + d, ANT_Z - h / 2, ANT_Z + h / 2)
    # tongue closing FRONT's USB slot
    t = box(-USB_W / 2 + 0.2, USB_W / 2 - 0.2, USB_Y + USB_T / 2, Y_SEAM + 0.2, ZI1, Z1)
    p += t - plug_recess()
    return p


def build_plunger():
    y = Y_SEAM - PL_PLAY                    # resting on the switch
    p = ycyl(PL_FL_D, PL_X, PL_Z, y - PL_FL_T, y) + ycyl(PL_D, PL_X, PL_Z, y - 0.1, Y_BACK - 0.5)
    return p + ycone(PL_D, PL_D - 1, PL_X, PL_Z, Y_BACK - 0.5, Y_BACK)


def build_knob():
    """Built bore down (Z = 0 is the wall side), then turned onto the pot's axis."""
    low = (Align.CENTER, Align.CENTER, Align.MIN)
    h = KNOB_H
    body = Cylinder(KNOB_BODY_D / 2, h, align=low)
    body = fillet(body.edges().sort_by(Axis.Z)[-1], 1.5)
    for a in (0, 45, 135, 180, 225, 315):       # flutes; the fin sits at 90 and 270
        r = KNOB_BODY_D / 2 + 0.2
        body -= Pos(r * cos(radians(a)), r * sin(radians(a)), KNOB_BASE) * Cylinder(KNOB_FLUTE_R, h, align=low)
    # fin: 1.8 wide at the tips, flared into the body as on the original
    w, t, e = 0.9, KNOB_FIN / 2, KNOB_BODY_D / 2
    pts = [(w, t), (w, e + 0.1), (2.2, e - 1.2), (2.2, -e + 1.2), (w, -e - 0.1), (w, -t),
           (-w, -t), (-w, -e - 0.1), (-2.2, -e + 1.2), (-2.2, e - 1.2), (-w, e + 0.1), (-w, t)]
    fin = extrude(make_face(Polyline(*pts, close=True)), amount=h)
    tips = [x for x in fin.edges().filter_by(Axis.X) if x.center().Z > h - 0.01 and abs(x.center().Y) > t - 0.01]
    fin = fillet(tips, 0.7)
    k = body + fin
    k = chamfer([x for x in k.edges() if abs(x.center().Z) < 1e-3 and x.bounding_box().max.Z < 1e-3], 0.4)
    bore = Cylinder(KNOB_BORE / 2, h - KNOB_ROOF, align=low)
    key = Pos(0, 0, 2.4 - KNOB_GAP) * Box(KNOB_KEY, 9, h, align=low)
    k -= bore - key
    return Pos(X + KNOB_GAP, POT_Y, POT_Z) * Rot(0, 90, 0) * Rot(0, 0, 90) * k     # key along the slot


BED = {"front": lambda p: Pos(0, 0, -Y_FACE) * Rot(90, 0, 0) * p,
       "tray": lambda p: Pos(0, 0, -Y_TRAY) * Rot(90, 0, 0) * p,
       "back": lambda p: Pos(0, 0, Y_BACK) * Rot(-90, 0, 0) * p,
       "plunger": lambda p: Pos(0, 0, -(Y_SEAM - PL_PLAY - PL_FL_T)) * Rot(90, 0, 0) * p,
       "knob": lambda p: Pos(0, 0, -X - KNOB_GAP) * Rot(0, -90, 0) * p}
# print order: plate 1 is quick and holds the parts with fits to try, before the long front
PLATES = {1: {"back": (0, 0), "plunger": (32, 12), "knob": (35, -8)}, 2: {"front": (0, 0), "tray": (44, 0)}}


def build_all():
    return {"front": build_front(), "tray": build_tray(), "back": build_back(),
            "plunger": build_plunger(), "knob": build_knob()}


def main():
    for d in ("stl", "step"):
        (HERE / d).mkdir(exist_ok=True)
    placed = {}
    for n, p in build_all().items():
        q = BED[n](p)
        bb = q.bounding_box()
        print(f"{n:7s} solids={len(q.solids())} valid={q.is_valid} vol={q.volume/1000:.2f} cm3 "
              f"size={bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} zmin={bb.min.Z:.3f}")
        export_stl(q, str(HERE / f"stl/{n}.stl"))
        export_step(q, str(HERE / f"step/{n}.step"))
        x, y = next(pl[n] for pl in PLATES.values() if n in pl)
        placed[n] = Pos(x - bb.center().X, y - bb.center().Y, 0) * q
    for i, pl in PLATES.items():
        export_stl(Compound(children=[placed[n] for n in pl]), str(HERE / f"stl/print_plate_{i}.stl"))


if __name__ == "__main__":
    main()
