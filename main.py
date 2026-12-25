"""Caught red-pawed: guilty dog beside a ruined Christmas dinner.

Concepts weighed (instant laugh / story at a glance / expression / craft,
gate: PNG or JPEG, <=1024x1024, <=1 MiB):
1. Dog under the table only, eyes peeking out -- cute, but the ruined
   dinner (the actual crime) would be mostly hidden.
2. Dog wearing the whole turkey like a helmet -- big gag, yet it reads as
   slapstick costume more than caught-and-lying innocence.
3. Overhead crime-scene layout with paw-print trail -- tells a story, but
   loses the face, and expression is a named judging criterion.
4. Dog frozen mid-bite, drumstick in mouth -- clear guilt, no fake
   innocence, which is the funniest half of the brief.
5. Chosen: the dog sits front and center beside the wrecked table, gravy
   on its muzzle, one paw still pinning the stolen turkey leg, ears down,
   eyebrows up, eyes sliding sideways, Santa hat askew, speech bubble
   blaming the cat. Crime, culprit and lie all read in one glance.
Pure stdlib raster drawing + PNG encoding, so the grader needs nothing
beyond Python itself.
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(rgb)


def span(y, x0, x1, rgb):
    if 0 <= y < H:
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 >= x0:
            i = (y * W + x0) * 3
            px[i:i + (x1 - x0 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, rgb):
    for y in range(y0, y1 + 1):
        span(y, x0, x1, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1 - t * t)
            span(y, int(cx - dx), int(cx + dx), rgb)


def ring(cx, cy, rx, ry, thick, rgb):
    for k in range(240):
        a = 2 * math.pi * k / 240
        ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a), thick, thick, rgb)


def poly(points, rgb):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            span(y, int(a), int(b), rgb)


def stroke(points, thick, rgb):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
        for s in range(steps + 1):
            ellipse(x1 + (x2 - x1) * s / steps, y1 + (y2 - y1) * s / steps,
                    thick, thick, rgb)


def arc(cx, cy, rx, ry, a0, a1, thick, rgb):
    pts = [(cx + rx * math.cos(a0 + (a1 - a0) * k / 40),
            cy + ry * math.sin(a0 + (a1 - a0) * k / 40)) for k in range(41)]
    stroke(pts, thick, rgb)


GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    " ": ["....."] * 7,
}


def lettering(text, x, y, scale, rgb):
    for ch in text:
        glyph = GLYPHS[ch]
        for row, line in enumerate(glyph):
            for col, cell in enumerate(line):
                if cell == "#":
                    rect(x + col * scale, y + row * scale,
                         x + col * scale + scale - 2,
                         y + row * scale + scale - 2, rgb)
        x += 6 * scale


def scene():
    rng = random.Random(1225)
    # warm wall with a soft vertical gradient, then plank floor
    for y in range(0, 760):
        t = y / 760
        rect(0, y, W - 1, y, (int(246 - 26 * t), int(226 - 34 * t), int(196 - 40 * t)))
    for y in range(760, H):
        t = (y - 760) / 264
        rect(0, y, W - 1, y, (int(150 - 30 * t), int(98 - 20 * t), int(58 - 12 * t)))
    for x in range(0, W, 128):
        stroke([(x, 760), (x - 60, H)], 2, (110, 70, 40))
    rect(0, 748, W - 1, 762, (120, 76, 44))
    # garland swags with coloured lights across the top
    for base in (30, 360, 690):
        pts = [(base + 300 * k / 40, 26 + 74 * math.sin(math.pi * k / 40))
               for k in range(41)]
        stroke(pts, 9, (44, 104, 52))
        for k in range(0, 41, 4):
            x, y = pts[k]
            bulb = [(214, 48, 49), (245, 176, 65), (66, 135, 245), (240, 240, 220)][k % 4]
            ellipse(x, y + 16, 10, 13, bulb)
            ellipse(x - 3, y + 11, 3, 4, (255, 255, 255))
    # leaning Christmas tree, left, ornaments slipping
    poly([(150, 120), (40, 420), (260, 420)], (38, 96, 48))
    poly([(155, 280), (25, 580), (290, 580)], (32, 86, 42))
    poly([(160, 440), (15, 740), (310, 740)], (27, 76, 38))
    rect(138, 735, 185, 790, (96, 58, 32))
    for _ in range(46):
        x = rng.randint(45, 285)
        y = rng.randint(200, 720)
        if abs(x - 160) < (y - 110) * 0.24:
            ellipse(x, y, 11, 11, rng.choice([(205, 40, 45), (240, 190, 70),
                                               (90, 150, 230), (245, 245, 240)]))
    star = [(160 + (34 if k % 2 else 14) * math.cos(-math.pi / 2 + k * math.pi / 5),
             105 + (34 if k % 2 else 14) * math.sin(-math.pi / 2 + k * math.pi / 5))
            for k in range(10)]
    poly(star, (250, 200, 60))
    ellipse(300, 812, 17, 17, (205, 40, 45))   # escaped bauble on the floor
    ellipse(294, 805, 5, 5, (255, 220, 220))
    # the ruined dinner table, right side
    poly([(560, 560), (1005, 560), (975, 700), (590, 700)], (250, 246, 238))
    poly([(560, 560), (1005, 560), (990, 610), (575, 610)], (196, 44, 48))
    rect(610, 700, 640, 860, (90, 54, 30))
    rect(925, 700, 955, 860, (90, 54, 30))
    ellipse(790, 545, 190, 42, (228, 224, 216))          # big platter
    ellipse(790, 538, 168, 34, (240, 236, 228))
    ellipse(760, 512, 105, 52, (176, 104, 52))           # picked-clean turkey
    ellipse(735, 495, 62, 34, (196, 124, 64))
    for bx, by, ang in [(700, 470, -0.7), (815, 468, 0.6), (760, 455, 0.05)]:
        ex, ey = bx + 58 * math.sin(ang), by - 52 * math.cos(ang)
        stroke([(bx, by), (ex, ey)], 9, (248, 244, 230))
        ellipse(ex - 11, ey, 13, 13, (248, 244, 230))
        ellipse(ex + 11, ey, 13, 13, (248, 244, 230))
    ellipse(905, 552, 62, 20, (120, 66, 30))             # gravy lake on cloth
    ellipse(668, 562, 44, 15, (120, 66, 30))
    for _ in range(34):                                  # peas everywhere
        ellipse(rng.randint(590, 990), rng.randint(525, 600), 8, 8, (86, 160, 70))
    poly([(612, 600), (660, 585), (648, 618)], (235, 238, 242))   # plate shards
    poly([(940, 612), (985, 598), (972, 630)], (235, 238, 242))
    stroke([(958, 520), (990, 575)], 5, (200, 214, 224))          # toppled goblet
    ellipse(962, 512, 22, 30, (170, 60, 70))
    stroke([(640, 545), (612, 600)], 8, (244, 238, 220))          # fallen candle
    ellipse(608, 606, 12, 7, (250, 190, 80))
    # gravy paw-print trail from table to culprit
    for i, (gx, gy) in enumerate([(700, 760), (640, 800), (705, 845), (635, 890)]):
        ellipse(gx, gy, 20, 15, (122, 68, 32))
        for toe in (-20, -7, 7, 20):
            ellipse(gx + toe, gy - 22, 7, 9, (122, 68, 32))
    # --- the dog, front and centre, sitting very, very innocently ---
    ellipse(470, 930, 235, 46, (96, 60, 36))             # floor shadow
    stroke([(300, 880), (215, 925), (190, 880)], 26, (150, 96, 48))  # tucked tail
    ellipse(470, 800, 185, 165, (196, 132, 70))          # body
    ellipse(470, 845, 118, 118, (232, 190, 132))         # belly
    for leg_x in (385, 555):                             # front legs
        rect(leg_x - 34, 800, leg_x + 34, 935, (196, 132, 70))
        ellipse(leg_x, 940, 52, 26, (206, 144, 80))
        for toe in (-26, 0, 26):
            stroke([(leg_x + toe, 922), (leg_x + toe, 950)], 4, (140, 88, 44))
    # stolen turkey leg pinned under the right paw -- exhibit A
    ellipse(612, 905, 58, 42, (172, 96, 46))
    ellipse(598, 888, 34, 22, (196, 124, 64))
    stroke([(655, 930), (712, 968)], 11, (248, 244, 230))
    ellipse(718, 958, 15, 15, (248, 244, 230))
    ellipse(724, 978, 15, 15, (248, 244, 230))
    ellipse(585, 918, 46, 24, (206, 144, 80))            # paw on the evidence
    # head
    ellipse(338, 470, 62, 128, (146, 90, 44))            # droopy ears
    ellipse(606, 470, 62, 128, (146, 90, 44))
    ellipse(472, 470, 168, 158, (210, 146, 82))
    ellipse(472, 548, 104, 78, (240, 206, 156))          # muzzle
    ellipse(472, 512, 42, 30, (52, 38, 36))              # nose
    ellipse(458, 502, 13, 8, (120, 100, 96))
    arc(472, 545, 52, 34, 0.25, math.pi - 0.25, 6, (90, 54, 34))   # wobbly mouth
    ellipse(548, 575, 30, 17, (122, 68, 32))             # gravy smear, cheek
    ellipse(560, 598, 12, 20, (122, 68, 32))             # gravy drip
    ellipse(408, 585, 18, 11, (122, 68, 32))
    # wide eyes sliding sideways, away from the wreckage
    for eye_x in (405, 540):
        ellipse(eye_x, 448, 40, 46, (255, 255, 255))
        ellipse(eye_x - 17, 452, 17, 21, (40, 30, 28))
        ellipse(eye_x - 23, 443, 6, 7, (255, 255, 255))
        arc(eye_x, 398, 46, 26, math.pi * 1.12, math.pi * 1.88, 9, (120, 72, 36))
    # Santa hat, knocked sideways by the heist
    poly([(392, 352), (560, 318), (640, 210)], (205, 40, 48))
    stroke([(378, 362), (575, 326)], 30, (250, 248, 244))
    ellipse(648, 202, 34, 34, (250, 248, 244))
    # speech bubble: the defence rests
    ellipse(790, 215, 205, 92, (255, 255, 255))
    poly([(640, 265), (585, 345), (700, 290)], (255, 255, 255))
    ring(790, 215, 205, 92, 4, (90, 70, 60))
    lettering("IT WAS", 668, 162, 7, (52, 40, 36))
    lettering("THE CAT.", 628, 228, 7, (52, 40, 36))


def save_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    scene()
    folder = "/output"
    try:
        os.makedirs(folder, exist_ok=True)
    except OSError:
        folder = os.path.join(os.getcwd(), "output")
        os.makedirs(folder, exist_ok=True)
    size = save_png(os.path.join(folder, "entry.png"))
    # Gate guard: a whole 1024x1024 PNG of at most 1 MiB.
    assert size <= 1048576, size


if __name__ == "__main__":
    main()
