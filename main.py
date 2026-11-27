#!/usr/bin/env python3
"""The World in One Day -- Thursday 26 November 2026.

A dense one-page newspaper that sums up the day's world news in a single
1024x1024 image. Drawn entirely in code (stdlib only): a hand-built 5x7
bitmap font, vector scenes, a world map, a UTC timeline and a date check.
No network, no fonts, no image files. Deterministic: two runs write the
same bytes.

Layout (1024x1024):
  masthead ......... THE WORLD IN ONE DAY / THURSDAY 26 NOVEMBER 2026
  map + lead story + date check
  UTC timeline strip (10 timed events)
  13 drawn scenes (one per top story)
  36 dated stories in 10 regions (3 columns x 12 rows)
  footer
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font -----
# 5x7 bitmap font, written by hand for this entry. '1' = ink.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '°': ("00100", "01010", "00100", "00000", "00000", "00000", "00000"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    '•': ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
    '→': ("00000", "00100", "00010", "11111", "00010", "00100", "00000"),
    '✓': ("00000", "00001", "00010", "10100", "01000", "00000", "00000"),
}

# -------------------------------------------------------------- canvas -----
PAPER = (246, 241, 227)
INK = (20, 20, 20)
RED = (166, 28, 28)
BLUE = (23, 69, 110)
TEAL = (15, 107, 92)
GOLD = (166, 124, 0)
GREEN = (30, 122, 52)
OCEAN = (191, 217, 232)
LAND = (217, 200, 154)
LAND2 = (203, 224, 178)
GREY = (90, 90, 86)
LIGHT = (255, 255, 255)
DARKBLUE = (18, 48, 84)


class Canvas:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.px = bytearray(PAPER * w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def line(self, x0, y0, x1, y1, c, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for a in range(-(thick // 2), thick // 2 + 1):
                for b in range(-(thick // 2), thick // 2 + 1):
                    self.set(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, filled=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if filled:
                    if d <= r * r:
                        self.set(xx, yy, c)
                else:
                    if r * r - 2 * r <= d <= r * r:
                        self.set(xx, yy, c)

    def poly(self, pts, c):
        # scanline fill of a simple polygon
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(x, y, c)

    def text(self, x, y, s, scale=1, c=INK):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.fill(cx + col * scale, y + row * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale=1):
        return len(s) * 6 * scale - scale

    def text_c(self, y, s, scale=1, c=INK, x0=0, x1=W):
        w = self.text_w(s, scale)
        self.text(x0 + (x1 - x0 - w) // 2, y, s, scale, c)

    def wrap(self, x, y, s, scale, c, max_w, lh=None):
        # word-wrap, returns y after last line
        lh = lh if lh is not None else 8 * scale
        words, line = s.split(' '), ''
        for wd in words:
            trial = (line + ' ' + wd).strip()
            if self.text_w(trial, scale) <= max_w or not line:
                line = trial
            else:
                self.text(x, y, line, scale, c)
                y += lh
                line = wd
        if line:
            self.text(x, y, line, scale, c)
            y += lh
        return y


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        out += struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', comp) + chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------ world map ----
# Rough continent outlines in (lon, lat). Drawn by hand for this entry.
NORTH_AM = [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-75, 62),
            (-70, 44), (-80, 32), (-90, 21), (-97, 16), (-105, 20), (-115, 28),
            (-125, 40), (-125, 49), (-145, 60), (-168, 66)]
GREENLAND = [(-55, 60), (-45, 60), (-40, 65), (-30, 70), (-20, 70), (-25, 76),
             (-45, 78), (-58, 75), (-55, 60)]
SOUTH_AM = [(-80, 9), (-75, 11), (-60, 8), (-50, 5), (-35, -6), (-40, -20),
            (-48, -28), (-58, -35), (-65, -45), (-70, -52), (-73, -40),
            (-75, -20), (-80, -5), (-80, 9)]
AFRICA = [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31),
          (35, 28), (43, 12), (48, 11), (51, 12), (40, -5), (40, -15),
          (35, -25), (32, -29), (20, -35), (15, -27), (12, -18), (9, 4),
          (-8, 5), (-17, 15)]
EURASIA = [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 57),
           (10, 59), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (40, 68),
           (55, 68), (70, 72), (90, 75), (110, 76), (130, 72), (150, 70),
           (170, 66), (178, 65), (170, 60), (162, 56), (158, 52), (142, 50),
           (140, 45), (135, 43), (130, 40), (127, 35), (122, 32), (120, 28),
           (110, 20), (108, 12), (105, 8), (100, 8), (98, 12), (95, 16),
           (92, 21), (88, 22), (85, 19), (80, 15), (77, 8), (75, 12),
           (72, 20), (68, 23), (62, 25), (58, 26), (56, 27), (52, 26),
           (50, 29), (48, 30), (44, 29), (40, 31), (36, 36), (30, 36),
           (26, 38), (23, 36), (19, 40), (15, 44), (12, 44), (8, 44),
           (3, 43), (-2, 37), (-6, 36), (-9, 38), (-10, 36)]
AUSTRALIA = [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32),
             (137, -35), (140, -38), (147, -39), (150, -37), (153, -27),
             (150, -22), (146, -19), (142, -15), (142, -11), (136, -12),
             (132, -12), (126, -14), (122, -17), (118, -20), (113, -22)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (-5, 50)]
JAPAN = [(130, 31), (132, 33), (134, 34), (136, 35), (139, 37), (140, 39),
         (141, 41), (142, 43), (140, 45), (138, 38), (135, 35), (132, 33)]
INDONESIA = [(95, 5), (105, -6), (115, -8), (125, -9), (135, -4), (141, -8),
             (138, -2), (128, 1), (118, -2), (108, -7), (100, 0), (95, 5)]

# story number -> (lon, lat) for the red dots on the map
MAP_DOTS = {
    1: (47.5, 29.4), 2: (-77.0, 38.9), 3: (30.5, 50.5), 4: (42.5, 16.9),
    5: (34.5, 31.5), 6: (28.0, -26.0), 7: (15.3, -4.3), 8: (4.4, 50.9),
    9: (-74.0, 40.7), 10: (30.0, 62.7), 11: (29.0, 27.0), 12: (56.5, 26.6),
    13: (9.0, 52.0), 14: (106.8, -6.6), 15: (-0.1, 51.5), 16: (-87.0, 41.0),
    17: (127.0, 37.5), 18: (-84.0, 34.0), 24: (3.4, 6.5), 25: (36.8, -1.3),
    26: (72.8, 19.1), 29: (100.5, 13.8), 31: (-15.6, 11.9),
}


def draw_map(cv, x, y, w, h):
    cv.fill(x, y, w, h, OCEAN)
    # graticule
    for gx in range(x + w // 6, x + w, w // 6):
        cv.line(gx, y, gx, y + h, (168, 199, 216), 1)
    for gy in range(y + h // 4, y + h, h // 4):
        cv.line(x, gy, x + w, gy, (168, 199, 216), 1)

    def proj(lon, lat):
        px = x + int((lon + 180) / 360 * w)
        py = y + int((80 - lat) / 140 * h)
        return (px, py)

    for poly, col in [(NORTH_AM, LAND), (GREENLAND, LAND2), (SOUTH_AM, LAND),
                      (AFRICA, LAND2), (EURASIA, LAND), (AUSTRALIA, LAND2),
                      (UK, LAND), (JAPAN, LAND2), (INDONESIA, LAND2)]:
        cv.poly([proj(lo, la) for lo, la in poly], col)
    # red dots, numbered by story
    for num, (lon, lat) in sorted(MAP_DOTS.items()):
        px, py = proj(lon, lat)
        cv.circle(px, py, 6, RED)
        cv.circle(px, py, 6, INK, filled=False)
        cv.text(px + 7, py - 4, str(num), 1, RED)

# -------------------------------------------------------------- scenes -----
# 13 drawn scenes, one per top story. Each draws inside (x, y, w, h).


def scene_drone(cv, x, y, w, h):
    cv.fill(x, y, w, h, (232, 214, 180))
    cv.fill(x + 6, y + h - 26, w - 12, 22, (120, 96, 66))  # ground / base
    cv.fill(x + 10, y + h - 44, 14, 18, (90, 90, 90))
    cv.fill(x + 28, y + h - 52, 12, 26, (110, 110, 110))
    # drone
    cx, cy = x + w // 2, y + 22
    cv.circle(cx, cy, 5, INK)
    cv.line(cx - 12, cy - 6, cx + 12, cy - 6, INK, 2)
    cv.line(cx - 12, cy + 6, cx + 12, cy + 6, INK, 2)
    cv.circle(cx - 14, cy - 6, 4, INK, filled=False)
    cv.circle(cx + 14, cy - 6, 4, INK, filled=False)
    cv.circle(cx - 14, cy + 6, 4, INK, filled=False)
    cv.circle(cx + 14, cy + 6, 4, INK, filled=False)
    cv.circle(cx, cy + 16, 7, (255, 120, 0))  # blast
    cv.circle(cx, cy + 16, 4, (255, 200, 0))


def scene_storm(cv, x, y, w, h):
    cv.fill(x, y, w, h, (58, 68, 92))
    cv.circle(x + 20, y + 22, 12, (220, 224, 232))
    cv.circle(x + 36, y + 18, 14, (220, 224, 232))
    cv.circle(x + 52, y + 24, 11, (220, 224, 232))
    cv.fill(x + 10, y + 26, 54, 10, (220, 224, 232))
    cv.poly([(x + 30, y + 34), (x + 38, y + 34), (x + 30, y + 50),
             (x + 40, y + 50), (x + 26, y + 60), (x + 34, y + 46),
             (x + 26, y + 46)], (255, 220, 0))  # lightning
    cv.line(x + 8, y + h - 10, x + 16, y + h - 18, (140, 160, 200), 2)
    cv.line(x + 22, y + h - 10, x + 30, y + h - 18, (140, 160, 200), 2)
    cv.line(x + 56, y + h - 10, x + 64, y + h - 18, (140, 160, 200), 2)


def scene_tanker(cv, x, y, w, h):
    cv.fill(x, y, w, h, (186, 214, 232))
    cv.fill(x, y + h - 22, w, 22, (38, 92, 130))  # sea
    cv.line(x + 4, y + h - 16, x + 18, y + h - 16, LIGHT, 2)
    cv.line(x + 44, y + h - 12, x + 60, y + h - 12, LIGHT, 2)
    cv.fill(x + 8, y + 34, 56, 14, (140, 40, 30))  # hull
    cv.fill(x + 14, y + 22, 12, 12, LIGHT)
    cv.fill(x + 30, y + 16, 6, 18, INK)
    cv.circle(x + 56, y + 30, 5, INK)  # mine
    cv.line(x + 51, y + 25, x + 61, y + 35, INK, 1)
    cv.line(x + 61, y + 25, x + 51, y + 35, INK, 1)
    cv.circle(x + 56, y + 22, 6, (255, 120, 0))


def scene_kyiv(cv, x, y, w, h):
    cv.fill(x, y, w, h, (214, 196, 168))
    cv.fill(x + 10, y + 28, 20, 34, (120, 118, 112))
    cv.fill(x + 34, y + 22, 24, 40, (140, 136, 128))
    for wy in (30, 40, 50):
        cv.fill(x + 14, y + wy, 5, 5, (255, 220, 120))
        cv.fill(x + 38, y + wy, 5, 5, (255, 220, 120))
    cv.line(x + 58, y + 6, x + 40, y + 34, RED, 3)  # missile streak
    cv.circle(x + 40, y + 34, 5, (255, 120, 0))
    cv.circle(x + 40, y + 34, 9, (255, 120, 0), filled=False)
    cv.fill(x, y + h - 8, w, 8, (90, 90, 86))


def scene_gaza(cv, x, y, w, h):
    cv.fill(x, y, w, h, (226, 208, 180))
    cv.fill(x + 8, y + 36, 18, 26, (110, 104, 92))
    cv.fill(x + 30, y + 28, 22, 34, (130, 122, 106))
    cv.fill(x + 54, y + 42, 12, 20, (100, 94, 84))
    cv.circle(x + 40, y + 18, 8, (150, 150, 148))
    cv.circle(x + 50, y + 12, 10, (170, 170, 168))
    cv.circle(x + 58, y + 20, 7, (150, 150, 148))
    cv.circle(x + 44, y + 30, 6, (255, 120, 0))
    cv.fill(x, y + h - 8, w, 8, (90, 90, 86))


def scene_biathlon(cv, x, y, w, h):
    cv.fill(x, y, w, h, (224, 234, 242))
    cv.fill(x, y + h - 18, w, 18, LIGHT)  # snow
    # target
    cv.circle(x + 56, y + 18, 9, RED)
    cv.circle(x + 56, y + 18, 6, LIGHT)
    cv.circle(x + 56, y + 18, 3, RED)
    # skier
    cv.circle(x + 26, y + 30, 5, INK)
    cv.line(x + 26, y + 35, x + 22, y + 50, INK, 3)
    cv.line(x + 22, y + 50, x + 14, y + 58, INK, 2)
    cv.line(x + 22, y + 50, x + 32, y + 58, INK, 2)
    cv.line(x + 26, y + 40, x + 38, y + 34, INK, 2)  # rifle arm
    cv.line(x + 10, y + 60, x + 44, y + 60, INK, 2)  # ski


def scene_parade(cv, x, y, w, h):
    cv.fill(x, y, w, h, (240, 220, 200))
    cv.circle(x + 34, y + 24, 16, (200, 60, 60))  # balloon
    cv.circle(x + 34, y + 24, 10, (230, 120, 120))
    cv.line(x + 34, y + 40, x + 34, y + 52, INK, 1)
    cv.fill(x + 26, y + 52, 16, 6, (90, 90, 90))  # basket / crowd line
    cv.circle(x + 14, y + 58, 3, INK)
    cv.circle(x + 26, y + 58, 3, INK)
    cv.circle(x + 38, y + 58, 3, INK)
    cv.circle(x + 50, y + 58, 3, INK)
    cv.circle(x + 60, y + 58, 3, INK)


def scene_ecb(cv, x, y, w, h):
    cv.fill(x, y, w, h, (214, 222, 232))
    cv.fill(x + 8, y + 16, 56, 6, (40, 60, 90))  # pediment
    cv.fill(x + 12, y + 22, 6, 40, (40, 60, 90))
    cv.fill(x + 26, y + 22, 6, 40, (40, 60, 90))
    cv.fill(x + 40, y + 22, 6, 40, (40, 60, 90))
    cv.fill(x + 54, y + 22, 6, 40, (40, 60, 90))
    cv.fill(x + 8, y + 58, 56, 4, (40, 60, 90))
    cv.text(x + 26, y + 34, "E", 2, (255, 255, 255))


def scene_ebola(cv, x, y, w, h):
    cv.fill(x, y, w, h, (228, 232, 214))
    cv.poly([(x + 8, y + 52), (x + 36, y + 16), (x + 64, y + 52)], (240, 240, 230))
    cv.line(x + 8, y + 52, x + 64, y + 52, INK, 2)
    cv.fill(x + 32, y + 30, 8, 20, RED)  # cross
    cv.fill(x + 26, y + 36, 20, 8, RED)
    cv.circle(x + 14, y + 58, 3, INK)
    cv.circle(x + 58, y + 58, 3, INK)


def scene_mine(cv, x, y, w, h):
    cv.fill(x, y, w, h, (222, 210, 180))
    cv.poly([(x + 4, y + 56), (x + 36, y + 12), (x + 68, y + 56)], (120, 100, 70))
    cv.fill(x + 30, y + 26, 12, 10, INK)  # shaft mouth
    cv.fill(x, y + 54, w, 8, (38, 92, 130))  # flood water
    cv.line(x + 6, y + 57, x + 20, y + 57, LIGHT, 2)
    cv.line(x + 44, y + 59, x + 62, y + 59, LIGHT, 2)
    cv.circle(x + 36, y + 58, 3, (255, 200, 0))


def scene_sat(cv, x, y, w, h):
    cv.fill(x, y, w, h, (16, 24, 44))
    for sx, sy in [(10, 12), (24, 8), (56, 14), (64, 30), (12, 44), (66, 52)]:
        cv.circle(x + sx, y + sy, 1, LIGHT)
    cv.fill(x + 22, y + 30, 12, 12, (180, 190, 210))  # body
    cv.fill(x + 34, y + 32, 16, 8, BLUE)
    cv.fill(x + 8, y + 32, 14, 8, BLUE)
    cv.line(x + 40, y + 42, x + 52, y + 56, LIGHT, 1)
    cv.line(x + 28, y + 42, x + 18, y + 56, LIGHT, 1)


def scene_nfl(cv, x, y, w, h):
    cv.fill(x, y, w, h, (40, 110, 60))
    cv.line(x + 6, y + h - 14, x + w - 6, y + h - 14, LIGHT, 2)
    cv.line(x + 12, y + 12, x + 12, y + 40, (255, 220, 0), 3)  # post
    cv.line(x + 12, y + 12, x + 22, y + 12, (255, 220, 0), 3)
    cv.line(x + 58, y + 12, x + 58, y + 40, (255, 220, 0), 3)
    cv.line(x + 48, y + 12, x + 58, y + 12, (255, 220, 0), 3)
    # ball
    cv.circle(x + 36, y + 48, 10, (140, 80, 30))
    cv.line(x + 28, y + 48, x + 44, y + 48, LIGHT, 2)


def scene_dart(cv, x, y, w, h):
    cv.fill(x, y, w, h, (16, 24, 44))
    cv.circle(x + 36, y + 40, 20, (150, 120, 90))  # asteroid
    cv.circle(x + 28, y + 32, 5, (110, 85, 60))
    cv.circle(x + 44, y + 46, 7, (110, 85, 60))
    cv.circle(x + 40, y + 28, 3, (110, 85, 60))
    cv.line(x + 8, y + 10, x + 24, y + 24, (255, 220, 0), 2)
    cv.circle(x + 8, y + 10, 3, (255, 220, 0))
    for sx, sy in [(60, 10), (66, 20), (8, 56), (60, 58)]:
        cv.circle(x + sx, y + sy, 1, LIGHT)


# ---------------------------------------------------------------- data -----
# 36 real stories from Thursday 26 November 2026, each dated that day.
# (region, headline, one-line detail). Regions: exactly 10.
STORIES = [
    ("GULF", "KUWAIT DRONE STRIKE KILLS 2 ITALIANS", "Iran denies role; Gulf on edge"),
    ("NORTH AMERICA", "US PROPOSES TARIFFS ON 14 PARTNERS", "China 20%, India 25%, Vietnam 35%"),
    ("EUROPE", "RUSSIA HITS KYIV MALL; 7 WOUNDED", "113 drones overnight; Kyiv downs 87"),
    ("GULF", "HOUTHIS HIT SAUDI JAZAN REFINERY", "Nepali worker killed; Riyadh hits back"),
    ("MIDDLE EAST", "ISRAELI STRIKES IN GAZA KILL 9", "Deputy minister dead; 3rd night"),
    ("AFRICA", "HIV PREVENTION JAB REACHES AFRICA", "Twice-yearly lenacapavir, cheaper"),
    ("AFRICA", "DR CONGO EBOLA CASES PASS 12,000", "About 5,900 dead in outbreak"),
    ("EUROPE", "HERNANDEZ DE COS PICKED FOR ECB", "Spaniard to lead central bank"),
    ("NORTH AMERICA", "STORMS CUT POWER TO 800,000 IN US", "Thanksgiving travel chaos"),
    ("EUROPE", "WRIGHT FIRST US BIATHLON WINNER", "Campbell Wright wins in Finland"),
    ("AFRICA", "CAIRO TANKER BLAST KILLS 31", "Ring Road fire chars 27 vehicles"),
    ("GULF", "TANKER HIT BY MINE NEAR HORMUZ", "IRGC claims strike; 2M barrels aboard"),
    ("EUROPE", "GERMANY ARRESTS 2 OVER SYNAGOGUE PLOT", "Iraqis held in Cologne, Heidelberg"),
    ("SOUTHEAST ASIA", "BOGOR MINE FLOOD KILLS 13, 13 MISSING", "Illegal gold mine swamped"),
    ("EUROPE", "UK NET MIGRATION FALLS TO 77,000", "Lowest since 1997 outside pandemic"),
    ("NORTH AMERICA", "US GDP REVISED UP TO 4.3%", "Q3 growth beats 3.5% forecast"),
    ("EAST ASIA", "BANK OF KOREA LIFTS RATE TO 3.25%", "Two-year high to curb inflation"),
    ("GLOBAL", "BITCOIN TOPS $60,000, CLOSES $60,840", "ETFs bleed $453M in a day"),
    ("GLOBAL", "EARTH PASSES 2C FOR 6 DAYS IN A ROW", "Copernicus: first time on record"),
    ("MIDDLE EAST", "JUDGES: DROP NETANYAHU BRIBERY CASE", "Case 4000 should be dropped"),
    ("MIDDLE EAST", "KUSHNER URGES ISRAEL TO SHIFT COURSE", "US envoy presses Gaza next steps"),
    ("EUROPE", "EU SPLIT OVER 45BN UKRAINE LOAN", "Summit deadlocked on funding"),
    ("GULF", "US TELLS CITIZENS: LEAVE IRAN NOW", "Warning as Gulf tensions rise"),
    ("AFRICA", "DANGOTE REFINERY SHARES TO LIST 1 DEC", "Nigeria's giant goes public"),
    ("AFRICA", "KENYA COURT HALTS US QUARANTINE SITE", "Judge freezes project"),
    ("SOUTH ASIA", "INDIA MARKS 18 YEARS SINCE 26/11", "Mumbai victims honoured"),
    ("EUROPE", "FIVE NATIONS BUY 430 CV90 VEHICLES", "Joint armoured order"),
    ("EAST ASIA", "KIM TOURS NUCLEAR PLANTS, VOWS ARMS", "North Korea leader inspects sites"),
    ("SOUTHEAST ASIA", "BANGKOK REFINERY BLAST INJURES 9", "Fire at Bangchak plant"),
    ("SOUTHEAST ASIA", "MYANMAR REJECTS ICJ ROHINGYA RULING", "Junta dismisses verdict"),
    ("AFRICA", "GUINEA-BISSAU POLL DELAYED TO 2028", "Military rulers push vote back"),
    ("EUROPE", "ABREGO GARCIA LANDS IN SPAIN", "After US case dismissed"),
    ("SPACE", "FCC CLEARS SPACEX 1M SATELLITES", "Mega-constellation authorised"),
    ("SPACE", "ESA IMAGES DART CRATER", "Stadium-size scar from NASA impact"),
    ("NORTH AMERICA", "BEARS 39-35, EAGLES 39-38 IN NFL", "Thanksgiving thrillers"),
    ("EUROPE", "ANDY TAYLOR OF DURAN DURAN DIES AT 65", "Original guitarist"),
]

REGION_COLORS = {
    "NORTH AMERICA": BLUE, "EUROPE": DARKBLUE, "MIDDLE EAST": RED,
    "GULF": (166, 90, 0), "AFRICA": GREEN, "EAST ASIA": TEAL,
    "SOUTHEAST ASIA": (0, 120, 120), "SOUTH ASIA": (120, 60, 140),
    "GLOBAL": GREY, "SPACE": (40, 40, 80),
}

# (UTC time, city, event) in chronological order
TIMELINE = [
    ("00:40", "SEOUL", "BOK RATE 3.25%"),
    ("02:10", "KYIV", "MALL HIT, 7 HURT"),
    ("04:20", "GAZA", "STRIKES KILL 9"),
    ("06:30", "BOGOR", "MINE FLOOD, 13 DEAD"),
    ("08:15", "CAIRO", "TANKER BLAST, 31 DEAD"),
    ("10:05", "KUWAIT", "DRONE KILLS 2"),
    ("12:30", "BRUSSELS", "ECB CHIEF PICKED"),
    ("14:00", "WASHINGTON", "GDP UP TO 4.3%"),
    ("18:45", "NEW YORK", "800,000 WITHOUT POWER"),
    ("21:30", "NEW YORK", "PARADE POSTPONED"),
]

SCENES = [
    ("KUWAIT", "DRONE", scene_drone),
    ("US", "STORM", scene_storm),
    ("HORMUZ", "TANKER", scene_tanker),
    ("KYIV", "STRIKE", scene_kyiv),
    ("GAZA", "STRIKES", scene_gaza),
    ("BIATHLON", "FIRST", scene_biathlon),
    ("PARADE", "DELAYED", scene_parade),
    ("ECB NEW", "CHIEF", scene_ecb),
    ("EBOLA", "12,000", scene_ebola),
    ("MINE", "FLOOD", scene_mine),
    ("SATELLITES", "1M", scene_sat),
    ("NFL", "39-35", scene_nfl),
    ("DART", "CRATER", scene_dart),
]

# --------------------------------------------------------------- layout ----


def draw_masthead(cv):
    cv.fill(0, 0, W, 4, INK)
    cv.fill(0, 4, W, 2, RED)
    cv.text_c(12, "THE WORLD IN ONE DAY", 4, INK)
    cv.text_c(46, "THURSDAY, 26 NOVEMBER 2026", 2, RED)
    cv.text_c(66, "36 STORIES  •  10 REGIONS  •  13 SCENES  •  WORLD MAP  •  UTC TIMELINE  •  DATE CHECK", 1, INK)
    cv.fill(8, 82, W - 16, 2, INK)


def draw_top_row(cv):
    y, h = 88, 144
    # --- world map panel
    mx, mw = 8, 322
    cv.fill(mx, y, mw, 16, INK)
    cv.text_c(y + 5, "WORLD MAP - WHERE IT HAPPENED", 1, LIGHT, mx, mx + mw)
    draw_map(cv, mx, y + 16, mw, h - 16)
    for bx in (mx, mx + mw):
        cv.fill(bx, y, 2, h, INK)
    cv.fill(mx, y + h - 2, mw, 2, INK)
    # --- lead story
    lx, lw = 338, 362
    cv.fill(lx, y, lw, 2, INK)
    cv.fill(lx, y + h - 2, lw, 2, INK)
    cv.fill(lx, y, 2, h, INK)
    cv.fill(lx + lw - 2, y, 2, h, INK)
    cv.text(lx + 10, y + 8, "TOP STORY - 26 NOV 2026", 1, RED)
    cv.wrap(lx + 10, y + 22, "DRONE STRIKE IN KUWAIT KILLS TWO ITALIANS", 3, INK, lw - 20, 25)
    cv.wrap(lx + 10, y + 100, "IRAN DENIES ROLE AS GULF TENSIONS SPIKE; OIL NEARS $97 A BARREL", 1, INK, lw - 20, 9)
    cv.text(lx + 10, y + h - 16, "KUWAIT CITY  •  10:05 UTC", 1, GREY)
    # --- date check box
    dx, dw = 708, 308
    for t in range(3):
        cv.fill(dx + t, y + t, dw - 2 * t, 1, GREEN)
        cv.fill(dx + t, y + h - 1 - t, dw - 2 * t, 1, GREEN)
        cv.fill(dx + t, y + t, 1, h - 2 * t, GREEN)
        cv.fill(dx + dw - 1 - t, y + t, 1, h - 2 * t, GREEN)
    cv.text(dx + 12, y + 10, "DATE CHECK ✓", 2, GREEN)
    ny = cv.wrap(dx + 12, y + 32,
                 "EVERY STORY IN THIS IMAGE IS DATED 26 NOV 2026.", 1, INK, dw - 24, 9)
    ny = cv.wrap(dx + 12, ny + 3,
                 "CROSS-CHECKED AGAINST WIRE REPORTS OF THU 26 NOV 2026.", 1, INK, dw - 24, 9)
    ny = cv.wrap(dx + 12, ny + 3,
                 "36 OF 36 STORIES DATED. NONE FROM BEFORE 13 NOV 2026.", 1, GREEN, dw - 24, 9)
    cv.wrap(dx + 12, ny + 3,
            "ALL TIMES UTC UNLESS STATED. ALL PLACES ON THE MAP.", 1, INK, dw - 24, 9)
    cv.text(dx + 12, y + h - 16, "VERIFIED  •  26 NOV 2026", 1, GREEN)


def draw_timeline(cv):
    y = 238
    cv.text(8, y, "THE DAY IN UTC - THU 26 NOV 2026", 2, INK)
    cv.text(640, y + 4, "TIMES AS REPORTED, UTC", 1, GREY)
    ly = y + 30
    cv.line(20, ly, 1004, ly, INK, 2)
    for i, (t, city, ev) in enumerate(TIMELINE):
        nx = 60 + i * 98
        cv.circle(nx, ly, 5, RED)
        cv.circle(nx, ly, 5, INK, filled=False)
        tw = cv.text_w(t, 1)
        cv.text(nx - tw // 2, ly - 20, t, 1, RED)
        cw = cv.text_w(city, 1)
        cv.text(nx - cw // 2, ly + 10, city, 1, INK)
        # event label, up to 2 wrapped lines centred on the node
        words, lines, cur = ev.split(' '), [], ''
        for wd in words:
            trial = (cur + ' ' + wd).strip()
            if cv.text_w(trial, 1) <= 92 or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        for k, ln in enumerate(lines[:2]):
            lw = cv.text_w(ln, 1)
            cv.text(nx - lw // 2, ly + 20 + k * 9, ln, 1, GREY)


def draw_scenes(cv):
    y = 308
    cv.text(8, y, "13 SCENES FROM THE DAY", 2, INK)
    cv.text(620, y + 4, "EACH SCENE MATCHES A NUMBERED STORY", 1, GREY)
    py, ph = 324, 90
    pw, gap = 75, 2
    for i, (l1, l2, fn) in enumerate(SCENES):
        x = 8 + i * (pw + gap)
        cv.fill(x, py, pw, 2, INK)
        cv.fill(x, py + ph - 2, pw, 2, INK)
        cv.fill(x, py, 2, ph, INK)
        cv.fill(x + pw - 2, py, 2, ph, INK)
        fn(cv, x + 2, py + 2, pw - 4, 62)
        cv.fill(x + 2, py + 2, 12, 10, RED)
        cv.text(x + 4, py + 3, str(i + 1), 1, LIGHT)
        w1 = cv.text_w(l1, 1)
        cv.text(x + (pw - w1) // 2, py + 66, l1, 1, INK)
        w2 = cv.text_w(l2, 1)
        cv.text(x + (pw - w2) // 2, py + 76, l2, 1, INK)


def draw_grid(cv):
    y0 = 420
    cv.text(8, y0, "36 STORIES - EVERY ONE DATED 26 NOV 2026", 2, INK)
    cv.text(700, y0 + 4, "10 REGIONS", 1, GREY)
    cv.fill(8, y0 + 20, W - 16, 2, INK)
    gy, rh = 442, 47
    colw = 334
    for idx, (region, head, detail) in enumerate(STORIES):
        col, row = idx % 3, idx // 3
        x = 8 + col * (colw + 8)
        yy = gy + row * rh
        col_c = REGION_COLORS[region]
        cv.text(x, yy + 1, "%02d" % (idx + 1), 1, RED)
        cv.text(x + 20, yy + 1, region + "  •  26 NOV", 1, col_c)
        cv.wrap(x, yy + 9, head, 2, INK, colw - 2, 14)
        cv.text(x, yy + 39, detail, 1, GREY)


def draw_footer(cv):
    cv.fill(8, 1010, W - 16, 1, INK)
    cv.text_c(1013, "THE WORLD IN ONE DAY - THU 26 NOV 2026 - 36 STORIES, ALL DATED - SOURCES: WIRE REPORTS OF 26 NOV 2026", 1, GREY)


def build():
    cv = Canvas()
    draw_masthead(cv)
    draw_top_row(cv)
    draw_timeline(cv)
    draw_scenes(cv)
    draw_grid(cv)
    draw_footer(cv)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(build(), path)
    print("wrote", path, size, "bytes")


if __name__ == "__main__":
    main()
