#!/usr/bin/env python3
"""Original editorial-cartoon image: a proud golden retriever sitting amid
exploded sofa-cushion fluff, pretending nothing happened.
Pure-Python rasterizer (no PIL): scanline shapes on a 2x supersampled
framebuffer, box-downsampled to 1024x1024, PNG written with zlib+struct."""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
fb = bytearray(W * H * 3)

# palette
INK = (74, 48, 32)
WALL = (246, 231, 199)
WALL_D = (238, 216, 176)
FLOOR = (176, 118, 72)
FLOOR_D = (150, 96, 56)
RUG = (178, 62, 58)
RUG_D = (148, 46, 46)
SOFA = (38, 128, 128)
SOFA_D = (28, 102, 104)
SOFA_L = (64, 156, 150)
CUSH = (232, 164, 76)
CUSH_D = (204, 132, 52)
FLUFF = (255, 252, 244)
FLUFF_S = (226, 218, 200)
GOLD = (232, 168, 80)
GOLD_D = (198, 128, 52)
GOLD_L = (248, 200, 120)
CREAM = (255, 238, 205)
NOSE = (52, 36, 34)
WHITE = (255, 255, 255)
PINK = (240, 140, 140)


def _row(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0); x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    fb[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x, y, w, h, c):
    for yy in range(int(y * S), int((y + h) * S)):
        _row(yy, int(x * S), int((x + w) * S) - 1, c)


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _row(yy, int(cx - dx), int(cx + dx), c)


