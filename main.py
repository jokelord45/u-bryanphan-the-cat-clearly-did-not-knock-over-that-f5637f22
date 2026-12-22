#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

One square picture, drawn procedurally with PIL at 3x and downscaled:
a prim orange tabby sitting bolt upright beside a freshly toppled mug,
wearing its most convincing innocent face while coffee, splash droplets
and a trail of coffee paw prints tell the real story.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

S = 3                      # supersample factor
W = H = 1024
img = Image.new("RGB", (W * S, H * S), (247, 232, 205))
d = ImageDraw.Draw(img, "RGBA")


def X(v):
    return v * S


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


def ellipse(cx, cy, rx, ry, fill, outline=None, width=1):
    d.ellipse([X(cx - rx), X(cy - ry), X(cx + rx), X(cy + ry)],
              fill=fill, outline=outline, width=int(width * S))


def smooth(seq, closed=True, steps=14):
    """Catmull-Rom spline through seq -> dense point list."""
    p = list(seq)
    if closed:
        p = [p[-1]] + p + [p[0], p[1]]
    else:
        p = [p[0]] + p + [p[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for j in range(steps):
            t = j / steps
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t +
                       (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 +
                       (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    out.append(p[-2])
    return out


def blob(seq, fill, outline=None, width=1):
    sp = smooth(seq)
    d.polygon(pts(sp), fill=fill)
    if outline:
        d.line(pts(sp + [sp[0]]), fill=outline, width=int(width * S),
               joint="curve")


def line(seq, fill, width=3, closed=False):
    sp = smooth(seq, closed=closed)
    if closed:
        sp = sp + [sp[0]]
    d.line(pts(sp), fill=fill, width=int(width * S), joint="curve")
    for (x, y) in (sp[0], sp[-1]):
        ellipse(x, y, width / 2, width / 2, fill)


def bez(p0, p1, p2, p3, fill, width=3):
    seq = []
    for i in range(41):
        t = i / 40
        mt = 1 - t
        seq.append(tuple(
            mt**3 * p0[k] + 3 * mt * mt * t * p1[k] +
            3 * mt * t * t * p2[k] + t**3 * p3[k] for k in (0, 1)))
    d.line(pts(seq), fill=fill, width=int(width * S), joint="curve")
    for (x, y) in (seq[0], seq[-1]):
        ellipse(x, y, width / 2, width / 2, fill)


def rot(seq, cx, cy, deg):
    a = math.radians(deg)
    return [(cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a),
             cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a))
            for x, y in seq]


# ---------------------------------------------------------------- palette
WALL = (250, 233, 200)
WALL_D = (243, 218, 178)
TABLE = (176, 118, 72)
TABLE_D = (150, 96, 56)
TABLE_L = (198, 140, 92)
INK = (74, 44, 30)
FUR = (240, 150, 62)
FUR_D = (205, 108, 38)
FUR_L = (252, 196, 120)
CREAM = (255, 240, 214)
PINK = (244, 141, 141)
COFFEE = (92, 52, 28)
COFFEE_D = (66, 36, 18)
COFFEE_L = (140, 90, 52)
TEAL = (38, 132, 140)
TEAL_D = (24, 98, 108)
TEAL_L = (92, 178, 182)

# ---------------------------------------------------------------- room
# wall with a soft vertical gradient
for i in range(640):
    t = i / 640
    c = tuple(int(WALL[k] + (WALL_D[k] - WALL[k]) * t) for k in range(3))
    d.rectangle([0, X(i), X(W), X(i + 1)], fill=c)
# window light, upper left
blob([(70, 60), (330, 60), (330, 380), (70, 380)], (255, 246, 214))
for (x0, y0, x1, y1) in [(70, 60, 330, 380)]:
    d.rectangle([X(x0), X(y0), X(x1), X(y1)], outline=(196, 152, 96),
                width=int(10 * S))
d.line(pts([(200, 60), (200, 380)]), fill=(196, 152, 96), width=int(8 * S))
d.line(pts([(70, 220), (330, 220)]), fill=(196, 152, 96), width=int(8 * S))
ellipse(140, 130, 34, 34, (255, 214, 110))          # sun
ellipse(258, 318, 46, 20, (255, 255, 248))          # cloud
ellipse(232, 306, 30, 18, (255, 255, 248))
# little framed fish picture, upper right (the cat's alibi decor)
d.rectangle([X(742), X(78), X(948), X(262)], fill=(255, 250, 236),
            outline=(150, 100, 58), width=int(12 * S))
blob([(790, 170), (850, 132), (905, 150), (880, 170), (905, 192),
      (848, 208), (790, 170)], (120, 178, 200))
ellipse(822, 162, 7, 7, INK)
line([(855, 140), (862, 170), (855, 200)], (84, 140, 168), 5)
# shelf with a plant, right
d.rectangle([X(690), X(392), X(990), X(412)], fill=(150, 100, 58))
blob([(880, 392), (892, 338), (946, 338), (958, 392)], (196, 96, 66))
for a in (-50, -25, 0, 25, 50):
    bez((919, 342), (919 + a * 0.7, 300), (919 + a * 1.2, 272),
        (919 + a * 1.45, 238 + abs(a) * 0.5), (86, 150, 84), 9)
blob([(712, 392), (718, 344), (756, 344), (762, 392)], TEAL)   # spare mug
bez((762, 356), (792, 358), (792, 382), (760, 384), TEAL_D, 8)

# table top + front edge
d.rectangle([0, X(640), X(W), X(H)], fill=TABLE)
d.polygon(pts([(0, 640), (W, 640), (W, 700), (0, 760)]), fill=TABLE_L)
for y, wdt in [(712, 5), (792, 6), (884, 7), (972, 8)]:
    line([(-10, y + 26), (340, y + 6), (700, y - 8), (1034, y - 20)],
         TABLE_D, wdt)
for x in (150, 430, 720):
    line([(x, 660), (x - 60, 1024)], (160, 104, 62), 4)
# checked cloth under the scene
cloth = [(120, 700), (920, 660), (990, 940), (60, 985)]
d.polygon(pts(cloth), fill=(252, 244, 226))
d.line(pts(cloth + [cloth[0]]), fill=(224, 196, 160), width=int(4 * S))
for i in range(1, 6):
    t = i / 6
    line([(120 + (920 - 120) * t, 700 - 40 * t),
          (60 + (990 - 60) * t, 985 - 45 * t)], (232, 150, 130, 120), 10)
for i in range(1, 4):
    t = i / 4
    line([(120 - 60 * t, 700 + 285 * t), (920 + 70 * t, 660 + 280 * t)],
         (232, 150, 130, 120), 10)

# soft shadows
shadow = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
sd = ImageDraw.Draw(shadow)
sd.ellipse([X(150), X(838), X(640), X(940)], fill=(90, 50, 25, 90))
sd.ellipse([X(590), X(820), X(990), X(930)], fill=(90, 50, 25, 80))
img.paste(Image.alpha_composite(img.convert("RGBA"),
                                shadow.filter(ImageFilter.GaussianBlur(18 * S))
                                ).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# ---------------------------------------------------------------- coffee
# the puddle: one big irregular spill reaching toward the viewer
blob([(640, 800), (760, 762), (900, 778), (968, 838), (940, 912),
      (810, 952), (672, 934), (596, 876), (612, 824)], COFFEE)
blob([(680, 822), (790, 796), (892, 812), (918, 862), (852, 912),
      (720, 906), (656, 866)], (112, 66, 36))
blob([(716, 838), (806, 822), (862, 842), (820, 874), (736, 872)],
     COFFEE_L)
# drip fingers + droplets
for seq in [[(640, 880), (560, 902), (512, 918)],
            [(760, 940), (730, 982), (706, 1006)],
            [(930, 900), (976, 928), (1002, 952)]]:
    line(seq, COFFEE, 17)
    ellipse(seq[-1][0], seq[-1][1], 13, 10, COFFEE)
for (x, y, r) in [(556, 842, 10), (600, 772, 8), (972, 786, 9),
                  (1000, 852, 7), (520, 950, 8), (876, 968, 9),
                  (660, 978, 7), (968, 962, 6)]:
    ellipse(x, y, r, r * 0.72, COFFEE)
# splash crowns where it landed
for (cx, cy) in [(700, 788), (896, 800)]:
    for a in (-60, -30, 0, 30, 60):
        ex = cx + math.sin(math.radians(a)) * 44
        ey = cy - math.cos(math.radians(a)) * 40
        line([(cx, cy), ((cx + ex) / 2, (cy + ey) / 2 - 8), (ex, ey)],
             COFFEE, 7)
        ellipse(ex, ey, 7, 9, COFFEE)
# coffee paw prints: a dotted trail from the puddle straight to the cat
def paw(cx, cy, scale, ang, fill):
    parts = [(0, 8, 16, 13), (-21, -6, 8, 11), (-8, -17, 8, 11),
             (8, -17, 8, 11), (21, -6, 8, 11)]
    for (ox, oy, rx, ry) in parts:
        px, py = rot([(cx + ox * scale, cy + oy * scale)], cx, cy, ang)[0]
        ellipse(px, py, rx * scale, ry * scale, fill)

# (prints are stamped in the foreground, after the cat)

# ---------------------------------------------------------------- the mug
# tipped on its side: a horizontal cylinder, open mouth toward the viewer
# at lower-right, handle flopped flat against the table on the far side
# (a C-loop peeking over the top edge, not an arch -- no teapot reads).
mug_c = (806, 742)
body = [(706, 668), (836, 646), (906, 692), (902, 800), (806, 838),
        (718, 810), (696, 730)]
blob(rot(body, *mug_c, 6), TEAL, outline=TEAL_D, width=5)
# base ring on the left end (the mug's bottom, now facing the cat)
ellipse(712, 740, 17, 68, TEAL_D)
ellipse(713, 740, 10, 54, TEAL_L)
# handle flopped flat toward the viewer, loop resting in the coffee
bez((762, 818), (764, 892), (848, 900), (862, 824), TEAL_D, 24)
bez((762, 818), (764, 892), (848, 900), (862, 824), TEAL, 14)
# open mouth of the mug (dark coffee inside, mostly escaped)
ellipse(900, 746, 48, 80, TEAL_L, outline=TEAL_D, width=5)
ellipse(900, 746, 36, 66, COFFEE_D)
ellipse(892, 718, 13, 27, COFFEE_L)
# a last dribble escaping the lip
line([(918, 804), (936, 838), (942, 866)], COFFEE, 13)
ellipse(943, 876, 11, 9, COFFEE)
# cheerful stripes running around the body + a fish emblem, upside down
blob([(752, 752), (806, 722), (852, 740), (830, 754), (852, 770),
      (802, 782), (752, 752)], (255, 240, 214))
ellipse(778, 750, 6, 6, TEAL_D)
line([(812, 734), (818, 754), (812, 774)], TEAL, 5)

# ---------------------------------------------------------------- the cat
# tail first: wrapped primly around the front, tip giving one nervous flick
line([(560, 852), (640, 884), (612, 928), (500, 946), (392, 940),
      (318, 912)], FUR_D, 62)
line([(560, 852), (640, 884), (612, 928), (500, 946), (392, 940),
      (318, 912)], FUR, 46)
for (x, y) in [(618, 902), (548, 932), (462, 940)]:
    line([(x - 6, y - 24), (x + 4, y), (x - 6, y + 24)], FUR_D, 13)
ellipse(318, 912, 30, 26, CREAM)                    # tail tip

# haunches + sitting body (a tidy pear, sitting *very* still)
blob([(262, 900), (238, 760), (300, 624), (392, 556), (500, 556),
      (584, 640), (612, 780), (588, 900), (470, 936), (340, 930)],
     FUR, outline=FUR_D, width=5)
blob([(330, 902), (322, 748), (378, 640), (448, 612), (516, 652),
      (544, 770), (528, 902), (440, 928)], CREAM)   # chest/belly
# side stripes
for (x, y, a) in [(282, 700, -18), (276, 762, -8), (590, 712, 16),
                  (596, 776, 8)]:
    ex, ey = rot([(x + 52, y)], x, y, a)[0]
    line([(x, y), ((x + ex) / 2, (y + ey) / 2 + 8), (ex, ey)], FUR_D, 15)
# haunch paws peeking out
for cx in (300, 566):
    ellipse(cx, 918, 58, 30, FUR, outline=FUR_D, width=4)
    for dx in (-24, 0, 24):
        line([(cx + dx, 900), (cx + dx, 922)], FUR_D, 5)

# front legs: dead straight, paws pressed neatly together (suspiciously neat)
for cx in (398, 478):
    blob([(cx - 34, 700), (cx + 34, 700), (cx + 30, 896), (cx - 30, 896)],
         FUR, outline=FUR_D, width=4)
    ellipse(cx, 902, 40, 26, CREAM, outline=FUR_D, width=4)
    for dx in (-16, 16):
        line([(cx + dx, 888), (cx + dx, 910)], FUR_D, 5)
# ...except the right paw is faintly coffee-stained. Pure coincidence.
ellipse(478, 908, 30, 17, (150, 96, 54, 120))

# collar + bell
bez((352, 596), (420, 646), (496, 646), (548, 590), (198, 64, 64), 26)
ellipse(450, 642, 24, 24, (250, 196, 64), outline=(196, 140, 32), width=4)
line([(434, 652), (466, 652)], (196, 140, 32), 5)
ellipse(450, 662, 5, 5, (150, 100, 24))

# ears (one up, one doing a small guilty swivel)
blob([(300, 352), (282, 196), (306, 168), (398, 250), (404, 340)],
     FUR, outline=FUR_D, width=5)
blob([(318, 322), (308, 216), (368, 268), (376, 326)], PINK)
blob([(516, 262), (612, 178), (634, 202), (612, 356), (528, 348)],
     FUR, outline=FUR_D, width=5)
blob([(540, 292), (602, 216), (596, 322), (548, 330)], PINK)

# head: big, round, tilted a fraction — the innocent tilt
head = [(272, 430), (282, 322), (362, 252), (470, 240), (566, 292),
        (612, 392), (592, 500), (506, 572), (396, 576), (306, 522)]
blob(rot(head, 442, 410, -4), FUR, outline=FUR_D, width=5)
# forehead tabby marks
for (x, y) in [(396, 282), (444, 272), (492, 284)]:
    line([(x, y), (x - 4, y + 34), (x, y + 62)], FUR_D, 13)
for (x, y, a) in [(300, 452, 24), (586, 448, -24)]:
    ex, ey = rot([(x + (44 if x < 442 else -44), y)], x, y, a)[0]
    line([(x, y), (ex, ey)], FUR_D, 13)
# muzzle
ellipse(442, 508, 104, 62, CREAM)
ellipse(398, 496, 52, 42, CREAM)
ellipse(488, 496, 52, 42, CREAM)

# THE FACE: enormous pleading eyes, pupils slid away from the mug,
# brows raised in the middle, tiny 'o' mouth. Never met that mug.
for cx in (372, 512):
    ellipse(cx, 414, 56, 68, (255, 255, 255), outline=INK, width=5)
    ellipse(cx - 20, 396, 30, 42, (52, 110, 72))          # iris, glancing left
    ellipse(cx - 22, 396, 17, 30, (24, 26, 24))           # pupil
    ellipse(cx - 34, 372, 11, 14, (255, 255, 255))        # catchlight
    ellipse(cx - 8, 424, 6, 8, (255, 255, 255, 200))
# raised, worried-innocent brows (inner ends up)
bez((318, 348), (362, 318), (404, 310), (430, 316), INK, 9)
bez((460, 316), (490, 308), (532, 318), (568, 346), INK, 9)
# nose + tiny round mouth, slightly open in shock at the very suggestion
blob([(424, 478), (462, 478), (443, 500)], PINK, outline=(198, 96, 96),
     width=3)
ellipse(443, 530, 17, 21, (122, 52, 48), outline=INK, width=4)
ellipse(443, 540, 10, 9, PINK)
# one coffee droplet on the chin. Evidence. Denied.
ellipse(486, 548, 8, 12, COFFEE)
line([(486, 532), (486, 542)], COFFEE, 5)
# blush of pure innocence
ellipse(322, 492, 34, 18, (248, 160, 140, 130))
ellipse(562, 488, 34, 18, (248, 160, 140, 130))
# whiskers, fanned wide and trembling only slightly
for (y0, y1) in [(486, 462), (502, 500), (518, 538)]:
    bez((368, y0), (300, y0 - 6), (238, y1 - 8), (186, y1),
        (255, 255, 255, 220), 5)
    bez((518, y0), (586, y0 - 6), (648, y1 - 8), (700, y1),
        (255, 255, 255, 220), 5)

# coffee paw prints in the foreground: puddle -> viewer -> the cat's paw.
# The cat has clearly never been anywhere near them.
paw(660, 946, 1.35, -32, (96, 56, 30))
paw(566, 984, 1.3, 10, (96, 56, 30))
paw(478, 962, 1.2, -16, (96, 56, 30))
# one nervous sweat drop by the ear, for no reason at all
blob([(648, 330), (668, 368), (660, 396), (636, 396), (628, 368)],
     (140, 205, 235))
ellipse(644, 372, 6, 12, (220, 245, 255))

# motion lines: the mug is *still* rocking, the cat is *still* not reacting
for (x0, y0, x1, y1) in [(668, 620, 636, 584), (706, 596, 690, 552),
                          (936, 640, 972, 606)]:
    line([(x0, y0), (x1, y1)], (150, 104, 62), 8)

# vignette
vig = Image.new("L", (W * S, H * S), 0)
vd = ImageDraw.Draw(vig)
vd.ellipse([-X(180), -X(180), X(W + 180), X(H + 180)], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(120 * S))
dark = Image.new("RGB", (W * S, H * S), (96, 58, 34))
img = Image.composite(img, dark, vig.point(lambda v: int(90 + v * 165 / 255)))

out = img.resize((W, H), Image.LANCZOS)
os.makedirs("/output", exist_ok=True)
path = "/output/entry.png"
out.save(path, optimize=True)
os.chmod(path, 0o644)
print(path, out.size, os.path.getsize(path))
