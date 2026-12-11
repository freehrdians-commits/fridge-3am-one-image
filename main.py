#!/usr/bin/env python3
"""The Fridge at 3 A.M. -- one PNG, stdlib only.

Secret night life: when the door shuts, the fridge becomes a disco.
A tomato DJs from the top shelf while a cheese wedge, a milk carton
and a pickle dance under a meatball mirror-ball. Big silhouettes and
hard contrast so the joke lands at thumbnail size.
Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png), 1024x1024.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def blend(x, y, col, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            px[i], px[i + 1], px[i + 2] = col
        else:
            px[i] = int(px[i] * (1 - a) + col[0] * a)
            px[i + 1] = int(px[i + 1] * (1 - a) + col[1] * a)
            px[i + 2] = int(px[i + 2] * (1 - a) + col[2] * a)


def rect(x0, y0, x1, y1, col, a=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, col, a)


def rrect(x0, y0, x1, y1, r, col, a=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            cx = min(max(x, x0 + r), x1 - r)
            cy = min(max(y, y0 + r), y1 - r)
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                blend(x, y, col, a)


def ellipse(cx, cy, rx, ry, col, a=1.0, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    ext = int(math.hypot(rx, ry)) + 2
    for y in range(cy - ext, cy + ext):
        for x in range(cx - ext, cx + ext):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                blend(x, y, col, a)


def circle(cx, cy, r, col, a=1.0):
    ellipse(cx, cy, r, r, col, a)


def ring(cx, cy, r, thick, col, a=1.0):
    for y in range(cy - r - 2, cy + r + 3):
        for x in range(cx - r - 2, cx + r + 3):
            d = math.hypot(x - cx, y - cy)
            if r - thick <= d <= r:
                blend(x, y, col, a)


def poly(pts, col, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                blend(x, y, col, a)


def line(x0, y0, x1, y1, thick, col, a=1.0):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    for s in range(steps + 1):
        t = s / steps
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
               max(1, thick // 2), col, a)


def arc(cx, cy, r, a0, a1, thick, col):
    steps = 90
    prev = None
    for s in range(steps + 1):
        t = a0 + (a1 - a0) * s / steps
        p = (int(cx + r * math.cos(t)), int(cy + r * math.sin(t)))
        if prev:
            line(prev[0], prev[1], p[0], p[1], thick, col)
        prev = p


# palette
INK = (18, 16, 38)
NAVY = (13, 18, 52)
NAVY2 = (24, 30, 82)
GLOW = (255, 240, 190)
FRIDGE = (214, 226, 238)
FRIDGE_D = (150, 172, 196)
INSIDE = (38, 74, 110)
INSIDE2 = (22, 44, 82)
SHELF = (190, 220, 240)
YELLOW = (255, 196, 38)
YELLOW_D = (238, 154, 20)
CREAM = (255, 248, 230)
RED = (232, 48, 56)
RED_D = (176, 28, 40)
GREEN = (64, 184, 84)
GREEN_D = (34, 128, 58)
PINK = (255, 110, 170)
CYAN = (70, 220, 235)
PURPLE = (150, 90, 230)
WHITE = (255, 255, 255)
BLACK = (22, 20, 34)


def face(cx, cy, eye_dx=34, eye_r=9, mouth_r=30, col=BLACK):
    circle(cx - eye_dx, cy, eye_r, col)
    circle(cx + eye_dx, cy, eye_r, col)
    circle(cx - eye_dx + 3, cy - 3, 3, WHITE)
    circle(cx + eye_dx + 3, cy - 3, 3, WHITE)
    arc(cx, cy + 8, mouth_r, math.radians(25), math.radians(155), 9, col)


def shades(cx, cy, w=118):
    rrect(cx - w // 2, cy - 20, cx - 6, cy + 22, 14, BLACK)
    rrect(cx + 6, cy - 20, cx + w // 2, cy + 22, 14, BLACK)
    rect(cx - 8, cy - 12, cx + 8, cy - 2, BLACK)
    line(cx - w // 2 + 14, cy + 12, cx - 30, cy - 14, 7, (90, 100, 130))
    line(cx + 24, cy + 12, cx + w // 2 - 16, cy - 14, 7, (90, 100, 130))


def note(x, y, col, s=1.0):
    ellipse(x, y, int(17 * s), int(13 * s), col, rot=-0.4)
    rect(x + int(13 * s), y - int(62 * s), x + int(20 * s), y, col)
    poly([(x + int(13 * s), y - int(62 * s)),
          (x + int(46 * s), y - int(48 * s)),
          (x + int(46 * s), y - int(28 * s)),
          (x + int(20 * s), y - int(42 * s))], col)


def draw():
    # dark kitchen, vignette glow behind fridge
    for y in range(H):
        t = y / H
        col = tuple(int(NAVY[i] * (1 - t) + (6, 8, 30)[i] * t) for i in range(3))
        rect(0, y, W, y + 1, col)
    ellipse(512, 500, 470, 500, (70, 90, 170), a=0.22)
    # floor
    rect(0, 938, W, H, (10, 12, 34))
    ellipse(512, 960, 380, 42, GLOW, a=0.20)
    # wall clock showing 3:00, top right
    circle(902, 108, 66, CREAM)
    ring(902, 108, 66, 10, INK)
    for k in range(12):
        a = k * math.pi / 6
        line(int(902 + 48 * math.cos(a)), int(108 + 48 * math.sin(a)),
             int(902 + 56 * math.cos(a)), int(108 + 56 * math.sin(a)), 6, INK)
    line(902, 108, 902, 66, 11, INK)          # minute hand up
    line(902, 108, 938, 108, 13, RED)         # hour hand at 3
    circle(902, 108, 9, INK)
    # crescent moon window, top left
    rrect(38, 42, 168, 188, 16, (30, 44, 104))
    rrect(38, 42, 168, 188, 16, INK, a=0.0)
    circle(112, 108, 40, (255, 232, 150))
    circle(132, 96, 36, (30, 44, 104))
    for sx, sy in ((62, 66), (148, 156), (66, 160)):
        circle(sx, sy, 4, WHITE)

    # fridge body
    rrect(196, 52, 828, 956, 42, FRIDGE_D)
    rrect(208, 64, 816, 944, 36, FRIDGE)
    # interior
    rrect(238, 94, 786, 914, 26, INSIDE2)
    for y in range(94, 914):
        t = (y - 94) / 820
        col = tuple(int(INSIDE[i] * (1 - t) + INSIDE2[i] * t) for i in range(3))
        rect(246, y, 778, y + 1, col)
    ellipse(512, 280, 280, 220, GLOW, a=0.10)

    # disco light beams (behind dancers)
    poly([(512, 166), (268, 760), (430, 760)], PINK, a=0.22)
    poly([(512, 166), (594, 760), (756, 760)], CYAN, a=0.22)
    poly([(512, 166), (440, 780), (584, 780)], YELLOW, a=0.20)

    # shelves
    rect(246, 452, 778, 466, SHELF)
    rect(246, 466, 778, 474, (120, 160, 190))
    rect(246, 800, 778, 816, SHELF)
    rect(246, 816, 778, 824, (120, 160, 190))
    # dance-floor tiles on lower shelf
    for i in range(6):
        col = (PINK, CYAN, YELLOW, PURPLE, GREEN, PINK)[i]
        rect(252 + i * 87, 758, 252 + (i + 1) * 87 - 4, 800, col, a=0.55)

    # --- DJ tomato on top shelf ---
    # speakers
    for sx in (282, 688):
        rrect(sx, 330, sx + 66, 452, 10, (36, 34, 66))
        circle(sx + 33, 372, 20, (90, 90, 130))
        circle(sx + 33, 372, 9, CYAN)
        circle(sx + 33, 420, 13, (90, 90, 130))
    # tomato
    circle(512, 330, 92, RED)
    ellipse(478, 292, 34, 22, (255, 140, 140), a=0.8, rot=-0.5)
    poly([(512, 238), (478, 268), (546, 268)], GREEN_D)
    ellipse(512, 250, 44, 16, GREEN)
    # headphones
    arc(512, 330, 100, math.radians(180), math.radians(360), 16, BLACK)
    rrect(398, 306, 436, 366, 14, BLACK)
    rrect(588, 306, 626, 366, 14, BLACK)
    rrect(404, 318, 430, 354, 10, PINK)
    rrect(594, 318, 620, 354, 10, PINK)
    shades(512, 322, 130)
    arc(512, 344, 36, math.radians(25), math.radians(155), 10, BLACK)
    circle(452, 362, 14, PINK, a=0.75)
    circle(572, 362, 14, PINK, a=0.75)
    # turntable booth
    rrect(396, 408, 628, 456, 12, (36, 34, 66))
    ellipse(458, 424, 44, 15, BLACK)
    ellipse(458, 424, 16, 6, PINK)
    ellipse(566, 424, 44, 15, BLACK)
    ellipse(566, 424, 16, 6, CYAN)
    # tomato arm raised
    line(428, 372, 366, 300, 22, RED_D)
    circle(362, 294, 17, RED)

    # --- meatball mirror ball ---
    line(512, 94, 512, 118, 6, (180, 200, 220))
    circle(512, 166, 50, (206, 218, 232))
    for dy in (-32, -11, 11, 32):
        wdt = int(math.sqrt(max(0, 50 ** 2 - dy ** 2)))
        line(512 - wdt, 166 + dy, 512 + wdt, 166 + dy, 4, (130, 150, 180))
    for dx in (-32, -11, 11, 32):
        hgt = int(math.sqrt(max(0, 50 ** 2 - dx ** 2)))
        line(512 + dx, 166 - hgt, 512 + dx, 166 + hgt, 4, (130, 150, 180))
    for sx, sy, col in ((482, 140, PINK), (538, 154, CYAN),
                        (500, 192, YELLOW), (546, 194, WHITE)):
        circle(sx, sy, 9, col)

    # music notes
    note(318, 250, PINK, 0.95)
    note(676, 238, CYAN, 0.95)
    note(624, 560, YELLOW, 0.8)
    note(356, 548, CYAN, 0.8)

    # --- dancers ---
    # milk carton (left), arms up
    line(348, 640, 288, 556, 20, (190, 200, 220))
    line(424, 640, 478, 552, 20, (190, 200, 220))
    circle(286, 550, 15, CREAM)
    circle(480, 546, 15, CREAM)
    poly([(336, 566), (386, 516), (436, 566)], (120, 180, 240))   # carton top
    rect(336, 566, 436, 772, CREAM)
    rect(336, 566, 436, 606, (120, 180, 240))
    rect(336, 706, 436, 772, (120, 180, 240))
    face(386, 636, eye_dx=24, eye_r=8, mouth_r=22)
    circle(348, 664, 11, PINK, a=0.8)
    circle(424, 664, 11, PINK, a=0.8)
    # milk legs / shoes
    line(364, 772, 352, 806, 18, BLACK)
    line(408, 772, 424, 806, 18, BLACK)
    ellipse(346, 810, 24, 11, RED)
    ellipse(432, 810, 24, 11, RED)

    # cheese wedge (centre, biggest), one arm up one out
    line(560, 636, 646, 540, 22, YELLOW_D)
    circle(652, 534, 17, YELLOW)
    line(452, 664, 404, 706, 22, YELLOW_D)
    poly([(512, 520), (640, 768), (384, 768)], YELLOW)
    poly([(512, 520), (640, 768), (560, 768)], YELLOW_D, a=0.55)
    for hx, hy, hr in ((512, 640, 26), (452, 716, 19), (566, 718, 22),
                       (512, 560, 13)):
        circle(hx, hy, hr, (240, 170, 30))
        circle(hx - 4, hy - 4, hr - 7, (255, 214, 90))
    shades(512, 612, 124)
    arc(512, 632, 34, math.radians(20), math.radians(160), 11, BLACK)
    circle(448, 652, 15, PINK, a=0.8)
    circle(576, 652, 15, PINK, a=0.8)
    line(478, 768, 466, 804, 19, BLACK)
    line(546, 768, 562, 804, 19, BLACK)
    ellipse(458, 808, 26, 12, PURPLE)
    ellipse(572, 808, 26, 12, PURPLE)

    # pickle (right), tilted, arms up
    line(700, 636, 640, 548, 20, GREEN_D)
    line(748, 630, 782, 548, 20, GREEN_D)
    circle(638, 542, 15, GREEN)
    circle(784, 542, 15, GREEN)
    ellipse(716, 656, 58, 124, GREEN, rot=0.16)
    ellipse(700, 656, 30, 104, (110, 214, 120), rot=0.16)
    for bx, by in ((690, 576), (738, 606), (684, 700), (740, 726), (712, 756)):
        circle(bx, by, 7, GREEN_D)
    face(716, 624, eye_dx=26, eye_r=8, mouth_r=24)
    circle(672, 656, 13, PINK, a=0.8)
    circle(760, 656, 13, PINK, a=0.8)
    line(694, 776, 684, 806, 18, BLACK)
    line(738, 776, 752, 806, 18, BLACK)
    ellipse(676, 810, 24, 11, CYAN)
    ellipse(762, 810, 24, 11, CYAN)

    # sleepy egg in egg-cup at bottom shelf, party hat, confetti
    for cx_, cy_, col in ((300, 500, PINK), (430, 496, YELLOW),
                           (600, 500, CYAN), (724, 496, PINK),
                           (512, 492, GREEN), (350, 730, CYAN),
                           (664, 742, YELLOW)):
        rect(cx_ - 9, cy_ - 4, cx_ + 9, cy_ + 4, col)
    ellipse(512, 876, 50, 38, CREAM)
    poly([(512, 824), (488, 856), (536, 856)], PINK)
    circle(512, 822, 10, YELLOW)
    arc(488, 866, 12, math.radians(15), math.radians(165), 6, BLACK)
    arc(536, 866, 12, math.radians(15), math.radians(165), 6, BLACK)
    arc(512, 880, 14, math.radians(25), math.radians(155), 6, BLACK)
    poly([(462, 884), (562, 884), (540, 914), (484, 914)], (120, 180, 240))
    # jars asleep either side
    for jx, col in ((330, RED), (650, PURPLE)):
        rrect(jx, 840, jx + 74, 914, 12, col)
        rect(jx - 4, 826, jx + 78, 844, (190, 200, 220))
        arc(jx + 22, 872, 10, math.radians(15), math.radians(165), 6, BLACK)
        arc(jx + 52, 872, 10, math.radians(15), math.radians(165), 6, BLACK)

    # fridge door edge + handle, light spilling out
    rect(786, 94, 800, 914, FRIDGE_D)
    rrect(790, 400, 806, 580, 8, (120, 145, 175))
    poly([(800, 200), (980, 330), (980, 820), (800, 900)], GLOW, a=0.10)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