def rellipse(cx, cy, rx, ry, deg, c):
    """Rotated ellipse, per-pixel in its bounding box."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    R = max(rx, ry) * S
    cx, cy = cx * S, cy * S
    rx, ry = rx * S, ry * S
    for yy in range(int(cy - R), int(cy + R) + 1):
        if yy < 0 or yy >= H:
            continue
        for xx in range(int(cx - R), int(cx + R) + 1):
            if xx < 0 or xx >= W:
                continue
            dx, dy = xx - cx, yy - cy
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            if u * u + v * v <= 1.0:
                i = (yy * W + xx) * 3
                fb[i:i + 3] = bytes(c)


def poly(pts, c):
    p = [(x * S, y * S) for x, y in pts]
    ys = [q[1] for q in p]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(p)):
            x1, y1 = p[i]; x2, y2 = p[(i + 1) % len(p)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _row(yy, int(xs[i]), int(xs[i + 1]), c)


def line(x1, y1, x2, y2, w, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * S / 2))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, w / 2, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = 90
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


def oellipse(cx, cy, rx, ry, c, ow=5):
    ellipse(cx, cy, rx + ow / 2, ry + ow / 2, INK)
    ellipse(cx, cy, rx, ry, c)


def opoly(pts, c, ow=5):
    poly(pts, c)
    for i in range(len(pts)):
        line(pts[i][0], pts[i][1], pts[(i + 1) % len(pts)][0],
             pts[(i + 1) % len(pts)][1], ow, INK)


def fluff(cx, cy, r):
    """One cloud-like puff of cushion stuffing."""
    for dx, dy, rr in ((-0.55, 0.15, 0.62), (0.0, -0.25, 0.78),
                       (0.55, 0.15, 0.62), (0.0, 0.3, 0.7)):
        ellipse(cx + dx * r, cy + dy * r, rr * r, rr * r * 0.82, FLUFF_S)
    for dx, dy, rr in ((-0.55, 0.1, 0.58), (0.0, -0.3, 0.74),
                       (0.55, 0.1, 0.58), (0.0, 0.25, 0.66)):
        ellipse(cx + dx * r, cy + dy * r, rr * r, rr * r * 0.82, FLUFF)
    arc(cx - r * 0.2, cy + r * 0.05, r * 0.42, r * 0.3, 200, 330, 3, FLUFF_S)
    arc(cx + r * 0.35, cy + r * 0.3, r * 0.3, r * 0.22, 190, 320, 3, FLUFF_S)


def draw():
    # ---- room ----
    rect(0, 0, 1024, 700, WALL)
    for x in range(0, 1024, 128):                    # wallpaper stripes
        rect(x, 0, 44, 700, WALL_D)
    rect(0, 688, 1024, 16, (210, 180, 138))          # skirting
    rect(0, 704, 1024, 320, FLOOR)
    for y in range(704, 1024, 52):                   # floor boards
        rect(0, y, 1024, 5, FLOOR_D)
    for x, y in ((180, 756), (640, 808), (330, 912), (820, 964), (90, 964)):
        rect(x, y, 5, 52, FLOOR_D)
    # tilted picture frame (collateral damage)
    opoly([(96, 96), (300, 70), (322, 240), (118, 268)], (120, 78, 44), 6)
    poly([(122, 116), (284, 94), (300, 222), (140, 244)], (168, 205, 220))
    ellipse(238, 140, 30, 30, (250, 205, 90))
    poly([(140, 244), (205, 168), (258, 214), (300, 222)], (110, 165, 105))
    # window right, curtain askew
    opoly([(768, 84), (948, 84), (948, 330), (768, 330)], WHITE, 6)
    rect(782, 98, 152, 218, (176, 216, 232))
    ellipse(884, 150, 34, 34, (252, 214, 100))
    rect(850, 98, 10, 218, WHITE); rect(782, 198, 152, 10, WHITE)
    poly([(768, 84), (824, 84), (800, 360), (752, 330)], RUG)
    poly([(948, 84), (896, 84), (930, 300), (962, 320)], RUG_D)
    # rug
    ellipse(512, 902, 470, 118, RUG_D)
    ellipse(512, 896, 452, 108, RUG)
    ellipse(512, 896, 392, 86, (196, 84, 72))
    ellipse(512, 896, 330, 66, RUG)

    # ---- sofa ----
    for x in (128, 856):                             # legs
        rect(x, 742, 26, 66, (96, 60, 36))
    opoly([(110, 700), (914, 700), (914, 768), (110, 768)], SOFA_D, 6)
    # backrest
    opoly([(132, 330), (892, 330), (892, 640), (132, 640)], SOFA, 7)
    for x in (330, 512, 694):                        # back seams + buttons
        line(x, 348, x, 622, 5, SOFA_D)
    for x in (232, 421, 603, 792):
        for y in (430, 540):
            ellipse(x, y, 9, 9, SOFA_D)
    rect(132, 330, 760, 26, SOFA_L)
    # arms
    for x0 in (84, 856):
        opoly([(x0, 452), (x0 + 84, 452), (x0 + 84, 748), (x0, 748)], SOFA, 7)
        ellipse(x0 + 42, 452, 46, 30, SOFA_L)
        arc(x0 + 42, 452, 46, 30, 180, 360, 5, INK)
    # left cushion: intact, smug
    opoly([(176, 596), (488, 596), (488, 706), (176, 706)], CUSH, 6)
    line(196, 618, 468, 618, 5, CUSH_D)
    # right cushion: EXPLODED — torn shell, flaps, stuffing bursting out
    opoly([(536, 596), (848, 596), (848, 706), (536, 706)], CUSH_D, 6)
    poly([(560, 610), (700, 610), (660, 690), (580, 690)], (120, 76, 34))
    poly([(700, 610), (830, 612), (812, 692), (660, 690)], (96, 58, 28))
    # torn fabric flaps
    opoly([(556, 606), (636, 548), (668, 620), (596, 646)], CUSH, 5)
    opoly([(828, 604), (884, 540), (856, 646), (792, 640)], CUSH, 5)
    opoly([(640, 700), (700, 756), (760, 700)], CUSH, 5)
    for x in range(580, 820, 34):                    # burst seams / stitches
        line(x, 600, x + 14, 622, 4, WHITE)
    fluff(668, 588, 88); fluff(796, 566, 84); fluff(736, 492, 62)
    fluff(852, 640, 52)

    # ---- fluff everywhere ----
    for cx, cy, r in ((210, 800, 74), (330, 852, 58), (806, 806, 82),
                      (700, 866, 56), (128, 888, 52), (916, 896, 58),
                      (452, 918, 50), (612, 928, 54), (262, 738, 44),
                      (884, 700, 40), (150, 640, 38)):
        fluff(cx, cy, r)
    for cx, cy, r in ((300, 420, 30), (724, 392, 34), (836, 472, 26),
                      (196, 500, 24), (640, 300, 22), (396, 286, 20)):
        fluff(cx, cy, r)                             # still airborne

    # ---- the dog: sitting proudly, centre stage ----
    ellipse(512, 924, 238, 40, (120, 40, 40))        # contact shadow
    # tail curling out, wagging with fluff stuck to it
    arc(690, 856, 120, 74, -30, 150, 44, GOLD_D)
    arc(690, 856, 120, 74, -30, 150, 30, GOLD)
    fluff(792, 792, 34)
    # haunches + hind paws
    rellipse(356, 806, 104, 128, 18, INK)
    rellipse(356, 806, 96, 120, 18, GOLD)
    rellipse(668, 806, 104, 128, -18, INK)
    rellipse(668, 806, 96, 120, -18, GOLD)
    oellipse(330, 918, 78, 34, GOLD_L)
    oellipse(694, 918, 78, 34, GOLD_L)
    for x in (300, 338, 664, 702):                   # toe lines
        line(x, 900, x, 932, 5, GOLD_D)
    # body, chest out, shoulders rounded
    opoly([(404, 548), (620, 548), (676, 880), (348, 880)], GOLD, 7)
    ellipse(404, 566, 52, 44, GOLD)
    ellipse(620, 566, 52, 44, GOLD)
    arc(404, 566, 52, 44, 90, 270, 6, INK)
    arc(620, 566, 52, 44, 270, 90, 6, INK)
    ellipse(512, 726, 128, 168, CREAM)               # chest bib
    for y in (648, 724, 800):                        # soft chest fur tufts
        poly([(470, y), (512, y + 30), (554, y), (512, y + 10)], GOLD_L)
    # front legs, planted like pillars of innocence
    for x0 in (420, 548):
        opoly([(x0 + 6, 700), (x0 + 50, 700), (x0 + 56, 906), (x0, 906)],
              GOLD, 6)
        oellipse(x0 + 28, 912, 46, 28, GOLD_L)
        line(x0 + 14, 896, x0 + 14, 924, 5, GOLD_D)
        line(x0 + 42, 896, x0 + 42, 924, 5, GOLD_D)
    fluff(512, 900, 44)                              # paw-deep in evidence

    # ears (long, silky, totally uninvolved)
    rellipse(352, 420, 66, 158, 14, INK)
    rellipse(352, 420, 58, 150, 14, GOLD_D)
    rellipse(672, 420, 66, 158, -14, INK)
    rellipse(672, 420, 58, 150, -14, GOLD_D)
    for x, a in ((338, 14), (686, -14)):
        rellipse(x, 452, 30, 104, a, (172, 106, 40))
    # head held high
    oellipse(512, 408, 178, 162, GOLD, 7)
    ellipse(512, 318, 150, 74, GOLD_L)               # forehead sheen
    poly([(462, 262), (512, 214), (538, 268), (574, 226), (580, 286),
          (512, 258), (448, 290)], GOLD)             # head tuft
    # muzzle
    oellipse(512, 486, 104, 76, CREAM, 6)
    oellipse(512, 448, 44, 32, NOSE, 4)
    ellipse(496, 436, 15, 10, (120, 100, 100))        # nose shine
    line(512, 478, 512, 508, 6, INK)
    arc(478, 500, 36, 26, 20, 160, 7, INK)           # smug little smile
    arc(548, 500, 36, 26, 20, 160, 7, INK)
    # a scrap of cushion fabric stuck in the teeth
    opoly([(548, 528), (606, 512), (622, 560), (570, 574)], SOFA_L, 4)
    line(560, 534, 606, 528, 3, WHITE)
    # cheeks
    ellipse(392, 486, 34, 22, PINK)
    ellipse(632, 486, 34, 22, PINK)
    # eyes: huge, shining, looking ANYWHERE but at the cushion
    for cx in (430, 594):
        oellipse(cx, 392, 44, 50, WHITE, 6)
        ellipse(cx - 16, 378, 21, 25, (64, 38, 24))  # pupils up-left
        ellipse(cx - 23, 368, 8, 10, WHITE)
        ellipse(cx - 8, 390, 4, 5, WHITE)
    arc(430, 322, 52, 30, 195, 340, 11, GOLD_D)      # raised innocent brows
    arc(594, 322, 52, 30, 200, 345, 11, GOLD_D)
    # fluff wig on top + one puff on the nose
    fluff(452, 248, 52); fluff(566, 238, 44)
    fluff(512, 428, 20)
    # tilted halo, because of course
    arc(512, 168, 96, 30, 0, 360, 13, (250, 198, 64))
    arc(512, 168, 96, 30, 0, 360, 5, (255, 228, 140))

    # the gutted cushion shell, dragged onto the rug as Exhibit A
    opoly([(726, 880), (902, 848), (928, 928), (756, 956)], CUSH, 6)
    poly([(762, 886), (868, 868), (886, 916), (788, 930)], (120, 76, 34))
    opoly([(884, 852), (946, 806), (928, 886)], CUSH_D, 5)
    for x in range(748, 900, 30):
        line(x, 878 - (x - 748) // 8, x + 12, 892 - (x - 748) // 8, 4, WHITE)
    fluff(828, 884, 46)
    # foreground puffs framing the scene
    fluff(96, 970, 66); fluff(512, 986, 56)


def png_bytes():
    draw()
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        for x in range(1024):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            for ch in range(3):
                raw.append((fb[i0 + ch] + fb[i0 + 3 + ch] +
                            fb[i1 + ch] + fb[i1 + 3 + ch] + 2) // 4)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes())
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
