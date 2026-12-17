#!/usr/bin/env python3
"""Draw the caption-free 'Wake the Cat' picture locally with PIL shapes.

Original cartoon, drawn at 2x and downscaled to 1024x1024. No text,
letters, numerals or captions anywhere in the image: the clock face
carries only dot ticks, and sleep is shown with bubbles, not letters.
The entrypoint copies the finished entry.png; nothing draws at grade
time.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw

S = 2  # supersample factor
W = H = 1024 * S
OUT = Path(__file__).resolve().parent / "entry.png"

INK = (58, 42, 52)
WALL_TOP = (255, 226, 178)
WALL_BOT = (255, 199, 148)
FLOOR = (176, 116, 78)
FLOOR_DARK = (148, 92, 60)
RUG = (94, 156, 168)
RUG_RING = (72, 128, 142)
BLANKET = (88, 140, 196)
BLANKET_DARK = (64, 110, 162)
CAT = (244, 141, 52)
CAT_DARK = (214, 105, 32)
CAT_LIGHT = (255, 178, 96)
CREAM = (255, 238, 214)
PINK = (244, 130, 150)
CLOCK_RED = (214, 58, 62)
CLOCK_DARK = (168, 38, 46)
GOLD = (250, 194, 64)
GOLD_DARK = (216, 154, 32)
FACE = (255, 248, 230)
TEAL = (52, 138, 150)
WHITE = (255, 255, 255)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def ellipse(d, xy, fill, outline=None, width=1):
    d.ellipse(box(*xy), fill=fill, outline=outline, width=sc(width))


def circle(d, cx, cy, r, fill, outline=None, width=1):
    ellipse(d, (cx - r, cy - r, cx + r, cy + r), fill, outline, width)


def line(d, pts, fill, width=4):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=sc(width),
           joint="curve")
    for x, y in (pts[0], pts[-1]):
        circle(d, x, y, width / 2, fill)


def arc(d, xy, start, end, fill, width=5):
    d.arc(box(*xy), start, end, fill=fill, width=sc(width))


def poly(d, pts, fill, outline=None, width=1):
    d.polygon([(sc(x), sc(y)) for x, y in pts], fill=fill)
    if outline:
        line(d, pts + [pts[0]], outline, width)


def rounded(d, xy, radius, fill, outline=None, width=1):
    d.rounded_rectangle(box(*xy), radius=sc(radius), fill=fill,
                        outline=outline, width=sc(width))


def drop(d, cx, cy, size, fill=(110, 190, 235)):
    """A teardrop: sweat, splash or drool."""
    poly(d, [(cx, cy - size), (cx - size * 0.62, cy + size * 0.45),
             (cx + size * 0.62, cy + size * 0.45)], fill)
    circle(d, cx, cy + size * 0.42, size * 0.62, fill)
    circle(d, cx - size * 0.22, cy + size * 0.3, size * 0.16, WHITE)


def starburst(d, cx, cy, r_out, r_in, points, fill):
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / points - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    poly(d, pts, fill)


def background(d):
    # Warm morning wall, graded by hand in horizontal bands.
    for y in range(0, 700, 8):
        t = y / 700
        col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                    for i in range(3))
        d.rectangle(box(0, y, 1024, y + 8), fill=col)
    # Floor boards.
    d.rectangle(box(0, 700, 1024, 1024), fill=FLOOR)
    for i, y in enumerate(range(730, 1024, 58)):
        line(d, [(0, y), (1024, y)], FLOOR_DARK, 4)
        for x in range((i * 173) % 340, 1024, 340):
            line(d, [(x, y), (x - 18, y + 58)], FLOOR_DARK, 3)
    line(d, [(0, 700), (1024, 700)], FLOOR_DARK, 7)

    # Window, top right: the sun is already high. It is LATE.
    rounded(d, (700, 56, 972, 356), 26, (255, 250, 238), INK, 6)
    rounded(d, (722, 78, 950, 334), 16, (168, 222, 246))
    circle(d, 884, 140, 44, GOLD)
    circle(d, 884, 140, 34, (255, 214, 92))
    for a in range(0, 360, 45):
        x0 = 884 + 56 * math.cos(math.radians(a))
        y0 = 140 + 56 * math.sin(math.radians(a))
        x1 = 884 + 72 * math.cos(math.radians(a))
        y1 = 140 + 72 * math.sin(math.radians(a))
        line(d, [(x0, y0), (x1, y1)], GOLD_DARK, 7)
    ellipse(d, (738, 108, 846, 152), WHITE)
    ellipse(d, (772, 88, 862, 140), WHITE)
    ellipse(d, (820, 252, 946, 296), (226, 244, 252))
    line(d, [(836, 78), (836, 334)], (255, 250, 238), 12)
    line(d, [(722, 206), (950, 206)], (255, 250, 238), 12)
    # Curtains pulled wide, giving up.
    poly(d, [(700, 56), (762, 56), (736, 250), (700, 330)], (232, 96, 110))
    poly(d, [(972, 56), (914, 56), (940, 250), (972, 330)], (232, 96, 110))
    line(d, [(688, 52), (984, 52)], INK, 9)
    circle(d, 688, 52, 13, GOLD, INK, 4)
    circle(d, 984, 52, 13, GOLD, INK, 4)
    # Sunbeam spilling across the floor toward the cat. Pointedly ignored.
    poly(d, [(730, 356), (950, 356), (1010, 760), (640, 760)],
         (255, 236, 170))
    # A small wall picture, tilted by all the ringing. Fish silhouette only.
    poly(d, [(96, 108), (292, 84), (306, 232), (110, 258)], (255, 250, 238),
         INK, 6)
    ellipse(d, (150, 150, 248, 202), TEAL)
    poly(d, [(244, 152), (282, 128), (280, 206), (244, 198)], TEAL)
    circle(d, 172, 168, 7, WHITE)


def bed_and_rug(d):
    ellipse(d, (40, 742, 1000, 1006), RUG_RING)
    ellipse(d, (72, 758, 968, 990), RUG)
    ellipse(d, (150, 788, 890, 962), (112, 176, 186))
    # Big round cushion the cat has claimed entirely.
    ellipse(d, (120, 640, 920, 940), BLANKET_DARK)
    ellipse(d, (120, 612, 920, 912), BLANKET)
    ellipse(d, (176, 640, 864, 880), (110, 162, 214))
    for x in range(210, 850, 92):  # blanket stitching dots
        circle(d, x, 856, 7, (196, 222, 248))
    # Squashed spare pillow poking out at the back.
    ellipse(d, (636, 566, 896, 700), (255, 240, 222), INK, 5)
    ellipse(d, (668, 590, 862, 678), (255, 248, 236))


def failed_tools(d):
    """The morning's earlier attempts, scattered and spent."""
    # Tipped bucket and its puddle (foreground left).
    ellipse(d, (52, 920, 300, 982), (140, 205, 238))
    ellipse(d, (86, 934, 262, 970), (178, 226, 248))
    poly(d, [(96, 838), (196, 862), (182, 938), (104, 924)], TEAL, INK, 5)
    ellipse(d, (88, 826, 204, 874), (66, 162, 176), INK, 5)
    ellipse(d, (104, 836, 188, 864), (178, 226, 248))
    arc(d, (96, 792, 200, 884), 180, 340, INK, 6)
    drop(d, 238, 918, 13)
    drop(d, 282, 946, 10)
    # Drum with snapped sticks (foreground right).
    ellipse(d, (806, 856, 972, 918), (240, 226, 200), INK, 5)
    d.rectangle(box(806, 886, 972, 946), fill=CLOCK_RED)
    ellipse(d, (806, 916, 972, 976), CLOCK_DARK)
    for x in (830, 872, 914, 950):
        line(d, [(x, 892), (x + 18, 940)], GOLD, 6)
    line(d, [(852, 884), (788, 816)], (196, 140, 84), 9)
    circle(d, 786, 814, 13, CREAM, INK, 4)
    line(d, [(922, 880), (972, 806)], (196, 140, 84), 9)
    circle(d, 974, 802, 13, CREAM, INK, 4)
    # Cymbals, one face-down in defeat.
    ellipse(d, (700, 946, 830, 986), GOLD, GOLD_DARK, 5)
    ellipse(d, (736, 954, 796, 978), (255, 220, 110))
    ellipse(d, (618, 920, 742, 972), GOLD_DARK, INK, 4)
    ellipse(d, (652, 932, 708, 960), GOLD)
    # A second, tiny alarm clock that has fainted clean away.
    ellipse(d, (452, 892, 540, 976), (150, 170, 190), INK, 5)
    ellipse(d, (464, 902, 528, 966), FACE)
    line(d, [(480, 920), (496, 936)], INK, 6)
    line(d, [(496, 920), (480, 936)], INK, 6)
    line(d, [(504, 920), (520, 936)], INK, 6)
    line(d, [(520, 920), (504, 936)], INK, 6)
    arc(d, (488, 944, 514, 968), 200, 340, INK, 5)
    ellipse(d, (456, 874, 496, 904), GOLD, INK, 4)
    ellipse(d, (502, 874, 542, 904), GOLD, INK, 4)
    line(d, [(470, 972), (458, 998)], INK, 8)
    line(d, [(522, 972), (536, 998)], INK, 8)


