#!/usr/bin/env python3
"""The Fridge at 3 A.M. — one 1024x1024 PNG, pure Python stdlib.

Story in one frame: the leftovers hold a secret meeting around a cake
with a slice missing. The milk stands guard with a flashlight, the eggs
are half asleep, soda and carrots party on the bottom shelf, and a
crumb trail leads to the cheese, who is pretending to sleep with pink
frosting on its chin. A wall clock says 3:00.

No PIL, no font files: shapes are rasterised into a bytearray canvas,
text uses a hand-written 5x7 bitmap font, and the PNG is encoded by
hand (IHDR/IDAT/IEND with zlib). Deterministic.
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
INK = (38, 34, 64)
random.seed(300)

px = bytearray(W * H * 3)


def blend(x, y, col, a=255):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 255:
            px[i], px[i + 1], px[i + 2] = col
        else:
            px[i] += (col[0] - px[i]) * a // 255
            px[i + 1] += (col[1] - px[i + 1]) * a // 255
            px[i + 2] += (col[2] - px[i + 2]) * a // 255


def rect(x0, y0, x1, y1, col, a=255):
    for y in range(max(0, y0), min(H, y1 + 1)):
        for x in range(max(0, x0), min(W, x1 + 1)):
            blend(x, y, col, a)


def _rrect_inside(x, y, x0, y0, x1, y1, r):
    cx = min(max(x, x0 + r), x1 - r)
    cy = min(max(y, y0 + r), y1 - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def rrect(box, rad, fill, outline=INK, width=6, a=255):
    x0, y0, x1, y1 = [int(v) for v in box]
    for y in range(max(0, y0), min(H, y1 + 1)):
        for x in range(max(0, x0), min(W, x1 + 1)):
            if _rrect_inside(x, y, x0, y0, x1, y1, rad):
                if outline and not _rrect_inside(
                        x, y, x0 + width, y0 + width, x1 - width, y1 - width,
                        max(1, rad - width)):
                    blend(x, y, outline)
                else:
                    blend(x, y, fill, a)


def ellipse(box, fill, outline=INK, width=5, a=255):
    x0, y0, x1, y1 = [float(v) for v in box]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = max(1.0, (x1 - x0) / 2), max(1.0, (y1 - y0) / 2)
    for y in range(max(0, int(y0)), min(H, int(y1) + 1)):
        for x in range(max(0, int(x0)), min(W, int(x1) + 1)):
            v = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if v <= 1.0:
                irx, iry = max(1.0, rx - width), max(1.0, ry - width)
                iv = ((x - cx) / irx) ** 2 + ((y - cy) / iry) ** 2
                if outline and iv > 1.0:
                    blend(x, y, outline)
                else:
                    blend(x, y, fill, a)


def line(p0, p1, col, width=6, a=255):
    x0, y0 = p0
    x1, y1 = p1
    steps = max(1, int(math.hypot(x1 - x0, y1 - y0)) * 2)
    r = width / 2
    for s in range(steps + 1):
        cx = x0 + (x1 - x0) * s / steps
        cy = y0 + (y1 - y0) * s / steps
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    blend(x, y, col, a)


def polygon(points, fill, outline=INK, width=5, a=255):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]), y, fill, a)
    if outline:
        n = len(points)
        for i in range(n):
            line(points[i], points[(i + 1) % n], outline, width)


def arc(box, start, end, col, width=5):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    prev = None
    deg = start
    while deg <= end:
        t = math.radians(deg)
        p = (cx + rx * math.cos(t), cy + ry * math.sin(t))
        if prev:
            line(prev, p, col, width)
        prev = p
        deg += 4


# ---- hand-written 5x7 bitmap font (only the glyphs the scene needs) ----
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "?": ["01110", "10001", "00001", "00010", "00100", "00000", "00100"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    " ": ["00000"] * 7,
}


def text(cx, cy, s, scale, col):
    w = len(s) * 6 * scale - scale
    x = int(cx - w / 2)
    y = int(cy - 7 * scale / 2)
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(x + gx * scale, y + gy * scale,
                         x + gx * scale + scale - 1,
                         y + gy * scale + scale - 1, col)
        x += 6 * scale


def eyes(cx, cy, gap=26, r=9, look=(0, 0), sleepy=False):
    for s in (-1, 1):
        x = cx + s * gap
        ellipse([x - r - 7, cy - r - 9, x + r + 7, cy + r + 9],
                (255, 255, 255), width=4)
        if sleepy:
            arc([x - r - 7, cy - r - 9, x + r + 7, cy + r + 9],
                20, 160, INK, 5)
        else:
            ellipse([x + look[0] - r, cy + look[1] - r,
                     x + look[0] + r, cy + look[1] + r],
                    INK, outline=None, width=1)
            ellipse([x + look[0] - 3, cy + look[1] - 6,
                     x + look[0] + 3, cy + look[1]],
                    (255, 255, 255), outline=None, width=1)


def mouth(cx, cy, kind="o"):
    if kind == "o":
        ellipse([cx - 10, cy - 8, cx + 10, cy + 12], (120, 40, 50), width=4)
    elif kind == "flat":
        line((cx - 18, cy), (cx + 18, cy), INK, 6)
    elif kind == "grin":
        arc([cx - 26, cy - 22, cx + 26, cy + 22], 15, 165, INK, 7)
    elif kind == "wobble":
        arc([cx - 20, cy - 4, cx, cy + 16], 180, 360, INK, 5)
        arc([cx, cy - 4, cx + 20, cy + 16], 0, 180, INK, 5)


def blush(cx, cy, gap=52):
    for s in (-1, 1):
        ellipse([cx + s * gap - 16, cy - 9, cx + s * gap + 16, cy + 9],
                (255, 150, 160), outline=None, a=140)


# ---------- dark kitchen ----------
rect(0, 0, W - 1, H - 1, (16, 20, 48))
for _ in range(90):  # stars / dust in the dark
    x, y = random.randrange(W), random.randrange(H)
    r = random.choice([2, 2, 3])
    ellipse([x - r, y - r, x + r, y + r], (200, 210, 255),
            outline=None, a=110)
# window with moon, top-left
rrect([36, 36, 216, 236], 18, (24, 34, 84), width=8)
line((126, 36), (126, 236), INK, 8)
line((36, 136), (216, 136), INK, 8)
ellipse([140, 56, 196, 112], (250, 240, 190), width=4)
ellipse([128, 48, 176, 104], (24, 34, 84), outline=None)
# wall clock showing 3:00
ellipse([48, 262, 204, 418], (245, 245, 250), width=10)
for i in range(12):
    a = i * math.pi / 6
    line((126 + 56 * math.sin(a), 340 - 56 * math.cos(a)),
         (126 + 68 * math.sin(a), 340 - 68 * math.cos(a)), INK, 6)
line((126, 340), (126, 292), INK, 9)               # minute -> 12
line((126, 340), (168, 340), (220, 60, 70), 11)    # hour -> 3
ellipse([115, 329, 137, 351], INK, outline=None)
# floor + light spilling from the fridge
rect(0, 946, W - 1, H - 1, (24, 26, 60))
line((0, 946), (W, 946), (60, 66, 120), 4)
polygon([(300, 940), (724, 940), (880, 1024), (144, 1024)],
        (255, 240, 180), outline=None, a=70)

# ---------- fridge body ----------
rrect([232, 84, 792, 952], 34, (178, 196, 214), width=10)     # shell
rrect([262, 116, 762, 922], 22, (255, 246, 214), width=7)      # interior
for i in range(7):  # cold mist at the bottom
    x = 300 + i * 62
    ellipse([x, 862, x + 130, 930], (210, 235, 255), outline=None, a=90)
for y in (352, 612, 872):  # shelves
    rect(262, y, 762, y + 16, (150, 190, 220))
    rect(262, y, 762, y + 3, INK)
    rect(262, y + 13, 762, y + 16, INK)
# fridge light bulb, top centre
ellipse([486, 126, 538, 178], (255, 226, 120), width=5)
for a in range(0, 360, 45):
    line((512 + 34 * math.cos(math.radians(a)),
          152 + 34 * math.sin(math.radians(a))),
         (512 + 46 * math.cos(math.radians(a)),
          152 + 46 * math.sin(math.radians(a))), (255, 200, 80), 5)

# open door on the right with condiments
rrect([792, 110, 968, 926], 26, (198, 214, 230), width=9)
rrect([816, 140, 944, 896], 18, (232, 242, 250), width=5)
for y in (330, 540, 750):
    rect(816, y, 944, y + 14, (150, 190, 220))
    rect(816, y, 944, y + 3, INK)


def bottle(cx, base, w, h, body, cap, label):
    rrect([cx - w // 2, base - h, cx + w // 2, base], 14, body, width=5)
    rect(cx - 13, base - h - 26, cx + 13, base - h, cap)
    rect(cx - 13, base - h - 26, cx + 13, base - h - 22, INK)
    rrect([cx - w // 2 + 8, base - h + 44, cx + w // 2 - 8, base - 26],
          8, label, width=3)


bottle(858, 330, 62, 150, (220, 60, 60), (250, 220, 90), (255, 240, 220))
bottle(922, 330, 56, 132, (250, 200, 60), (220, 60, 60), (255, 250, 235))
bottle(856, 540, 64, 158, (90, 170, 90), (60, 120, 70), (240, 255, 240))
bottle(922, 540, 56, 140, (250, 150, 60), (200, 90, 40), (255, 244, 225))
bottle(858, 750, 62, 150, (120, 90, 200), (90, 60, 160), (245, 240, 255))
bottle(922, 750, 56, 134, (240, 240, 245), (90, 160, 220), (225, 240, 255))
eyes(858, 252, gap=16, r=6, look=(-3, 2))
mouth(858, 282, "o")
eyes(922, 472, gap=15, r=6, look=(-3, 0))
mouth(922, 500, "grin")

# ---------- TOP SHELF: milk guard + sleepy eggs ----------
mx, my = 372, 352
polygon([(mx - 62, my - 196), (mx, my - 248), (mx + 62, my - 196)],
        (90, 160, 230), width=5)
rrect([mx - 62, my - 196, mx + 62, my], 10, (250, 252, 255), width=7)
rect(mx - 62, my - 196, mx + 62, my - 150, (90, 160, 230))
rect(mx - 62, my - 154, mx + 62, my - 150, INK)
text(mx, my - 128, "MILK", 5, (60, 110, 190))
arc([mx - 52, my - 252, mx + 52, my - 196], 180, 360, (40, 70, 160), 16)
rect(mx - 70, my - 210, mx + 70, my - 196, (40, 70, 160))
eyes(mx, my - 82, gap=28, r=10, look=(6, 3))
mouth(mx, my - 40, "flat")
blush(mx, my - 52, gap=50)
line((mx + 58, my - 70), (mx + 118, my - 34), INK, 13)  # arm
polygon([(mx + 146, my - 50), (mx + 146, my - 18), (700, 560), (640, 640)],
        (255, 214, 90), outline=None, a=110)              # flashlight beam
rrect([mx + 104, my - 52, mx + 146, my - 16], 8, (240, 190, 60), width=5)
ellipse([mx - 52, my - 34, mx - 18, my], (255, 205, 70), width=4)  # badge
polygon([(mx - 35, my - 28), (mx - 30, my - 18), (mx - 20, my - 18),
         (mx - 28, my - 12), (mx - 25, my - 3), (mx - 35, my - 9),
         (mx - 45, my - 3), (mx - 42, my - 12), (mx - 50, my - 18),
         (mx - 40, my - 18)], (160, 110, 20), outline=None)

# egg carton with sleepy eggs
ex, ey = 620, 352
rrect([ex - 118, ey - 66, ex + 118, ey], 12, (196, 158, 110), width=6)
for i, dx in enumerate((-78, -26, 26, 78)):
    ellipse([ex + dx - 30, ey - 138, ex + dx + 30, ey - 58],
            (255, 248, 235), width=5)
    eyes(ex + dx, ey - 104, gap=13, r=5, sleepy=(i % 2 == 0), look=(0, 2))
    mouth(ex + dx, ey - 80, "o" if i == 1 else "flat")
text(ex + 88, ey - 164, "Z", 5, (120, 140, 220))
text(ex + 112, ey - 198, "Z", 7, (120, 140, 220))

# ---------- MIDDLE SHELF: the meeting around the cake ----------
cx, cy = 512, 612
ellipse([cx - 150, cy - 34, cx + 150, cy + 6], (210, 225, 240), width=6)
rrect([cx - 124, cy - 150, cx + 56, cy - 26], 16, (255, 170, 195), width=7)
rect(cx - 124, cy - 96, cx + 56, cy - 78, (255, 240, 245))
for i in range(7):  # frosting drips
    x = cx - 116 + i * 27
    ellipse([x, cy - 168, x + 40, cy - 128], (255, 250, 252), width=4)
rrect([cx - 124, cy - 156, cx + 56, cy - 138], 8, (255, 250, 252), width=4)
for dx in (-92, -48, -4, 32):  # cherries
    ellipse([cx + dx - 15, cy - 186, cx + dx + 15, cy - 156],
            (220, 40, 70), width=4)
    arc([cx + dx - 4, cy - 204, cx + dx + 22, cy - 176],
        200, 330, (90, 140, 70), 5)
rect(cx + 40, cy - 146, cx + 56, cy - 30, (255, 238, 210))  # cut face
rect(cx + 40, cy - 96, cx + 56, cy - 78, (255, 170, 195))
polygon([(cx + 76, cy - 26), (cx + 140, cy - 26), (cx + 140, cy - 92)],
        (255, 170, 195), width=5)                            # stolen slice
polygon([(cx + 76, cy - 26), (cx + 140, cy - 26), (cx + 140, cy - 52)],
        (255, 238, 210), width=4)
ellipse([cx + 122, cy - 112, cx + 150, cy - 84], (220, 40, 70), width=4)
eyes(cx - 40, cy - 116, gap=26, r=9, look=(-7, -2))
mouth(cx - 40, cy - 76, "wobble")
blush(cx - 40, cy - 88, gap=48)
line((cx + 128, cy - 118), (cx + 168, cy - 20), (150, 160, 180), 9)  # fork
for i in range(3):
    line((cx + 118 + i * 11, cy - 140), (cx + 128 + i * 11, cy - 112),
         (150, 160, 180), 6)
for i in range(9):  # crumbs on the shelf
    x = cx + 96 + i * 26 + random.randint(-6, 6)
    y = cy - 6 + random.randint(-4, 8) + (i % 3) * 4
    ellipse([x - 7, y - 6, x + 7, y + 6], (232, 185, 130), width=3)


def leftover(lx, base, w, h, lid, body, label, look):
    rrect([lx - w // 2, base - h, lx + w // 2, base], 14, body, width=6)
    rrect([lx - w // 2 - 6, base - h - 24, lx + w // 2 + 6, base - h + 8],
          10, lid, width=5)
    text(lx, base - 18, label, 3, (110, 100, 90))
    eyes(lx, base - h + 42, gap=24, r=8, look=look)
    mouth(lx, base - h + 72, "o")
    s = 1 if look[0] > 0 else -1
    line((lx + s * w // 2, base - h + 60),
         (lx + s * (w // 2 + 34), base - h + 30), INK, 11)


leftover(340, 612, 118, 108, (90, 190, 160), (240, 248, 244),
         "SOUP", (7, 2))
leftover(684, 612, 112, 96, (240, 150, 90), (250, 244, 236),
         "RICE", (-7, 2))
# speech bubble over the meeting
rrect([366, 372, 658, 434], 30, (255, 255, 255), width=6)
polygon([(470, 430), (512, 430), (478, 468)], (255, 255, 255), width=5)
line((472, 428), (510, 428), (255, 255, 255), 8)
text(512, 403, "WHO ATE IT?!", 4, (200, 50, 70))

# ---------- BOTTOM SHELF: party + cheese pretending to sleep ----------
for sx, col in [(330, (220, 60, 80)), (408, (60, 150, 220))]:  # soda cans
    rrect([sx - 36, 740, sx + 36, 872], 12, col, width=6)
    rect(sx - 36, 740, sx + 36, 764, (220, 228, 238))
    rect(sx - 36, 760, sx + 36, 764, INK)
    eyes(sx, 796, gap=17, r=7, look=(0, -3))
    mouth(sx, 828, "grin")
    line((sx - 36, 788), (sx - 68, 750), INK, 11)
    line((sx + 36, 788), (sx + 68, 750), INK, 11)


def note(nx, ny, col):
    ellipse([nx - 12, ny + 18, nx + 8, ny + 34], col, outline=None)
    rect(nx + 4, ny - 26, nx + 9, ny + 26, col)
    polygon([(nx + 4, ny - 26), (nx + 26, ny - 16), (nx + 26, ny - 2),
             (nx + 9, ny - 10)], col, outline=None)


note(368, 676, (90, 120, 220))
note(452, 700, (220, 90, 140))

for i, kx in enumerate((512, 576)):  # carrots with party hats
    polygon([(kx - 30, 760), (kx + 30, 760), (kx, 872)],
            (245, 130, 50), width=5)
    for dy in (796, 826):
        line((kx - 16, dy), (kx + 10, dy - 6), (200, 95, 35), 5)
    for a in (-24, 0, 24):
        line((kx, 760), (kx + a, 712), (80, 170, 80), 9)
    polygon([(kx - 24, 742), (kx + 24, 742), (kx, 684)],
            (150, 90, 220) if i == 0 else (60, 190, 190), width=5)
    ellipse([kx - 10, 674, kx + 10, 694], (255, 220, 90), width=3)
    eyes(kx, 788, gap=14, r=6, look=(4, -2))
    mouth(kx, 812, "grin")

# cheese wedge, pretending to sleep, frosting on its chin
chx, chy = 686, 872
polygon([(chx - 84, chy), (chx + 76, chy), (chx + 76, chy - 132)],
        (255, 205, 80), width=5)
for hx, hy, hr in [(-38, -22, 13), (6, -34, 10), (44, -66, 12),
                   (52, -20, 9)]:
    ellipse([chx + hx - hr, chy + hy - hr, chx + hx + hr, chy + hy + hr],
            (240, 175, 55), width=3)
eyes(chx + 14, chy - 66, gap=21, r=8, sleepy=True)
mouth(chx + 14, chy - 34, "flat")
ellipse([chx - 8, chy - 28, chx + 40, chy - 6], (255, 170, 195),
         outline=None, a=230)  # the evidence
text(chx + 52, chy - 136, "Z", 5, (120, 140, 220))
for i in range(6):  # crumb trail down to the cheese
    x = 648 + i * 8 + random.randint(-5, 5)
    y = 640 + i * 34
    ellipse([x - 6, y - 5, x + 6, y + 5], (240, 200, 150), width=3)

rect(232, 84, 252, 952, (140, 160, 185))  # handle shadow edge
for fx in (300, 700):  # feet
    rect(fx, 952, fx + 44, 972, (90, 105, 135))
    rect(fx, 952, fx + 44, 956, INK)


# ---------- hand-rolled PNG encoder ----------
def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += px[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
out = os.path.join(out_dir, "entry.png")
print(out, write_png(out), "bytes")
