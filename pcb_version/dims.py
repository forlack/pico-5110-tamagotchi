"""Shared numbers for the carrier-board version: board.py (KiCad) and case.py (build123d) both read these.
Axes as in ../cad: X width, Y depth (front face -3, back +), Z height (0 = window centre), seen from the front.
"""
# --- depth stack ---
Y_TFT = 2.78                       # back of the screen's own board
SCREEN_PIN = 2.5                   # the screen's pins, trimmed: gap + board must stay under this
NUT = 1.4                          # gap behind the screen; foam tape fills it behind the latch
P0 = Y_TFT + NUT                   # 4.18 front of our board (F.Cu, screen side)
PCB_T = 0.8                        # OSH Park's "2oz 0.8mm" service, same price: the pins come through by 0.3
P1 = P0 + PCB_T                    # 4.98 back of our board (B.Cu, ESP side)
ESP_GAP = 0.5                      # 0.5 mm tape under the ESP; its pins are trimmed to 2.5: cut them to 1 mm on the screen side after soldering
ESP_Y = P1 + ESP_GAP               # 5.48 underside of the ESP
USB_Y = ESP_Y + 2.8                # 8.28
Y_TRAY, TRAY_T = 11.6, 1.0         # plate between the ESP and the cell; clear of a USB plug's moulding
Y_BAT = Y_TRAY + TRAY_T            # 12.6, cell to 18.6, 2.1 spare: a foam pad and swelling
POT_Y = 11.5                       # 17.1 across: 2.95 .. 20.05, sets the case thickness
Y_SEAM = 20.45

assert NUT + PCB_T + 0.2 <= SCREEN_PIN, "the screen's pins do not reach through the board"

# --- heights ---
ESP_TOP = 18.3                     # USB end of the ESP's board: below the screen's solder joints
ESP_BOT = ESP_TOP - 21.07          # -2.77
BAT_Z0, BAT_Z1 = -4.3, 20.7
LATCH_X, LATCH_Z = -2.45, -14.3     # centre of the 15 x 15 module, button edge up
BTN_PWR = (LATCH_X, LATCH_Z + 4.5) # its button: 3 from the edge (measured on the real one)
BTN_IN = 1.9                       # the buttons sit this much deeper than the original: nuts flush in the face
LATCH_HOLE = 6.1                   # corner holes +-6.1 (12.2 apart: from the seller's photo, then checked on the real one)
POT_Z = -17.5
BTN_Z = -31.4                      # START / SELECT: 4 mm higher than the first layout, clear of the pot and the screw heads
BUZ_Y, BUZ_Z = POT_Y, POT_Z        # speaker grille and knob on one axis

# --- board outline ---
# OSH Park charges by area ($5 per square inch for three), so the board stops at its outermost pads
BX = 9.95
BZ0, BZ1 = -21.9, 20.8
NOTCH_X, NOTCH_Z = 5.05, -7.0      # below and right of this is the pot
LUG_TRIM = 3.2                     # cut this much off the pot's three legs: 1.3 stays above the strip they sit in
TONGUE = (3.6, -26.4)              # half width and bottom of the tab that is screwed to the case, just below the screen
SCREW = (0.0, -24.8)               # M2 x 5 into a post on the front

# --- holes: (x, z) ---
SCREEN_PINS = ["GND", "VCC", "SCL", "SDA", "RES", "DC", "CS", "BLK"]
SCREEN_HOLES = {n: (round(-8.89 + 2.54 * k, 2), 19.16) for k, n in enumerate(SCREEN_PINS)}
SCREEN_PAD = (18.36, 20.4)         # pads run to the top edge: the ESP's USB socket hangs over the middle four
ROW = [round(ESP_TOP - 10.53 + 2.54 * k, 2) for k in range(3, -4, -1)]      # top row first
# component side faces the back: from the front the 5V row is on the left, the D0 row on the right
ESP_HOLES = {**{n: (-7.62, z) for n, z in zip(("5V", "GND", "3V3", "D10", "D9", "D8", "D7"), ROW)},
             **{n: (7.62, z) for n, z in zip(("D0", "D1", "D2", "D3", "D4", "D5", "D6"), ROW)}}
BAT_HOLES = {"BAT-": (-1.0, ESP_TOP - 16.0), "BAT+": (1.0, ESP_TOP - 16.0)}  # under the ESP's own BAT pads
SLOT, SLOT_PAD = (1.0, 2.4), (1.45, 2.85)       # plated slot under each ESP battery pad (those are 2.5 x 1.1, 0.9 apart)
ESP_PAD_X = (6.82, 9.55)           # the ESP's pads run 0.65 past its edge, to solder it from outside with its pins removed
h = LATCH_HOLE
LATCH_HOLES = {"IN+": (LATCH_X - h, LATCH_Z + h), "IN-": (LATCH_X + h, LATCH_Z + h),
               "OUT+": (LATCH_X - h, LATCH_Z - h), "OUT-": (LATCH_X + h, LATCH_Z - h)}
# one gap in the row lets the battery trace through
_w = ["BUZ+", "BUZ-", "SEL", "SEL GND", "CELL+", "CELL-", "START", "START GND", "POT 3V3", "POT D1", "POT GND"]
WIRE_HOLES = {n: (round(-8.9 + 1.67 * k + (1.1 if k > 3 else 0), 2), -3.9) for k, n in enumerate(_w)}
BOLTS = [(-13.5, 17.99), (13.5, 17.99), (-13.5, -20.54)]    # the screen's own screws and nuts, clear of our board; the fourth is under the pot
PILOT = (13.5, -20.54)

# --- nets: the pin list the firmware uses ---
NETS = {
    "GND": ["scr GND", "esp GND", "esp BAT-", "lat OUT-", "w POT GND", "w SEL GND", "w START GND", "w BUZ-"],
    "3V3": ["scr VCC", "scr BLK", "esp 3V3", "w POT 3V3"],
    "SCL": ["scr SCL", "esp D8"], "SDA": ["scr SDA", "esp D10"], "RES": ["scr RES", "esp D6"],
    "DC": ["scr DC", "esp D4"], "CS": ["scr CS", "esp D5"], "START": ["w START", "esp D0"], "SELECT": ["w SEL", "esp D3"],
    "WIPER": ["w POT D1", "esp D1"], "BUZZER": ["w BUZ+", "esp D7"],
    "CELLN": ["w CELL-", "lat IN-"],            # not tied to GND here: the latch joins them, whichever side it switches
    "CELL": ["w CELL+", "lat IN+"], "VSW": ["lat OUT+", "esp BAT+"]}
