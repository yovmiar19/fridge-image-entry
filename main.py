#!/usr/bin/env python3
"""The Fridge at 3 A.M. — one 1024x1024 PNG.

Story in one frame: the leftovers are holding a secret meeting around a
cake with a slice missing. The milk stands guard with a flashlight, the
eggs are half asleep, carrots party on the bottom shelf, and a crumb
trail leads to the cheese, who is pretending to sleep. A wall clock
says 3:00. Everything is drawn with PIL shapes, deterministic.
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
INK = (38, 34, 64)
random.seed(300)

img = Image.new("RGB", (W, H), (16, 20, 48))
d = ImageDraw.Draw(img, "RGBA")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size):
    return ImageFont.truetype(FB, size)


def rr(box, rad, fill, outline=INK, width=6):
    d.rounded_rectangle(box, rad, fill=fill, outline=outline, width=width)


def ellipse(box, fill, outline=INK, width=5):
    d.ellipse(box, fill=fill, outline=outline, width=width)


def eyes(cx, cy, gap=26, r=9, look=(0, 0), sleepy=False):
    for s in (-1, 1):
        x = cx + s * gap
        ellipse([x - r - 7, cy - r - 9, x + r + 7, cy + r + 9], (255, 255, 255), width=4)
        if sleepy:
            d.arc([x - r - 7, cy - r - 9, x + r + 7, cy + r + 9], 20, 160, fill=INK, width=5)
        else:
            ellipse([x + look[0] - r, cy + look[1] - r, x + look[0] + r, cy + look[1] + r],
                    INK, outline=None, width=1)
            ellipse([x + look[0] - 3, cy + look[1] - 6, x + look[0] + 3, cy + look[1]],
                    (255, 255, 255), outline=None, width=1)


def mouth(cx, cy, kind="o"):
    if kind == "o":
        ellipse([cx - 10, cy - 8, cx + 10, cy + 12], (120, 40, 50), width=4)
    elif kind == "flat":
        d.line([cx - 18, cy, cx + 18, cy], fill=INK, width=6)
    elif kind == "grin":
        d.arc([cx - 26, cy - 22, cx + 26, cy + 22], 15, 165, fill=INK, width=7)
    elif kind == "wobble":
        d.arc([cx - 20, cy - 4, cx, cy + 16], 180, 360, fill=INK, width=5)
        d.arc([cx, cy - 4, cx + 20, cy + 16], 0, 180, fill=INK, width=5)


def blush(cx, cy, gap=52):
    for s in (-1, 1):
        d.ellipse([cx + s * gap - 16, cy - 9, cx + s * gap + 16, cy + 9],
                  fill=(255, 150, 160, 140))


# ---------- dark kitchen ----------
for _ in range(90):  # stars / dust in the dark
    x, y = random.randrange(W), random.randrange(H)
    r = random.choice([2, 2, 3])
    d.ellipse([x - r, y - r, x + r, y + r], fill=(200, 210, 255, 110))
# window with moon, top-left
rr([36, 36, 216, 236], 18, (24, 34, 84), width=8)
d.line([126, 36, 126, 236], fill=INK, width=8)
d.line([36, 136, 216, 136], fill=INK, width=8)
ellipse([140, 56, 196, 112], (250, 240, 190), width=4)
ellipse([128, 48, 176, 104], (24, 34, 84), outline=None, width=1)
# wall clock showing 3:00, top-right
ellipse([48, 262, 204, 418], (245, 245, 250), width=10)
for i in range(12):
    import math
    a = i * math.pi / 6
    x1, y1 = 126 + 56 * math.sin(a), 340 - 56 * math.cos(a)
    x2, y2 = 126 + 68 * math.sin(a), 340 - 68 * math.cos(a)
    d.line([x1, y1, x2, y2], fill=INK, width=6)
d.line([126, 340, 126, 292], fill=INK, width=9)          # minute -> 12
d.line([126, 340, 168, 340], fill=(220, 60, 70), width=11)  # hour -> 3
ellipse([115, 329, 137, 351], INK, outline=None, width=1)
# floor
d.rectangle([0, 946, W, H], fill=(24, 26, 60))
d.line([0, 946, W, 946], fill=(60, 66, 120), width=4)

# light spilling from the fridge onto the floor
d.polygon([(300, 940), (724, 940), (880, 1024), (144, 1024)], fill=(255, 240, 180, 70))

# ---------- fridge body ----------
rr([232, 84, 792, 952], 34, (178, 196, 214), width=10)          # shell
rr([262, 116, 762, 922], 22, (255, 246, 214), width=7)           # glowing interior
# cold mist at the bottom of the interior
for i in range(7):
    x = 300 + i * 62
    d.ellipse([x, 862, x + 130, 930], fill=(210, 235, 255, 90))
# shelves
for y in (352, 612, 872):
    d.rectangle([262, y, 762, y + 16], fill=(150, 190, 220), outline=INK, width=4)
# little fridge light bulb, top centre
ellipse([486, 126, 538, 178], (255, 226, 120), width=5)
for a in range(0, 360, 45):
    import math
    x1 = 512 + 34 * math.cos(math.radians(a)); y1 = 152 + 34 * math.sin(math.radians(a))
    x2 = 512 + 46 * math.cos(math.radians(a)); y2 = 152 + 46 * math.sin(math.radians(a))
    d.line([x1, y1, x2, y2], fill=(255, 200, 80), width=5)

# open door on the right with condiments
rr([792, 110, 968, 926], 26, (198, 214, 230), width=9)
rr([816, 140, 944, 896], 18, (232, 242, 250), width=5)
for y in (330, 540, 750):
    d.rectangle([816, y, 944, y + 14], fill=(150, 190, 220), outline=INK, width=4)


def bottle(cx, base, w, h, body, cap, label):
    rr([cx - w // 2, base - h, cx + w // 2, base], 14, body, width=5)
    d.rectangle([cx - 13, base - h - 26, cx + 13, base - h], fill=cap, outline=INK, width=4)
    rr([cx - w // 2 + 8, base - h + 44, cx + w // 2 - 8, base - 26], 8, label, width=3)


bottle(858, 330, 62, 150, (220, 60, 60), (250, 220, 90), (255, 240, 220))   # ketchup
bottle(922, 330, 56, 132, (250, 200, 60), (220, 60, 60), (255, 250, 235))   # mustard
bottle(856, 540, 64, 158, (90, 170, 90), (60, 120, 70), (240, 255, 240))    # pickle jar-ish
bottle(922, 540, 56, 140, (250, 150, 60), (200, 90, 40), (255, 244, 225))   # hot sauce
bottle(858, 750, 62, 150, (120, 90, 200), (90, 60, 160), (245, 240, 255))   # jam
bottle(922, 750, 56, 134, (240, 240, 245), (90, 160, 220), (225, 240, 255)) # mayo
eyes(858, 252, gap=16, r=6, look=(-3, 2)); mouth(858, 282, "o")
eyes(922, 472, gap=15, r=6, look=(-3, 0)); mouth(922, 500, "grin")

# ---------- TOP SHELF: milk guard + sleepy eggs ----------
# milk carton, standing guard with a flashlight
mx, my = 372, 352
d.polygon([(mx - 62, my - 196), (mx, my - 248), (mx + 62, my - 196)], fill=(90, 160, 230), outline=INK)
rr([mx - 62, my - 196, mx + 62, my], 10, (250, 252, 255), width=7)
d.rectangle([mx - 62, my - 196, mx + 62, my - 150], fill=(90, 160, 230), outline=INK, width=4)
d.text((mx, my - 128), "MILK", font=font(34), fill=(60, 110, 190), anchor="mm")
# guard cap
d.arc([mx - 52, my - 252, mx + 52, my - 196], 180, 360, fill=(40, 70, 160), width=16)
d.rectangle([mx - 70, my - 210, mx + 70, my - 196], fill=(40, 70, 160), outline=INK, width=4)
eyes(mx, my - 82, gap=28, r=10, look=(6, 3))
mouth(mx, my - 40, "flat")
blush(mx, my - 52, gap=50)
# arm + flashlight + beam toward the cake
d.line([mx + 58, my - 70, mx + 118, my - 34], fill=INK, width=13)
rr([mx + 104, my - 52, mx + 146, my - 16], 8, (240, 190, 60), width=5)
d.polygon([(mx + 146, my - 50), (mx + 146, my - 18), (700, 560), (640, 640)],
          fill=(255, 214, 90, 130))
# badge
ellipse([mx - 52, my - 34, mx - 18, my], (255, 205, 70), width=4)
d.text((mx - 35, my - 17), "★", font=font(24), fill=(160, 110, 20), anchor="mm")

# egg carton with sleepy eggs
ex, ey = 620, 352
rr([ex - 118, ey - 66, ex + 118, ey], 12, (196, 158, 110), width=6)
for i, dx in enumerate((-78, -26, 26, 78)):
    ellipse([ex + dx - 30, ey - 138, ex + dx + 30, ey - 58], (255, 248, 235), width=5)
    eyes(ex + dx, ey - 104, gap=13, r=5, sleepy=(i % 2 == 0), look=(0, 2))
    mouth(ex + dx, ey - 80, "o" if i == 1 else "flat")
d.text((ex + 96, ey - 168), "z", font=font(40), fill=(120, 140, 220), anchor="mm")
d.text((ex + 122, ey - 202), "z", font=font(54), fill=(120, 140, 220), anchor="mm")

# ---------- MIDDLE SHELF: the meeting around the cake ----------
# cake on a plate, centre, one slice missing
cx, cy = 512, 612
ellipse([cx - 150, cy - 34, cx + 150, cy + 6], (210, 225, 240), width=6)   # plate
rr([cx - 124, cy - 150, cx + 56, cy - 26], 16, (255, 170, 195), width=7)  # sponge
d.rectangle([cx - 124, cy - 96, cx + 56, cy - 78], fill=(255, 240, 245), outline=INK, width=3)
# frosting drips on top
for i in range(7):
    x = cx - 116 + i * 27
    d.ellipse([x, cy - 168, x + 40, cy - 128], fill=(255, 250, 252), outline=INK, width=4)
rr([cx - 124, cy - 156, cx + 56, cy - 138], 8, (255, 250, 252), width=4)
# cherries
for dx in (-92, -48, -4, 32):
    ellipse([cx + dx - 15, cy - 186, cx + dx + 15, cy - 156], (220, 40, 70), width=4)
    d.arc([cx + dx - 4, cy - 204, cx + dx + 22, cy - 176], 200, 330, fill=(90, 140, 70), width=5)
# missing slice: wedge cut out on the right, showing layers
# cut face showing layers where the slice was taken
d.rectangle([cx + 40, cy - 146, cx + 56, cy - 30], fill=(255, 238, 210), outline=INK, width=4)
d.rectangle([cx + 40, cy - 96, cx + 56, cy - 78], fill=(255, 170, 195), outline=INK, width=3)
# the stolen slice, abandoned on the plate edge
d.polygon([(cx + 76, cy - 26), (cx + 140, cy - 26), (cx + 140, cy - 92)],
          fill=(255, 170, 195), outline=INK)
d.polygon([(cx + 76, cy - 26), (cx + 140, cy - 26), (cx + 140, cy - 52)],
          fill=(255, 238, 210), outline=INK)
ellipse([cx + 122, cy - 112, cx + 150, cy - 84], (220, 40, 70), width=4)
# cake face: guilty, looking away from the missing slice
eyes(cx - 40, cy - 116, gap=26, r=9, look=(-7, -2))
mouth(cx - 40, cy - 76, "wobble")
blush(cx - 40, cy - 88, gap=48)
# fork leaning by the plate + crumbs
d.line([cx + 128, cy - 118, cx + 168, cy - 20], fill=(150, 160, 180), width=9)
for i in range(3):
    d.line([cx + 118 + i * 11, cy - 140, cx + 128 + i * 11, cy - 112], fill=(150, 160, 180), width=6)
for i in range(9):
    x = cx + 96 + i * 26 + random.randint(-6, 6)
    y = cy - 6 + random.randint(-4, 8) + (i % 3) * 4
    ellipse([x - 7, y - 6, x + 7, y + 6], (232, 185, 130), width=3)

# leftover containers holding the meeting (left + right of cake)
def leftover(cx, base, w, h, lid, body, label, look):
    rr([cx - w // 2, base - h, cx + w // 2, base], 14, body, width=6)
    rr([cx - w // 2 - 6, base - h - 24, cx + w // 2 + 6, base - h + 8], 10, lid, width=5)
    d.text((cx, base - 18), label, font=font(19), fill=(110, 100, 90), anchor="mm")
    eyes(cx, base - h + 42, gap=24, r=8, look=look)
    mouth(cx, base - h + 72, "o")
    # little arms pointing at the cake
    s = 1 if look[0] > 0 else -1
    d.line([cx + s * w // 2, base - h + 60, cx + s * (w // 2 + 34), base - h + 30],
           fill=INK, width=11)

leftover(340, 612, 118, 108, (90, 190, 160), (240, 248, 244), "SOUP", (7, 2))
leftover(684, 612, 112, 96, (240, 150, 90), (250, 244, 236), "RICE", (-7, 2))
# speech bubble over the meeting
rr([366, 372, 658, 434], 30, (255, 255, 255), width=6)
d.polygon([(470, 430), (512, 430), (478, 468)], fill=(255, 255, 255), outline=INK)
d.line([470, 428, 512, 428], fill=(255, 255, 255), width=8)
d.text((512, 403), "WHO ATE IT?!", font=font(31), fill=(200, 50, 70), anchor="mm")

# ---------- BOTTOM SHELF: party + the cheese pretending to sleep ----------
# soda cans dancing
for i, (sx, col) in enumerate([(330, (220, 60, 80)), (408, (60, 150, 220))]):
    tilt = -10 if i == 0 else 10
    rr([sx - 36, 872 - 132, sx + 36, 872], 12, col, width=6)
    d.rectangle([sx - 36, 872 - 132, sx + 36, 872 - 108], fill=(220, 228, 238), outline=INK, width=4)
    eyes(sx, 872 - 76, gap=17, r=7, look=(0, -3))
    mouth(sx, 872 - 44, "grin")
    d.line([sx - 36, 872 - 84, sx - 68, 872 - 122], fill=INK, width=11)  # arms up
    d.line([sx + 36, 872 - 84, sx + 68, 872 - 122], fill=INK, width=11)
d.text((368, 676), "♪", font=font(52), fill=(90, 120, 220), anchor="mm")
d.text((452, 700), "♫", font=font(44), fill=(220, 90, 140), anchor="mm")

# carrots with party hats
for i, kx in enumerate((512, 576)):
    d.polygon([(kx - 30, 760), (kx + 30, 760), (kx, 872)], fill=(245, 130, 50), outline=INK)
    for dy in (796, 826):
        d.line([kx - 16, dy, kx + 10, dy - 6], fill=(200, 95, 35), width=5)
    for a in (-24, 0, 24):
        d.line([kx, 760, kx + a, 712], fill=(80, 170, 80), width=9)
    d.polygon([(kx - 24, 742), (kx + 24, 742), (kx, 684)],
              fill=(150, 90, 220) if i == 0 else (60, 190, 190), outline=INK)
    ellipse([kx - 10, 674, kx + 10, 694], (255, 220, 90), width=3)
    eyes(kx, 788, gap=14, r=6, look=(4, -2))
    mouth(kx, 812, "grin")

# cheese wedge at the end of the crumb trail, pretending to sleep, frosting on chin
chx, chy = 686, 872
d.polygon([(chx - 84, chy), (chx + 76, chy), (chx + 76, chy - 132)],
          fill=(255, 205, 80), outline=INK)
for hx, hy, hr in [(-38, -22, 13), (6, -34, 10), (44, -66, 12), (52, -20, 9)]:
    ellipse([chx + hx - hr, chy + hy - hr, chx + hx + hr, chy + hy + hr],
            (240, 175, 55), width=3)
eyes(chx + 14, chy - 66, gap=21, r=8, sleepy=True)
mouth(chx + 14, chy - 34, "flat")
# pink frosting smear on its chin — the evidence
d.ellipse([chx - 8, chy - 28, chx + 40, chy - 6], fill=(255, 170, 195, 230))
d.text((chx + 66, chy - 132), "z", font=font(38), fill=(120, 140, 220), anchor="mm")
# crumb trail continuing down to the cheese
for i in range(6):
    x = 648 + i * 8 + random.randint(-5, 5)
    y = 640 + i * 34
    ellipse([x - 6, y - 5, x + 6, y + 5], (240, 200, 150), width=3)

# fridge handle shadow edge + feet
d.rectangle([232, 84, 252, 952], fill=(140, 160, 185))
for fx in (300, 700):
    d.rectangle([fx, 952, fx + 44, 972], fill=(90, 105, 135), outline=INK, width=4)

out = "/output/entry.png"
os.makedirs(os.path.dirname(out), exist_ok=True)
img.save(out, "PNG", optimize=True)
print(out, os.path.getsize(out), "bytes")