def alarm_clock(d):
    """The hero clock, being used as a pillow and hating every second.

    Drawn before the cat's head so the cheek squashes down on top of it;
    its arms, bells and panic are drawn after the cat in clock_panic().
    """
    cx, cy = 248, 700
    # Splayed little legs, braced under the weight.
    line(d, [(186, 778), (140, 832)], INK, 15)
    line(d, [(140, 832), (102, 828)], INK, 15)
    line(d, [(314, 778), (362, 828)], INK, 15)
    line(d, [(362, 828), (400, 822)], INK, 15)
    # Squashed body: wider than it is tall, for obvious reasons.
    ellipse(d, (112, 578, 388, 806), CLOCK_DARK)
    ellipse(d, (112, 566, 388, 794), CLOCK_RED)
    ellipse(d, (140, 590, 360, 770), FACE, INK, 6)
    # Dot ticks only -- no numerals, no text.
    for i in range(12):
        a = math.radians(i * 30)
        r = 82 if i % 3 == 0 else 86
        circle(d, cx + r * math.cos(a), cy - 24 + r * 0.82 * math.sin(a),
               7 if i % 3 == 0 else 4, INK)
    # Hands stuck pointing at far-too-late, trembling.
    line(d, [(cx, cy - 24), (cx - 8, cy - 92)], INK, 11)
    line(d, [(cx, cy - 24), (cx + 66, cy + 6)], INK, 9)
    circle(d, cx, cy - 24, 11, CLOCK_RED, INK, 4)


