#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

A wordless sight gag drawn from scratch with the Python standard library
only (no Pillow in the grader is assumed): a proud guard dog in a cap and
badge holds the loot sack open while a tiny raccoon on the kitchen counter
stuffs its cheeks and drops cookies in. Writes a 1024x1024 PNG, well under
the 1 MiB gate, to /output/entry.png (falling back to ./output/entry.png).
No text, letters, labels or speech bubbles anywhere in the picture.
"""

import math
import os
import struct
import zlib

W = H = 1024
INK = (58, 36, 24)          # warm dark-brown outline
WALL = (247, 231, 199)
WALL_D = (238, 214, 171)
TILE = (168, 216, 205)
TILE_D = (140, 196, 185)
FLOOR = (196, 132, 84)
FLOOR_D = (171, 110, 66)
COUNTER_TOP = (146, 92, 55)
CABINET = (64, 140, 138)
CABINET_D = (48, 116, 115)
DOG = (232, 168, 84)
DOG_D = (198, 132, 60)
CREAM = (255, 240, 214)
EAR = (146, 88, 48)
NAVY = (38, 62, 112)
NAVY_D = (28, 46, 86)
GOLD = (250, 197, 66)
RED = (214, 64, 64)
PINK = (244, 130, 150)
TONGUE = (238, 110, 130)
GREY = (138, 146, 158)
GREY_D = (92, 100, 114)
GREY_L = (205, 212, 220)
COOKIE = (216, 156, 92)
COOKIE_D = (172, 114, 58)
CHOCO = (92, 54, 32)
CHEESE = (250, 205, 80)
WHITE = (255, 252, 245)
BLACK = (35, 28, 24)
SACK = (178, 138, 92)
SACK_D = (146, 108, 66)
GLASS = (196, 228, 232)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))

    def span(self, y, x0, x1, col):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(x0)); x1 = min(self.w - 1, int(x1))
        if x1 < x0:
            return
        i = (y * self.w + x0) * 3
        self.buf[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, col):
        for y in range(int(y0), int(y1) + 1):
            self.span(y, x0, x1, col)

    def ellipse(self, cx, cy, rx, ry, col, rot=0.0):
        if rot == 0.0:
            for y in range(int(cy - ry), int(cy + ry) + 1):
                t = (y - cy) / ry
                if abs(t) > 1:
                    continue
                dx = rx * math.sqrt(1 - t * t)
                self.span(y, cx - dx, cx + dx, col)
            return
        c, s = math.cos(rot), math.sin(rot)
        ext = math.hypot(rx, ry)
        for y in range(int(cy - ext), int(cy + ext) + 1):
            for x in range(int(cx - ext), int(cx + ext) + 1):
                px, py = x - cx, y - cy
                u = (px * c + py * s) / rx
                v = (-px * s + py * c) / ry
                if u * u + v * v <= 1.0:
                    self.span(y, x, x, col)

    def circle(self, cx, cy, r, col):
        self.ellipse(cx, cy, r, r, col)

    def poly(self, pts, col):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(y, nodes[i], nodes[i + 1], col)

    def line(self, x1, y1, x2, y2, w, col):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, col)

    def arc(self, cx, cy, r, a0, a1, w, col):
        steps = max(8, int(abs(a1 - a0) * r / 3))
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            self.circle(cx + r * math.cos(a), cy + r * math.sin(a), w / 2, col)

    def outlined_ellipse(self, cx, cy, rx, ry, col, rot=0.0, ow=7):
        self.ellipse(cx, cy, rx + ow, ry + ow, INK, rot)
        self.ellipse(cx, cy, rx, ry, col, rot)

    def outlined_poly(self, pts, col, ow=7):
        # stroke every edge thickly in ink, then fill
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            self.line(x1, y1, x2, y2, ow * 2, INK)
        self.poly(pts, col)

    def star(self, cx, cy, r, col):
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        self.poly(pts, col)


def cookie(c, cx, cy, r, bite=False, bite_bg=TILE):
    c.outlined_ellipse(cx, cy, r, r * 0.92, COOKIE, ow=5)
    for dx, dy, dr in [(-0.4, -0.3, 0.16), (0.35, -0.45, 0.14), (0.1, 0.05, 0.18),
                       (-0.45, 0.4, 0.14), (0.5, 0.35, 0.16), (-0.05, -0.65, 0.12)]:
        c.circle(cx + dx * r, cy + dy * r, dr * r, CHOCO)
    if bite:  # a bite out of the top-right edge, painted in the backdrop
        c.circle(cx + r * 1.02, cy - r * 0.62, r * 0.34, bite_bg)


def draw():
    c = Canvas(W, H, WALL)

    # ---- room: wall, tiled backsplash, floor --------------------------
    c.rect(0, 0, W - 1, 700, WALL)
    for x in range(0, W, 128):                     # soft wall stripes
        c.rect(x, 0, x + 62, 700, WALL_D)
    c.rect(520, 120, W - 1, 545, TILE)             # backsplash behind counter
    for x in range(520, W, 84):
        c.rect(x, 120, x + 4, 545, TILE_D)
    for y in range(120, 545, 84):
        c.rect(520, y, W - 1, y + 4, TILE_D)
    c.rect(0, 700, W - 1, H - 1, FLOOR)
    for y in (760, 830, 905, 975):
        c.rect(0, y, W - 1, y + 6, FLOOR_D)
    for x, y in [(120, 760), (420, 830), (760, 760), (240, 905), (640, 905), (900, 830)]:
        c.rect(x, y, x + 6, y + 70, FLOOR_D)

    # round night window, top-left: the raid happens after dark
    c.outlined_ellipse(150, 150, 104, 104, (30, 48, 88), ow=10)
    c.circle(185, 118, 34, (250, 232, 170))        # moon
    c.circle(168, 108, 30, (30, 48, 88))
    for sx, sy in [(92, 96), (120, 190), (215, 205), (80, 160)]:
        c.star(sx, sy, 11, WHITE)
    c.line(150, 48, 150, 252, 10, INK)
    c.line(48, 150, 252, 150, 10, INK)

    # ---- kitchen counter (right) --------------------------------------
    c.rect(548, 585, W - 1, 940, CABINET)
    c.rect(548, 585, W - 1, 600, CABINET_D)
    for x0 in (580, 760):                          # cabinet doors
        c.rect(x0, 625, x0 + 150, 900, CABINET_D)
        c.rect(x0 + 10, 635, x0 + 140, 890, CABINET)
    c.line(655, 690, 655, 760, 13, GOLD)           # handles
    c.line(835, 690, 835, 760, 13, GOLD)
    c.rect(528, 540, W - 1, 588, COUNTER_TOP)      # worktop slab
    c.rect(528, 540, W - 1, 554, (172, 116, 72))
    c.line(528, 588, W - 1, 588, 7, INK)

    # (the snack pile itself is drawn later, in front of the raccoon's
    # tail, so nothing on the counter is hidden behind the characters)

    # ---- the guard dog (big, left/centre) ------------------------------
    # wagging tail, raised high, with motion arcs around its tip
    for r, a0, a1 in [(86, 3.4, 4.6), (122, 3.5, 4.5)]:
        c.arc(96, 640, r, a0, a1, 9, DOG_D)
    c.line(205, 800, 96, 640, 58, INK)
    c.line(205, 800, 96, 640, 44, DOG)
    c.circle(96, 640, 30, CREAM)

    # hind feet
    c.outlined_ellipse(268, 945, 88, 38, DOG, ow=7)
    c.outlined_ellipse(478, 945, 88, 38, DOG, ow=7)
    for fx in (238, 282, 448, 492):
        c.line(fx, 922, fx, 952, 7, INK)

    # body + belly
    c.outlined_ellipse(372, 712, 208, 238, DOG, ow=8)
    c.ellipse(372, 752, 132, 168, CREAM)
    c.circle(300, 640, 34, DOG_D)                  # a friendly spot

    # right arm reaching out, holding the loot sack open (drawn later)
    c.line(520, 650, 618, 588, 76, INK)
    c.line(520, 650, 618, 588, 60, DOG)

    # head
    c.outlined_ellipse(196, 392, 62, 128, EAR, rot=0.28, ow=8)   # ears
    c.outlined_ellipse(512, 392, 62, 128, EAR, rot=-0.28, ow=8)
    c.outlined_ellipse(354, 372, 172, 162, DOG, ow=8)
    c.ellipse(354, 300, 120, 78, DOG)              # forehead sheen patch
    # muzzle, huge grin, tongue lolling
    c.outlined_ellipse(354, 452, 104, 76, CREAM, ow=6)
    c.ellipse(354, 490, 58, 38, (122, 52, 48))     # open grin
    c.rect(312, 456, 396, 476, WHITE)              # teeth
    for tx in (340, 368):
        c.line(tx, 458, tx, 474, 5, INK)
    c.outlined_ellipse(386, 530, 29, 44, TONGUE, rot=-0.25, ow=5)
    c.line(392, 500, 402, 556, 6, (205, 80, 100))
    c.outlined_ellipse(354, 418, 42, 30, BLACK, ow=4)            # nose
    c.ellipse(340, 408, 14, 9, WHITE)
    # beaming eyes, brows up, glancing proudly toward the thief
    for ex in (282, 426):
        c.outlined_ellipse(ex, 340, 30, 38, WHITE, ow=5)
        c.circle(ex + 9, 342, 16, BLACK)
        c.circle(ex + 15, 334, 6, WHITE)
    c.arc(282, 292, 40, 3.5, 5.9, 11, INK)         # raised brows
    c.arc(426, 292, 40, 3.5, 5.9, 11, INK)
    c.circle(232, 438, 26, PINK)                   # blush
    c.circle(476, 438, 26, PINK)

    # guard cap, tilted, with a gold badge
    c.outlined_ellipse(354, 232, 150, 74, NAVY, rot=-0.10, ow=8)
    c.ellipse(354, 262, 152, 40, NAVY_D)
    c.outlined_ellipse(478, 272, 78, 22, NAVY_D, rot=0.18, ow=6)  # brim
    c.circle(354, 222, 34, GOLD)
    c.star(354, 222, 26, NAVY)
    # red collar + star tag: unmistakably the guard on duty
    c.arc(354, 520, 128, 0.35, 2.79, 34, RED)
    c.circle(354, 652, 30, GOLD)
    c.star(354, 652, 22, NAVY)

    # left arm raised in a proud thumbs-up, drawn over the ear so the
    # thumb reads clearly against the wall
    c.line(228, 648, 112, 528, 76, INK)
    c.line(228, 648, 112, 528, 60, DOG)
    c.outlined_ellipse(104, 496, 44, 50, DOG, ow=7)           # paw
    c.outlined_ellipse(140, 430, 20, 40, DOG, rot=0.30, ow=6)  # thumb up
    for tx in (82, 104, 126):
        c.line(tx, 468, tx, 498, 6, INK)

    # ---- loot sack the dog holds open at the counter edge --------------
    c.outlined_poly([(566, 452), (700, 452), (726, 590), (690, 652),
                     (578, 652), (540, 590)], SACK, ow=7)
    c.outlined_ellipse(633, 452, 72, 24, SACK_D, ow=6)           # open mouth
    cookie(c, 600, 438, 34)
    cookie(c, 662, 432, 36)
    c.outlined_poly([(618, 452), (668, 452), (658, 408), (628, 408)], CHEESE, ow=4)
    c.line(566, 540, 706, 540, 8, SACK_D)          # sack stitching
    # the dog's paw cupped proudly under the sack
    c.outlined_ellipse(624, 650, 52, 34, DOG, ow=7)
    for tx in (600, 626, 650):
        c.line(tx, 632, tx, 656, 6, INK)

    # cookie mid-drop from raccoon paw to sack, with motion dots
    cookie(c, 700, 352, 29)
    for dx, dy in [(682, 300), (714, 316), (676, 392)]:
        c.circle(dx, dy, 7, COOKIE_D)

    # ---- the tiny raccoon thief on the counter -------------------------
    # big striped tail curling up behind in a curve, not a straight bat:
    # thick segments along an arc, dark bands across it, pale tip
    tail_pts = [(868, 512), (930, 492), (968, 438), (972, 378), (946, 330)]
    for (x1, y1), (x2, y2) in zip(tail_pts, tail_pts[1:]):
        c.line(x1, y1, x2, y2, 72, INK)
    for (x1, y1), (x2, y2) in zip(tail_pts, tail_pts[1:]):
        c.line(x1, y1, x2, y2, 56, GREY)
    for tx, ty, dx, dy in [(936, 478, 8, 30), (966, 420, 26, 16), (966, 362, 28, 4)]:
        c.line(tx - dx, ty - dy, tx + dx, ty + dy, 19, GREY_D)
    c.circle(946, 330, 30, GREY_L)
    # body + feet
    c.outlined_ellipse(806, 478, 74, 66, GREY, ow=7)
    c.ellipse(806, 500, 44, 40, GREY_L)
    c.outlined_ellipse(764, 540, 34, 15, GREY_D, ow=5)
    c.outlined_ellipse(852, 540, 34, 15, GREY_D, ow=5)
    # arm stretched out dropping the cookie; other arm hoisting a giant
    # bitten cookie overhead like a trophy, clear of the tail and jar
    c.line(748, 462, 714, 392, 34, INK)
    c.line(748, 462, 714, 392, 24, GREY)
    c.circle(710, 386, 17, GREY_D)
    cookie(c, 908, 248, 60, bite=True)             # the prize, bigger than its head
    c.line(856, 448, 884, 316, 34, INK)
    c.line(856, 448, 884, 316, 24, GREY)
    c.circle(886, 308, 17, GREY_D)
    # head with bandit mask and stuffed cheeks
    c.outlined_poly([(748, 356), (726, 296), (782, 322)], GREY, ow=6)   # ears
    c.outlined_poly([(862, 356), (884, 296), (828, 322)], GREY, ow=6)
    c.poly([(750, 344), (740, 314), (772, 330)], PINK)
    c.poly([(860, 344), (870, 314), (838, 330)], PINK)
    c.outlined_ellipse(805, 392, 78, 68, GREY, ow=7)
    c.outlined_ellipse(742, 428, 34, 30, GREY_L, ow=5)   # bulging cheeks
    c.outlined_ellipse(868, 428, 34, 30, GREY_L, ow=5)
    c.ellipse(805, 428, 40, 32, GREY_L)            # muzzle
    c.poly([(724, 378), (886, 378), (872, 414), (738, 414)], GREY_D)  # mask
    c.circle(770, 396, 15, WHITE)                  # one wide delighted eye
    c.circle(770, 398, 8, BLACK)
    c.circle(773, 393, 3, WHITE)
    c.arc(840, 396, 15, 3.3, 6.1, 8, WHITE)        # one smug wink
    c.outlined_ellipse(805, 420, 15, 11, BLACK, ow=3)     # nose
    c.arc(805, 428, 26, 0.4, 2.7, 8, INK)          # smug grin
    cookie(c, 742, 452, 20)                        # cookie poking from cheek
    # hoisting arm redrawn over ear and tail so the paw visibly grips
    # the giant cookie instead of it floating behind the thief
    c.line(862, 456, 892, 322, 34, INK)
    c.line(862, 456, 892, 322, 24, GREY)
    c.circle(894, 314, 18, GREY_D)
    # the counter's remaining snack pile, in front of the tail: a cookie
    # stack and a cupcake the thief has not got to yet
    cookie(c, 948, 522, 30)
    cookie(c, 948, 494, 30)
    c.outlined_poly([(902, 540), (946, 540), (938, 506), (910, 506)], RED, ow=4)
    c.outlined_ellipse(924, 502, 25, 18, PINK, ow=4)
    c.circle(924, 480, 10, RED)                    # cherry
    # proud sparkles around the dog's badge and the loot sack
    for sx, sy, sr in [(512, 330, 20), (176, 292, 16), (560, 700, 15)]:
        c.star(sx, sy, sr, GOLD)

    # crumbs and a dropped cookie on the floor: the trail of the crime
    cookie(c, 470, 968, 34)
    for cx, cy, r in [(540, 930, 8), (590, 962, 6), (640, 920, 7),
                      (700, 955, 6), (420, 918, 6), (760, 930, 8)]:
        c.circle(cx, cy, r, COOKIE_D)
    # overturned guard-dog bowl, abandoned for the heist
    c.outlined_poly([(96, 962), (216, 962), (196, 918), (116, 918)], RED, ow=6)
    c.ellipse(156, 962, 60, 12, (170, 44, 44))

    return c


def write_png(c, path):
    raw = b"".join(b"\x00" + bytes(c.buf[y * c.w * 3:(y + 1) * c.w * 3])
                   for y in range(c.h))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    assert (c.w, c.h) == (1024, 1024), "gate: exactly 1024x1024"
    assert len(png) <= 1_048_576, "gate: at most 1 MiB"
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    out = "/output/entry.png" if os.path.isdir("/output") else "./output/entry.png"
    size = write_png(draw(), out)
    print(f"wrote {out} ({size} bytes, 1024x1024)")


if __name__ == "__main__":
    main()
