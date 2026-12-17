#!/usr/bin/env python3
"""Deny Everything: a golden retriever swears it saw nothing.

Draws one 1024x1024 editorial cartoon with PIL: a golden retriever sitting
bolt upright and proud in the crater of an exploded teal sofa cushion,
white fluff everywhere including a wig of it on his head, one front paw
raised in an oath, side-eyeing the viewer while his speech bubble blames
the cushion. Deterministic; standard library plus PIL only.
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample, downscaled at the end for smooth edges
W = H = 1024

INK = (74, 44, 24)
WALL_TOP = (250, 238, 214)
WALL_BOT = (243, 219, 178)
FLOOR = (196, 138, 92)
FLOOR_LINE = (168, 112, 70)
RUG = (224, 122, 95)
RUG_RING = (240, 166, 120)
TEAL_DARK = (23, 84, 84)
TEAL = (31, 122, 120)
TEAL_LIGHT = (52, 152, 148)
TEAL_PALE = (96, 184, 176)
CORAL = (228, 87, 46)
GOLD = (232, 163, 61)
GOLD_LIGHT = (246, 198, 103)
GOLD_DARK = (201, 123, 45)
CREAM = (255, 241, 214)
FLUFF = (255, 255, 255)
FLUFF_SHADE = (214, 229, 240)
FLUFF_LINE = (170, 196, 214)
PINK = (232, 150, 140)


def sc(v):
    return v * S


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def smooth_closed(points, steps=16):
    """Catmull-Rom spline through points, closed loop."""
    out = []
    n = len(points)
    for i in range(n):
        p0, p1, p2, p3 = (points[(i - 1) % n], points[i],
                          points[(i + 1) % n], points[(i + 2) % n])
        for j in range(steps):
            t = j / steps
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    return out


def smooth_open(points, steps=16):
    return smooth_closed(points + points[::-1], steps)[:len(points) * steps]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), WALL_TOP)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def poly(self, points, fill, outline=None, width=5, smooth=True):
        p = smooth_closed(points) if smooth else points
        self.d.polygon(pts(p), fill=fill)
        if outline:
            self.d.line(pts(p + [p[0]]), fill=outline, width=sc(width),
                        joint="curve")

    def ellipse(self, box, fill, outline=None, width=5):
        b = [sc(v) for v in box]
        self.d.ellipse(b, fill=fill)
        if outline:
            self.d.ellipse(b, outline=outline, width=sc(width))

    def rrect(self, box, radius, fill, outline=None, width=5):
        b = [sc(v) for v in box]
        self.d.rounded_rectangle(b, radius=sc(radius), fill=fill)
        if outline:
            self.d.rounded_rectangle(b, radius=sc(radius), outline=outline,
                                     width=sc(width))

    def line(self, points, fill, width=5, smooth=True):
        p = smooth_open(points) if smooth and len(points) > 2 else points
        self.d.line(pts(p), fill=fill, width=sc(width), joint="curve")

    def arc(self, box, start, end, fill, width=6):
        self.d.arc([sc(v) for v in box], start, end, fill=fill,
                   width=sc(width))

    def puff(self, cx, cy, r, rng, shade=True):
        """One ball of cushion fluff: clustered circles, soft shade below."""
        blobs = []
        for _ in range(7):
            a = rng.uniform(0, 2 * math.pi)
            dist = rng.uniform(0, r * 0.55)
            blobs.append((cx + math.cos(a) * dist,
                          cy + math.sin(a) * dist * 0.8,
                          r * rng.uniform(0.42, 0.68)))
        if shade:
            for x, y, br in blobs:
                self.ellipse([x - br, y - br * 0.8 + r * 0.22,
                              x + br, y + br * 0.8 + r * 0.22],
                             FLUFF_SHADE)
        for x, y, br in blobs:
            self.ellipse([x - br, y - br * 0.85, x + br, y + br * 0.85],
                         FLUFF)
        # a couple of curl marks so it reads as stuffing, not snow
        for _ in range(1):
            x = cx + rng.uniform(-r * 0.4, r * 0.4)
            y = cy + rng.uniform(-r * 0.25, r * 0.25)
            self.arc([x - r * 0.22, y - r * 0.16, x + r * 0.22, y + r * 0.16],
                     rng.uniform(0, 180), rng.uniform(200, 360),
                     FLUFF_LINE, width=3)


def draw_room(c, rng):
    for y in range(0, 712):
        c.d.line([(0, sc(y)), (sc(W), sc(y))],
                 fill=lerp(WALL_TOP, WALL_BOT, y / 712))
    c.d.rectangle([0, sc(712), sc(W), sc(H)], fill=FLOOR)
    for i, y in enumerate(range(748, H, 56)):
        c.line([(0, y), (W, y)], FLOOR_LINE, width=3, smooth=False)
        for x in range((i * 173) % 340, W, 340):
            c.line([(x, y), (x - 18, y + 56)], FLOOR_LINE, width=3,
                   smooth=False)
    c.line([(0, 712), (W, 712)], (214, 178, 128), width=8, smooth=False)
    # rug under the sofa
    c.ellipse([70, 812, 954, 1010], RUG)
    c.ellipse([130, 838, 894, 990], RUG_RING)
    c.ellipse([196, 860, 828, 968], RUG)
    # tilted picture, knocked crooked by the blast
    cx, cy, ang = 196, 196, math.radians(-7)
    def rot(x, y):
        dx, dy = x - cx, y - cy
        return (cx + dx * math.cos(ang) - dy * math.sin(ang),
                cy + dx * math.sin(ang) + dy * math.cos(ang))
    frame = [rot(76, 92), rot(316, 92), rot(316, 300), rot(76, 300)]
    c.poly(frame, (146, 96, 52), INK, width=5, smooth=False)
    inner = [rot(98, 114), rot(294, 114), rot(294, 278), rot(98, 278)]
    c.poly(inner, (188, 222, 226), None, smooth=False)
    hill = [rot(98, 278), rot(160, 196), rot(226, 244), rot(262, 210),
            rot(294, 240), rot(294, 278)]
    c.poly(hill, (122, 176, 128), None, smooth=False)
    sun = rot(248, 152)
    c.ellipse([sun[0] - 26, sun[1] - 26, sun[0] + 26, sun[1] + 26],
              (250, 204, 84), INK, width=4)


def draw_sofa(c, rng):
    # backrest
    c.rrect([118, 438, 906, 712], 56, TEAL, INK, width=6)
    c.rrect([150, 466, 492, 676], 40, TEAL_LIGHT, TEAL_DARK, width=5)
    c.rrect([532, 466, 874, 676], 40, TEAL_LIGHT, TEAL_DARK, width=5)
    for x in (238, 404, 620, 786):  # tuft buttons
        c.ellipse([x - 9, 556, x + 9, 574], TEAL_DARK)
    # seat base and legs
    c.rrect([104, 676, 920, 838], 34, TEAL_DARK, INK, width=6)
    for x in (150, 842):
        c.poly([(x, 838), (x + 34, 838), (x + 28, 884), (x + 6, 884)],
               (120, 76, 44), INK, width=4, smooth=False)
    # intact left seat cushion: pristine, smug contrast
    c.rrect([196, 640, 452, 742], 30, TEAL_PALE, INK, width=5)
    c.line([(216, 668), (432, 668)], TEAL, width=4)
    # arms
    c.rrect([66, 556, 216, 826], 52, TEAL, INK, width=6)
    c.rrect([808, 556, 958, 826], 52, TEAL, INK, width=6)
    c.ellipse([86, 548, 196, 626], TEAL_LIGHT, TEAL_DARK, width=5)
    c.ellipse([828, 548, 938, 626], TEAL_LIGHT, TEAL_DARK, width=5)


def draw_crater(c, rng):
    """The burst cushion under the dog: torn flaps, springs, fluff mound."""
    # dark crater mouth
    c.ellipse([252, 668, 800, 822], (16, 52, 52), INK, width=5)
    # springs peeking out, left and right
    for sx, flip in ((318, 1), (716, -1)):
        zig = [(sx + flip * (18 if i % 2 else -18), 742 - i * 17)
               for i in range(5)]
        c.line(zig, (150, 158, 166), width=8)
        c.line(zig, (96, 104, 112), width=3)
    # torn fabric flaps curling open
    left_flap = [(268, 742), (330, 668), (420, 700), (452, 768),
                 (372, 806), (292, 792)]
    right_flap = [(776, 736), (706, 662), (622, 696), (592, 766),
                  (678, 804), (756, 788)]
    for flap in (left_flap, right_flap):
        c.poly(flap, TEAL_PALE, INK, width=5)
        inner = [(x + (512 - x) * 0.16, y - 12) for x, y in flap]
        c.poly(inner, CORAL, None)
    # dashed stitching along the burst seam
    for i in range(9):
        x = 300 + i * 56
        y = 800 - 26 * math.sin(i / 8 * math.pi)
        c.line([(x, y), (x + 26, y - 4)], CREAM, width=5, smooth=False)
    # fluff mound the dog sits in
    for cx, cy, r in [(330, 742, 74), (440, 766, 88), (560, 770, 92),
                      (676, 748, 80), (752, 776, 62), (282, 788, 56)]:
        c.puff(cx, cy, r, rng)


def draw_dog(c, rng):
    # tail sweeping out to the right, feathered, thumping with innocence
    tail = [(640, 726), (756, 700), (838, 748), (846, 806), (756, 830),
            (664, 800), (624, 764)]
    c.poly(tail, GOLD, INK, width=6)
    for i in range(4):
        c.line([(700 + i * 34, 742 + i * 6), (742 + i * 30, 792 + i * 4)],
               GOLD_DARK, width=5)
    # haunches spread wide, sitting proud
    c.poly([(372, 596), (300, 676), (292, 788), (372, 832), (452, 800),
            (452, 668)], GOLD, INK, width=6)
    c.poly([(652, 596), (724, 676), (732, 788), (652, 832), (572, 800),
            (572, 668)], GOLD, INK, width=6)
    # hind paws poking out of the fluff
    for cx in (330, 694):
        c.ellipse([cx - 58, 792, cx + 58, 848], GOLD_LIGHT, INK, width=5)
        for dx in (-30, 0, 30):
            c.line([(cx + dx, 806), (cx + dx, 832)], GOLD_DARK, width=4,
                   smooth=False)
    # upright torso, chest out
    torso = [(512, 430), (606, 478), (640, 612), (612, 764), (512, 800),
             (412, 764), (384, 612), (418, 478)]
    c.poly(torso, GOLD, INK, width=6)
    # cream chest ruff, zigzag feathering
    ruff = [(512, 452), (558, 508), (536, 522), (562, 578), (534, 590),
            (550, 648), (520, 652), (528, 710), (512, 688), (496, 710),
            (504, 652), (474, 648), (490, 590), (462, 578), (488, 522),
            (466, 508)]
    c.poly(ruff, CREAM, None, smooth=False)
    # left front leg planted straight down, paw on the fluff
    c.poly([(424, 596), (478, 596), (484, 776), (430, 776)], GOLD_LIGHT,
            INK, width=6)
    c.ellipse([412, 756, 502, 812], GOLD_LIGHT, INK, width=5)
    for dx in (-24, 4, 32):
        c.line([(457 + dx, 776), (457 + dx, 800)], GOLD_DARK, width=4,
               smooth=False)
    # right front leg raised in an oath, paw pad to the viewer
    c.poly([(588, 560), (648, 528), (700, 600), (640, 652), (592, 624)],
           GOLD_LIGHT, INK, width=6)
    c.ellipse([664, 466, 776, 594], GOLD_LIGHT, INK, width=6)
    c.ellipse([696, 522, 744, 572], PINK, INK, width=4)      # main pad
    for dx, dy in [(-38, -34), (-13, -48), (14, -48), (38, -32)]:
        c.ellipse([720 + dx - 15, 522 + dy - 19, 720 + dx + 15,
                   522 + dy + 19], PINK, INK, width=4)        # toe beans
    # collar and tag
    c.poly([(428, 452), (596, 452), (584, 496), (440, 496)], CORAL, INK,
           width=5)
    c.ellipse([488, 488, 536, 536], (250, 204, 84), INK, width=4)
    c.ellipse([504, 504, 520, 520], CORAL)

    # ---- head ----
    # floppy ears behind the skull
    c.poly([(402, 262), (322, 318), (316, 448), (366, 508), (436, 470),
            (440, 348)], GOLD_DARK, INK, width=6)
    c.poly([(622, 262), (702, 318), (708, 448), (658, 508), (588, 470),
            (584, 348)], GOLD_DARK, INK, width=6)
    for side in (-1, 1):
        for i in range(3):
            x = 512 + side * (128 + i * 8)
            c.line([(x, 360 + i * 44), (x + side * 16, 428 + i * 40)],
                   (168, 98, 36), width=5)
    # skull and cheeks
    c.poly([(512, 196), (616, 232), (650, 340), (612, 452), (512, 486),
            (412, 452), (374, 340), (408, 232)], GOLD, INK, width=6)
    c.ellipse([420, 356, 604, 492], GOLD_LIGHT)               # muzzle mass
    c.ellipse([446, 384, 578, 486], CREAM)
    # forehead blaze
    c.poly([(512, 210), (544, 268), (530, 344), (512, 322), (494, 344),
            (480, 268)], GOLD_LIGHT, None)
    # nose
    c.poly([(512, 382), (552, 392), (546, 428), (512, 440), (478, 428),
            (472, 392)], (52, 34, 28), INK, width=4)
    c.ellipse([490, 394, 514, 408], (150, 120, 110))
    # smug mouth: one corner lifted, the other flat
    c.line([(512, 440), (512, 456)], INK, width=5, smooth=False)
    c.line([(512, 456), (478, 470), (452, 458)], INK, width=6)
    c.line([(512, 456), (548, 472), (576, 452)], INK, width=6)
    # eyes: half-lidded, pupils slid sideways at the accuser
    for cx in (448, 576):
        c.ellipse([cx - 34, 306, cx + 34, 352], (255, 252, 246), INK,
                  width=5)
        c.ellipse([cx - 30, 312, cx + 2, 348], (52, 34, 28))
        c.ellipse([cx - 24, 316, cx - 12, 328], (255, 255, 255))
        # heavy upper lid, lowered in calm denial
        c.poly([(cx - 38, 300), (cx + 38, 300), (cx + 34, 322),
                (cx - 34, 326)], GOLD, None, smooth=False)
        c.line([(cx - 38, 322), (cx, 330), (cx + 38, 320)], INK, width=7)
        # raised brow
        c.line([(cx - 36, 276), (cx, 262), (cx + 38, 274)], GOLD_DARK,
               width=9)
    # fluff wig: the evidence worn as a judge's wig
    for cx, cy, r in [(428, 216, 52), (512, 188, 62), (596, 216, 52),
                      (382, 272, 40), (642, 272, 40)]:
        c.puff(cx, cy, r, rng)
    c.puff(392, 420, 30, rng)   # puff stuck to one cheek
    c.puff(616, 452, 24, rng)   # and one on the jaw


def draw_shreds(c, rng):
    """Torn cushion fabric: shreds in the air, flaps draped over the seat
    front, springs sprung. This is the wreckage the dog is denying."""
    # burst seam flaps draped over the front edge of the seat, both sides
    for flap in ([(206, 748), (262, 706), (292, 736), (330, 700),
                  (366, 776), (318, 858), (238, 844), (210, 796)],
                 [(818, 748), (762, 706), (732, 736), (694, 700),
                  (658, 776), (706, 858), (786, 844), (814, 796)]):
        c.poly(flap, TEAL_PALE, INK, width=5, smooth=False)
        strip = [flap[4], flap[5], flap[6],
                 (flap[6][0], flap[6][1] - 30), (flap[5][0], flap[5][1] - 36),
                 (flap[4][0], flap[4][1] + 4)]
        c.poly(strip, CORAL, None, smooth=False)
        for i in range(4):
            x = flap[0][0] + (flap[5][0] - flap[0][0]) * i / 3
            y = flap[0][1] + (flap[5][1] - flap[0][1]) * i / 3
            c.line([(x, y), (x + 20, y + 10)], CREAM, width=5, smooth=False)
    # sprung springs standing proud of the crater, flanking the dog
    for sx in (306, 718):
        zig = [(sx + (16 if i % 2 else -16), 756 - i * 17) for i in range(6)]
        c.line(zig, (150, 158, 166), width=8)
        c.line(zig, (96, 104, 112), width=3)


def draw_fluff_field(c, rng):
    # explosion ring of floating puffs around the crater
    ring = [(196, 470, 46), (150, 600, 54), (866, 478, 44), (884, 616, 52),
            (262, 356, 38), (770, 348, 36), (120, 726, 48), (912, 742, 46)]
    for cx, cy, r in ring:
        c.puff(cx, cy, r, rng)
    # small drifting bits
    for _ in range(26):
        x = rng.uniform(60, 964)
        y = rng.uniform(120, 700)
        if 300 < x < 800 and 140 < y < 840:
            continue  # keep the dog's face clear
        r = rng.uniform(9, 22)
        c.puff(x, y, r, rng, shade=False)
    # drifts burying the floor and sofa arms
    for cx, cy, r in [(150, 880, 84), (300, 916, 96), (472, 936, 104),
                      (652, 930, 100), (820, 900, 92), (930, 856, 70),
                      (96, 816, 62), (140, 596, 44), (882, 592, 44),
                      (238, 806, 58), (790, 812, 58)]:
        c.puff(cx, cy, r, rng)
    # paw prints pressed into the front drift, leading to the sofa
    for cx, cy in [(392, 952), (486, 978), (584, 950)]:
        c.ellipse([cx - 22, cy - 13, cx + 22, cy + 13], FLUFF_SHADE)
        for dx in (-20, 0, 20):
            c.ellipse([cx + dx - 8, cy - 30, cx + dx + 8, cy - 16],
                      FLUFF_SHADE)


def draw_bubble(c):
    # tail first, bubble over it
    c.poly([(648, 196), (596, 282), (700, 216)], FLUFF, INK, width=5,
           smooth=False)
    c.rrect([574, 44, 986, 216], 44, FLUFF, INK, width=6)
    c.d.rectangle([sc(600), sc(120), sc(720), sc(210)], fill=FLUFF)
    here = os.path.dirname(os.path.abspath(__file__))
    font = ImageFont.truetype(
        os.path.join(here, "fonts", "DejaVuSans-Bold.ttf"), sc(33))
    lines = ["In my defense,", "it was already", "making that sound."]
    for i, text in enumerate(lines):
        c.d.text((sc(780), sc(70 + i * 50)), text, font=font, fill=INK,
                 anchor="ma")


def render():
    rng = random.Random(20261217)
    c = Canvas()
    draw_room(c, rng)
    draw_sofa(c, rng)
    draw_crater(c, rng)
    draw_dog(c, rng)
    draw_shreds(c, rng)
    draw_fluff_field(c, rng)
    draw_bubble(c)
    return c.img.resize((W, H), Image.LANCZOS)


def main(argv):
    if len(argv) > 2:
        print(f"usage: {argv[0]} [output_dir]", file=sys.stderr)
        return 2
    output_dir = argv[1] if len(argv) > 1 else "/output"
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.png")
    render().save(path, format="PNG", optimize=True)
    print(f"wrote {path} ({os.path.getsize(path)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