def cat(d):
    """One enormous orange cat, dead to the world."""
    # Tail first: a fat curl around the cushion, tip twitching in a dream.
    arc(d, (640, 560, 980, 900), -40, 210, CAT, 62)
    arc(d, (640, 560, 980, 900), -40, 210, CAT_DARK, 62)
    arc(d, (648, 568, 972, 892), -38, 208, CAT, 50)
    for a in (-20, 18, 58, 100, 142):
        x = 810 + 162 * math.cos(math.radians(a))
        y = 730 + 162 * math.sin(math.radians(a))
        line(d, [(x - 14, y - 18), (x + 16, y + 20)], CAT_DARK, 13)
    circle(d, 958, 622, 40, CAT)
    circle(d, 972, 606, 26, CAT_LIGHT)

    # Body: a sprawling loaf taking up most of the cushion.
    ellipse(d, (300, 470, 880, 880), CAT)
    ellipse(d, (360, 560, 820, 862), CAT_LIGHT)
    ellipse(d, (430, 610, 760, 856), CREAM)  # belly, presented to the world
    # Back stripes.
    for x, y, ln in ((520, 500, 64), (612, 486, 72), (700, 500, 64),
                     (778, 536, 54)):
        arc(d, (x - 16, y, x + 16, y + ln), 270, 90, CAT_DARK, 15)
    # Hind leg kicked out in total relaxation, toes spread.
    ellipse(d, (700, 740, 920, 846), CAT)
    ellipse(d, (836, 716, 962, 830), CAT_LIGHT, INK, 5)
    for i, dx in enumerate((-38, -12, 14, 40)):
        circle(d, 900 + dx, 736 - abs(dx) // 3, 17, CREAM, INK, 4)
        circle(d, 900 + dx, 736 - abs(dx) // 3, 8, PINK)
    circle(d, 900, 788, 26, PINK)
    # Front paw draped forward, claws politely away.
    ellipse(d, (470, 760, 680, 856), CAT)
    ellipse(d, (586, 788, 700, 864), CAT_LIGHT, INK, 5)
    for dx in (-30, 0, 30):
        arc(d, (632 + dx, 806, 664 + dx, 848), 300, 120, CAT_DARK, 6)

    # Head, resting its full weight on the clock.
    circle(d, 372, 470, 168, CAT)
    # Ears: one up, one folded flat over the noisy side.
    poly(d, [(252, 386), (238, 256), (356, 322)], CAT, INK, 6)
    poly(d, [(268, 366), (262, 292), (330, 330)], PINK)
    poly(d, [(452, 336), (566, 268), (540, 402)], CAT, INK, 6)
    poly(d, [(468, 344), (532, 300), (518, 378)], PINK)
    # Forehead stripes.
    for dx in (-52, 0, 52):
        line(d, [(372 + dx, 318), (372 + dx, 362)], CAT_DARK, 13)
    # Cheek fluff and muzzle.
    ellipse(d, (252, 470, 492, 640), CAT_LIGHT)
    ellipse(d, (292, 510, 452, 632), CREAM)
    # Closed eyes: two serene curves. Nothing gets through.
    arc(d, (272, 438, 352, 500), 15, 165, INK, 11)
    arc(d, (404, 438, 484, 500), 15, 165, INK, 11)
    # Brows raised in bliss.
    arc(d, (282, 412, 344, 452), 200, 330, CAT_DARK, 8)
    arc(d, (414, 412, 476, 452), 210, 340, CAT_DARK, 8)
    # Nose and a tiny, contented mouth.
    poly(d, [(356, 522), (392, 522), (374, 544)], PINK, INK, 4)
    arc(d, (330, 532, 376, 578), 10, 150, INK, 8)
    arc(d, (374, 532, 420, 578), 30, 170, INK, 8)
    # Whiskers, limp.
    for dy, bend in ((-16, -8), (2, 6), (20, 22)):
        line(d, [(300, 536 + dy), (206, 528 + dy + bend)], INK, 5)
        line(d, [(448, 536 + dy), (542, 528 + dy + bend)], INK, 5)
    # Rosy cheeks.
    ellipse(d, (262, 512, 330, 556), (250, 170, 150))
    ellipse(d, (418, 512, 486, 556), (250, 170, 150))
    # (the ear nearest the bells is folded flat instead -- see ears)


def clock_panic(d):
    """Everything the clock is still trying, around the cat's head."""
    # Bells on springs either side of the squashed body, ringing hard.
    for bx in (138, 446):
        line(d, [(bx, 640), (bx - 6, 606)], INK, 9)
        ellipse(d, (bx - 44, 532, bx + 44, 610), GOLD, INK, 6)
        ellipse(d, (bx - 28, 544, bx + 12, 582), (255, 224, 120))
        circle(d, bx, 526, 12, CLOCK_RED, INK, 4)
    # Hammer between the bells, caught mid-swing above the clock face.
    line(d, [(250, 600), (232, 544)], INK, 9)
    circle(d, 230, 536, 15, INK)
    # Sound arcs flying outward, away from the serene face.
    for r in (52, 86, 120):
        arc(d, (138 - r, 571 - r, 138 + r, 571 + r), 140, 220, CLOCK_RED, 8)
        arc(d, (446 - r, 571 - r, 446 + r, 571 + r), -40, 40, CLOCK_RED, 8)
    starburst(d, 60, 500, 26, 11, 8, GOLD)
    starburst(d, 540, 500, 24, 10, 8, GOLD)

    # Clock's face, below the cat's chin: squeezed-shut effort.
    arc(d, (178, 664, 224, 698), 200, 340, INK, 8)
    arc(d, (274, 664, 320, 698), 200, 340, INK, 8)
    ellipse(d, (228, 708, 272, 756), INK)  # open shouting mouth
    ellipse(d, (238, 728, 262, 752), PINK)
    ellipse(d, (162, 700, 206, 728), (250, 160, 140))
    ellipse(d, (294, 700, 338, 728), (250, 160, 140))
    drop(d, 148, 636, 17)
    drop(d, 356, 630, 15)
    drop(d, 378, 686, 12)

    # Left arm blowing a trumpet up at the cat's folded ear.
    line(d, [(140, 700), (76, 646)], INK, 14)
    circle(d, 74, 644, 16, WHITE, INK, 5)
    poly(d, [(74, 644), (150, 566), (176, 620)], GOLD, INK, 5)
    ellipse(d, (142, 548, 190, 632), GOLD_DARK, INK, 5)
    ellipse(d, (154, 566, 182, 614), (150, 96, 20))
    for nx, ny, s_ in ((178, 512, 1.0), (216, 466, 0.8)):
        ellipse(d, (nx, ny, nx + 24 * s_, ny + 17 * s_), TEAL)
        line(d, [(nx + 22 * s_, ny + 4), (nx + 22 * s_, ny - 34 * s_)], TEAL, 7)
        poly(d, [(nx + 22 * s_, ny - 34 * s_), (nx + 42 * s_, ny - 25 * s_),
                 (nx + 22 * s_, ny - 14 * s_)], TEAL)
    # Right arm stretched right across the belly, tickling the hind
    # paw's toes with a slim feather. Still no reaction.
    line(d, [(362, 716), (560, 700), (790, 742)], INK, 14)
    circle(d, 794, 744, 16, WHITE, INK, 5)
    line(d, [(794, 744), (856, 700)], (120, 84, 52), 6)
    poly(d, [(856, 700), (902, 632), (934, 650), (896, 722)],
         (140, 210, 240), INK, 4)
    line(d, [(862, 696), (916, 648)], (90, 160, 196), 5)
    for t in (0.3, 0.55, 0.8):
        x = 862 + (916 - 862) * t
        y = 696 + (648 - 696) * t
        line(d, [(x, y), (x - 6, y - 20)], (90, 160, 196), 4)
        line(d, [(x, y), (x + 18, y - 8)], (90, 160, 196), 4)


def sleep_bubbles(d):
    """Sleep, shown as bubbles drifting up and popping on the noise."""
    for cx, cy, r in ((560, 300, 30), (624, 232, 42), (712, 150, 56)):
        ellipse(d, (cx - r, cy - r, cx + r, cy + r), (210, 238, 250))
        arc(d, (cx - r, cy - r, cx + r, cy + r), 120, 300, (130, 196, 226), 6)
        circle(d, cx - r * 0.36, cy - r * 0.4, r * 0.2, WHITE)
    # Drool, because this is deep, professional sleep.
    drop(d, 398, 596, 15, (150, 214, 244))
    line(d, [(386, 566), (396, 588)], (150, 214, 244), 7)
    # A dream fish, floating happily above the cat's head.
    ellipse(d, (470, 128, 612, 204), (255, 190, 120), INK, 5)
    poly(d, [(606, 136), (662, 104), (660, 216), (606, 196)], CAT_DARK,
         INK, 5)
    circle(d, 508, 156, 9, INK)
    arc(d, (528, 138, 574, 198), 270, 90, CAT_DARK, 7)
    for cx, cy, r in ((452, 210, 12), (478, 178, 17)):
        ellipse(d, (cx - r, cy - r, cx + r, cy + r), (226, 244, 252),
                (130, 196, 226), 4)


def main():
    img = Image.new("RGB", (W, H), WALL_TOP)
    d = ImageDraw.Draw(img, "RGBA")
    background(d)
    bed_and_rug(d)
    failed_tools(d)
    alarm_clock(d)
    cat(d)
    clock_panic(d)
    sleep_bubbles(d)
    img = img.resize((1024, 1024), Image.LANCZOS)
    img.save(OUT, optimize=True)
    print(f"{OUT.name}: {img.size[0]}x{img.size[1]}, "
          f"{OUT.stat().st_size} bytes")


if __name__ == "__main__":
    main()
