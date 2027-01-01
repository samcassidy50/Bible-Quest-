#!/usr/bin/env python3
"""
Paints the passage maps the game shows: smooth old parchment maps, with the layout of paint_map.py.

    python scripts/art/paint_map_smooth.py                # every map, plus the cave mouth
    python scripts/art/paint_map_smooth.py egypt          # only this map
    python scripts/art/paint_map_smooth.py --preview      # also art/map-previews/<map>-smooth.png

Where everything stands (coasts, rivers, trees, peaks, buildings) comes from paint_map.py, the older
pixel-art painter; this script only draws it with soft washes and curved ink lines. To move something,
edit paint_map.py. A map is written to src/assets/map/ as <map>-0.webp, <map>-1.webp… from left to
right, one image pixel to a world pixel, because one picture would be wider than some phones allow.
Needs Pillow, numpy and scipy, and npx (the stops are read through map_layout.ts). About a minute.
"""

from __future__ import annotations

import argparse
import math

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paint_map as pm  # noqa: E402

OUT = pm.ROOT / 'src' / 'assets' / 'map'
P = pm.P  # world pixels per layout unit
S = 2  # drawn this much larger than the world, then shrunk
K = P * S  # drawn pixels per layout unit
PART_W = 2048  # widest picture
FADE = 0.3  # how far things fade toward the paper
INK = pm.INK
Color = tuple[int, int, int]


def fade(c: Color) -> Color:
    return pm.muted(c, FADE)


class Brush:
    """Draws in layout units onto a large picture; ground shadows go to a mask of their own."""

    def __init__(self, img: Image.Image, shadows: Image.Image | None = None):
        self.d = ImageDraw.Draw(img)
        self.s = ImageDraw.Draw(shadows) if shadows else None

    def poly(self, pts, fill: Color, line: float = 0) -> None:
        p = [(x * K, y * K) for x, y in pts]
        if line:
            w = max(1, round(line * 2 * K))
            self.d.line([*p, p[0], p[1]], fill=INK, width=w, joint='curve')
        self.d.polygon(p, fill=fill)

    def line(self, pts, width: float, fill: Color = INK) -> None:
        w = max(1, round(width * K))
        p = [(x * K, y * K) for x, y in pts]
        self.d.line(p, fill=fill, width=w, joint='curve')
        r = w / 2
        for x, y in (p[0], p[-1]):
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=fill)

    def dot(self, x: float, y: float, r: float, fill: Color) -> None:
        self.d.ellipse(((x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K), fill=fill)

    def shadow(self, cx: float, cy: float, rx: float, ry: float, f: float = 0.72) -> None:
        if self.s:
            self.s.ellipse(((cx - rx) * K, (cy - ry) * K, (cx + rx) * K, (cy + ry) * K), fill=round((1 - f) * 330))


def blob(cx: float, cy: float, rx: float, ry: float, wob: float = 0.05, n: int = 30):
    """A round shape a little uneven, as if drawn by hand."""
    a = pm.hsh(round(cx * 3), round(cy * 3), 61) * math.tau
    out = []
    for i in range(n):
        t = i * math.tau / n
        k = 1 + wob * (math.sin(3 * t + a) + 0.6 * math.sin(5 * t + 2 * a))
        out.append((cx + math.cos(t) * rx * k, cy + math.sin(t) * ry * k))
    return out


LINE = 0.42


def crown(b: Brush, cx: float, cy: float, rx: float, ry: float, tones, line: float = LINE) -> None:
    """A round leafy clump lit from the upper left."""
    n = len(tones) - 1
    b.poly(blob(cx, cy, rx, ry, 0.06), fade(tones[max(0, n // 2 - 1)]), line)
    for off, size, t in ((0.13, 0.8, n // 2 + 1), (0.26, 0.55, n - 1), (0.36, 0.28, n)):
        b.poly(blob(cx - rx * off, cy - ry * off, rx * size, ry * size), fade(tones[min(n, t)]))


# ── The things on a map: the same names, places and sizes as in paint_map.py ──────────────────


def tree(b, x, y, s, tones=pm.TREE):
    r = 3.2 + 1.6 * s
    b.shadow(x + 1.8, y + 0.4, r * 1.1, r * 0.42)
    b.line([(x + 0.5, y + 0.4), (x + 0.5, y - r * 0.5)], 1.5, fade(pm.TRUNK))
    crown(b, x + 0.5, y - r - 0.5, r, r * 0.95, tones)


def olive(b, x, y, s):
    r = 2.6 + 1.2 * s
    b.shadow(x + 1.4, y + 0.4, r * 1.2, r * 0.45)
    b.line([(x, y + 0.4), (x + 0.4, y - 1.6), (x - 0.2, y - 3)], 1.1, fade(pm.TRUNK))
    crown(b, x + r * 0.5, y - r - 0.8, r * 0.85, r * 0.7, pm.OLIVE)
    crown(b, x - r * 0.45, y - r - 1.5, r * 0.9, r * 0.75, pm.OLIVE)


def palm(b, x, y, s):
    h = 6.5 + 3 * s
    b.shadow(x + 2.5, y + 0.4, 4.2, 1.3)
    lean = 1 if pm.hsh(round(x), round(y), 9) > 0.5 else -1
    trunk = [(x + lean * 1.9 * (k / 8) ** 2, y - h * k / 8) for k in range(9)]
    b.line(trunk, 1.5)
    b.line(trunk, 0.85, fade(pm.hexc('#7a5834')))
    tx, ty = trunk[-1]
    for i, a in enumerate((-170, -10, -205, 25, -140, -40, -92)):
        t = math.radians(a)
        ln = 4.8 if i != 6 else 3.8
        end = (tx + math.cos(t) * ln, ty + math.sin(t) * ln * 0.8 + 0.9)
        mid = (tx + math.cos(t) * ln * 0.55, ty + math.sin(t) * ln * 0.55 - 1.1)
        up = [(tx, ty), (mid[0], mid[1] - 0.75), end, (mid[0], mid[1] + 0.75)]
        b.poly(pm.catmull([*up, up[0]], 6), fade(pm.PALM[3 if i in (1, 4, 5, 6) else 2]), 0.26)


def bush(b, x, y, tones):
    b.shadow(x + 1.2, y + 0.4, 4.6, 1.2)
    parts = ((-2, -1.9, 2.4), (2.1, -2, 2.3), (0, -3.5, 2.7))
    for dx, dy, r in parts:
        b.poly(blob(x + dx, y + dy, r, r * 0.85), fade(tones[1]), LINE)
    for dx, dy, r in parts:
        b.poly(blob(x + dx, y + dy, r, r * 0.85), fade(tones[1]))
        b.poly(blob(x + dx - 0.4, y + dy - 0.4, r * 0.7, r * 0.58), fade(tones[3]))


def thorn(b, x, y):
    c = fade(pm.hexc('#4a3420'))
    for dx, dy in ((-2.4, -2.2), (0.2, -3.6), (2.5, -2)):
        b.line([(x, y), (x + dx * 0.5, y + dy * 0.7), (x + dx, y + dy)], 0.55, c)
        b.line([(x + dx * 0.5, y + dy * 0.7), (x + dx * 0.5 + 0.9, y + dy * 0.7 - 0.8)], 0.4, c)


def mountain(b, x, y, s, snow=True):
    h = s * 1.3
    rough = lambda i, k=1.0: (pm.hsh(round(x * 7) + i, round(y * 7), 71) - 0.5) * s * 0.07 * k
    b.shadow(x + s * 0.4, y - s * 0.02, s * 1.05, s * 0.2, 0.62)
    n = 7
    left = [(x - s * i / n + rough(i), y - h * (1 - i / n) + rough(i + 20)) for i in range(1, n)]
    right = [(x + s * i / n + rough(i + 40), y - h * (1 - i / n) + rough(i + 60)) for i in range(1, n)]
    ridge = [(x + s * 0.2 * i / n + rough(i + 80, 1.6), y - h * (1 - i / n)) for i in range(1, n)]
    top, foot = (x, y - h), (x + s * 0.2, y)
    base = [(x - s, y), (x - s * 0.4, y + s * 0.03), foot, (x + s * 0.6, y + s * 0.03), (x + s, y)]
    b.poly([top, *right, *reversed(base), *reversed(left)], fade(pm.ROCK[4]), 0.5)
    b.poly([top, *right, base[-1], base[-2], foot, *reversed(ridge)], fade(pm.ROCK[2]))
    # A paler band down the lit side, then a few strokes of rock.
    b.poly([top, *left[:5], (x - s * 0.42, y - s * 0.22), *reversed(ridge[:3])], fade(pm.ROCK[5]))
    for i, (u, f0, f1) in enumerate(((-0.42, 0.55, 0.86), (-0.1, 0.6, 0.93), (0.48, 0.5, 0.8), (0.6, 0.72, 0.92))):
        p = [(x + s * u * f + rough(i + 100 + k, 0.8), y - h * (1 - f)) for k, f in enumerate((f0, (f0 + f1) / 2, f1))]
        b.line(p, 0.4, fade(pm.ROCK[1]))
    if snow:
        def edge(side, lo):  # the ragged hem of the snow
            return [(x + side * s * f * u, y - h * (1 - f)) for u, f in lo]
        lit = edge(-1, ((0.98, 0.33), (0.72, 0.27), (0.48, 0.38), (0.22, 0.29), (0.0, 0.36)))
        dark = edge(1, ((0.0, 0.36), (0.3, 0.3), (0.55, 0.39), (0.76, 0.28), (0.98, 0.33)))
        b.poly([top, *lit, (x + s * 0.05, y - h * 0.7)], pm.lerp_c(fade(pm.SNOW[3]), (255, 255, 250), 0.45))
        b.poly([top, (x + s * 0.05, y - h * 0.7), *dark], fade(pm.SNOW[1]))
    b.line([top, *ridge[:4]], 0.35, fade(pm.ROCK[1]))


def hill(b, x, y, s, tones):
    arc = [(x - s * math.cos(t), y - s * 0.6 * math.sin(t)) for t in np.linspace(0, math.pi, 24)]
    b.poly(arc, fade(tones[2]), 0.36)
    b.poly([(x - s * 0.86 * math.cos(t) - s * 0.06, y - s * 0.5 * math.sin(t) - s * 0.04) for t in np.linspace(0.05, 2.5, 20)],
           fade(tones[4]))


def dune(b, x, y, s):
    sand = pm.LAND['sand']
    crest = [(x - s + 2 * s * t, y - s * 0.42 * math.sin(math.pi * t ** 0.85)) for t in np.linspace(0, 1, 16)]
    b.poly([*crest, (x + s * 0.4, y + s * 0.1), (x - s * 0.4, y + s * 0.1)], pm.lerp_c(fade(sand[2]), pm.PAPER[1], 0.4))
    slip = [(x + s * (0.1 + 0.9 * t), y - s * 0.42 * math.sin(math.pi * (0.55 + 0.45 * t) ** 0.85)) for t in np.linspace(0, 1, 10)]
    b.poly([*slip, (x + s * 0.45, y + s * 0.06), (x + s * 0.25, y - s * 0.1)], pm.lerp_c(fade(sand[0]), INK, 0.12))
    b.line(crest[2:], 0.26, pm.lerp_c(pm.PAPER[0], INK, 0.42))


def boulder(b, x, y, s):
    s = max(s, 2.6)
    b.shadow(x + 1, y + 0.3, s * 1.2, s * 0.4)
    b.poly(blob(x, y - s * 0.5, s, s * 0.75, 0.07), fade(pm.ROCK[2]), LINE)
    b.poly(blob(x - s * 0.15, y - s * 0.62, s * 0.76, s * 0.54, 0.07), fade(pm.ROCK[4]))
    b.poly(blob(x - s * 0.3, y - s * 0.74, s * 0.4, s * 0.26, 0.07), fade(pm.ROCK[5]))


def box(b, x0, y0, x1, y1, front, side, depth, line=LINE):
    """A flat-fronted block whose right end is in shade."""
    b.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fade(front), line)
    b.poly([(x1 - depth, y0), (x1, y0), (x1, y1), (x1 - depth, y1)], fade(side))


def obelisk(b, x, y):
    b.shadow(x + 4, y, 5, 1.1)
    c = pm.SANDSTONE
    b.poly([(x - 2.4, y), (x - 1.5, y - 14), (x, y - 17), (x + 1.5, y - 14), (x + 2.4, y)], fade(c[3]), LINE)
    b.poly([(x + 0.6, y), (x + 0.4, y - 14), (x, y - 17), (x + 1.5, y - 14), (x + 2.4, y)], fade(c[1]))
    b.poly([(x - 1.5, y - 14), (x, y - 17), (x + 1.5, y - 14)], fade(pm.hexc('#f0d070')))


def hut(b, x, y, s):
    w, h = 6 + 4 * s, 4.4 + 2 * s
    b.shadow(x + 2.6, y, w * 0.7, 1.4)
    c = pm.SANDSTONE
    box(b, x - w / 2, y - h, x + w / 2, y, c[3], c[1], w * 0.26)
    b.poly([(x - w / 2 - 0.6, y - h - 1.1), (x + w / 2 + 0.6, y - h - 1.1), (x + w / 2 + 0.6, y - h), (x - w / 2 - 0.6, y - h)],
           fade(c[4]), 0.32)
    b.poly([(x - w * 0.24, y), (x - w * 0.24, y - 2.4), (x - w * 0.24 + 1.6, y - 2.4), (x - w * 0.24 + 1.6, y)], fade(pm.hexc('#3a2614')))


def reed(b, x, y):
    for dx, hgt, lean in ((0, 4.4, 0.3), (1.8, 3.4, 0.9), (-1.8, 3.4, -0.7)):
        b.line([(x + dx * 0.6, y + 0.6), (x + dx, y - hgt * 0.5), (x + dx + lean, y - hgt)], 0.5, fade(pm.PALM[1]))
        b.line([(x + dx + lean * 0.8, y - hgt * 0.85), (x + dx + lean, y - hgt - 0.5)], 0.8, fade(pm.hexc('#8a6a34')))


def field(b, x, y, w, h, tones, vertical):
    x, y = round(x), round(y)
    skew = 0.8
    at = lambda u, v: (x + u * w + (1 - v) * skew, y + v * h)
    b.poly([at(0, 0), at(1, 0), at(1, 1), at(0, 1)], fade(tones[4]), 0.32)
    n = max(3, round((w if vertical else h) / 2.6))
    for i in range(1, n):
        t = i / n
        b.line([at(t, 0.1), at(t, 0.9)] if vertical else [at(0.05, t), at(0.95, t)], 0.7, fade(tones[1]))


def tower(b, x, y):
    b.shadow(x + 9, y, 22, 4, 0.62)
    c, by = pm.BRICK, y
    for i, (w, h) in enumerate(((30, 7), (24, 7), (18, 7), (12, 6))):
        x0, x1, top = x - w / 2, x + w / 2, by - h
        if i == 3:  # the ragged unfinished top
            pts = [(x0, by), (x0, top + 1), (x0 + 2, top - 1.6), (x0 + 4, top), (x0 + 6, top - 2.4), (x0 + 8, top + 0.6), (x0 + 10, top - 1), (x1, top + 1.4), (x1, by)]
            b.poly(pts, fade(c[3]), LINE)
        else:
            b.poly([(x0, by), (x0 + 0.7, top), (x1 - 0.7, top), (x1, by)], fade(c[3]), LINE)
            b.poly([(x0 + 0.7, top), (x1 - 0.7, top), (x1 - 0.9, top + 1.2), (x0 + 0.9, top + 1.2)], fade(c[4]))
        b.poly([(x1 - 4.5, by), (x1 - 4.5, top + 0.4), (x1 - 0.7, top + 0.4), (x1, by)], fade(c[1]))
        for r in range(1, 3):
            yy = top + h * r / 3 + 0.4
            b.line([(x0 + 1, yy), (x1 - 1, yy)], 0.24, fade(c[1]))
            for k in range(int(w // 4)):
                xx = x0 + 2 + k * 4 + (r % 2) * 2
                if xx < x1 - 2:
                    b.line([(xx, yy), (xx, yy + h / 3 - 0.4)], 0.22, fade(c[1]))
        door = [(x - 1.3, by), (x - 1.3, by - 2.6), (x, by - 3.9), (x + 1.3, by - 2.6), (x + 1.3, by)]
        b.poly(door, fade(pm.hexc('#4a2c18')))
        by = top
    for px in (x - 7.6, x + 7.6):
        b.line([(px, by - 5), (px, by + 6)], 0.55, fade(pm.hexc('#5a3a1e')))
    b.line([(x - 8.5, by - 2.6), (x + 8.5, by - 3.2)], 0.45, fade(pm.hexc('#5a3a1e')))


def pyramid(b, x, y, s):
    h, c = s * 0.85, pm.SANDSTONE
    b.shadow(x + s * 0.6, y, s * 0.9, s * 0.16, 0.62)
    top, foot = (x, y - h), (x + s * 0.28, y)
    b.poly([top, (x + s, y), (x - s, y)], fade(c[4]), LINE)
    b.poly([top, (x + s, y), foot], fade(c[1]))
    for f in np.arange(0.22, 1, 3.4 / h):
        b.line([(x - s * f, y - h * (1 - f)), (x + s * 0.28 * f, y - h * (1 - f))], 0.24, fade(c[2]))
        b.line([(x + s * 0.28 * f, y - h * (1 - f)), (x + s * f, y - h * (1 - f))], 0.24, fade(c[0]))


def granary(b, x, y):
    c = pm.SANDSTONE
    b.shadow(x + 2, y, 7, 1.7)
    dome = [(x - 5.5 * math.cos(t), y - 6 - 5 * math.sin(t)) for t in np.linspace(0, math.pi, 20)]
    b.poly([(x - 5.5, y), *dome, (x + 5.5, y)], fade(c[3]), LINE)
    shade = [(x + 5.5 * math.cos(t), y - 6 - 5 * math.sin(t)) for t in np.linspace(0, 1.15, 10)]
    b.poly([(x + 3, y), (x + 5.5, y), *shade, (x + 3.2, y - 6)], fade(c[1]))
    b.poly(blob(x - 2.2, y - 8.2, 1.7, 1.3), fade(c[4]))
    b.poly([(x - 1, y), (x - 1, y - 2.2), (x, y - 3), (x + 1, y - 2.2), (x + 1, y)], fade(pm.hexc('#3a2614')))


def tent(b, x, y):
    c = pm.ramp('#3a2a20', '#4d3a2a', '#6a5038', '#8a6c4c')
    b.shadow(x + 2, y, 7.5, 1.7)
    b.line([(x, y - 7), (x - 0.6, y - 8.6)], 0.5)
    b.poly([(x, y - 7), (x - 3.2, y - 3.1), (x - 7.4, y), (x + 7.4, y), (x + 3.2, y - 3.1)], fade(c[3]), LINE)
    b.poly([(x, y - 7), (x + 3.2, y - 3.1), (x + 7.4, y), (x + 1.7, y)], fade(c[1]))
    b.poly([(x, y - 5.4), (x - 1.6, y), (x + 1.7, y)], fade(pm.hexc('#241810')))


def garden_tomb(b, x, y):
    """A rock with a dark doorway, its round stone rolled aside (John 20)."""
    b.shadow(x + 2, y + 0.4, 21, 3.2)
    for dx, dy, rx, ry in ((-9, -7, 10, 8), (6, -9, 12, 10), (0, -5, 17, 6.5)):
        b.poly(blob(x + dx, y + dy, rx, ry, 0.06), fade(pm.ROCK[2]), LINE)
    for dx, dy, rx, ry in ((-9, -7, 10, 8), (6, -9, 12, 10), (0, -5, 17, 6.5)):
        b.poly(blob(x + dx, y + dy, rx - 0.3, ry - 0.3, 0.06), fade(pm.ROCK[3]))
    b.poly(blob(x - 9, y - 10, 6, 3.4, 0.07), fade(pm.ROCK[4]))
    b.poly(blob(x + 5, y - 13.5, 7.5, 3.8, 0.07), fade(pm.ROCK[4]))
    b.poly([(x - 3.6, y), (x - 3.6, y - 6), (x - 2, y - 8.4), (x + 2, y - 8.4), (x + 3.6, y - 6), (x + 3.6, y)], fade(pm.hexc('#1a120e')), 0.3)
    b.poly(blob(x + 9, y - 4.2, 4.8, 4.8, 0.02), fade(pm.ROCK[5]), LINE)
    b.poly(blob(x + 9, y - 4.2, 3, 3, 0.02), fade(pm.ROCK[4]))


def prison(b, x, y):
    c = pm.STONE
    b.shadow(x + 4, y, 16, 2.6)
    x0, x1, top = x - 13, x + 13, y - 12
    for i in range(5):
        xx = x0 + i * 5.6
        box(b, xx, top - 2.6, xx + 3.4, top + 1, c[4], c[2], 0.9)
    box(b, x0, top, x1, y, c[3], c[1], 5)
    for r in range(1, 4):
        b.line([(x0 + 0.6, top + r * 3), (x1 - 0.6, top + r * 3)], 0.22, fade(c[1]))
        for k in range(6):
            xx = x0 + 2.2 + k * 4 + (r % 2) * 2
            b.line([(xx, top + r * 3 - 3), (xx, top + r * 3)], 0.2, fade(c[1]))
    for wx in (x - 8, x - 1):
        b.poly([(wx, y - 5), (wx, y - 8.4), (wx + 2, y - 9.6), (wx + 4, y - 8.4), (wx + 4, y - 5)], fade(pm.hexc('#1a1412')))
        for k in (1, 2, 3):
            b.line([(wx + k, y - 8.8), (wx + k, y - 5)], 0.28, fade(c[4]))
    b.poly([(x + 4, y), (x + 4, y - 4), (x + 5.6, y - 5.4), (x + 7.2, y - 4), (x + 7.2, y)], fade(pm.hexc('#2a1c14')), 0.25)


def house(b, x, y):
    c = pm.WHITEWASH
    b.shadow(x + 6, y, 21, 3.2)
    x0, x1, top = x - 17, x + 17, y - 14
    box(b, x0, top, x1, y, c[4], c[1], 6)
    b.poly([(x0 - 1.2, top - 3), (x1 + 1.2, top - 3), (x1 + 0.4, top), (x0 - 0.4, top)], fade(c[3]), LINE)
    for i in range(17):
        xx = x0 + i * 2
        b.poly([(xx, top), (xx + 2, top), (xx + 2, top + 1.3), (xx, top + 1.3)], fade(pm.hexc('#b0442c' if i % 2 else '#d8a640')))
    for i in range(5):
        cx = x0 + 3 + i * 5.2
        if abs(cx - x) > 2.6:
            b.poly([(cx - 0.9, y), (cx - 0.7, top + 2.6), (cx - 1.3, top + 1.4), (cx + 1.3, top + 1.4), (cx + 0.7, top + 2.6), (cx + 0.9, y)], fade(c[2]), 0.18)
    b.poly([(x - 2.2, y), (x - 2.2, y - 7.4), (x + 2.2, y - 7.4), (x + 2.2, y)], fade(pm.hexc('#2f5f9a')), 0.3)
    b.line([(x, y - 7), (x, y)], 0.25, fade(pm.hexc('#1c3a62')))


def ark(b, x, y):
    w = pm.ramp('#4a2e18', '#5e3c20', '#76502c', '#9a7040')
    hull = [(x - 10.5, y - 5), (x - 8, y - 1.4), (x - 5, y), (x + 5, y), (x + 8, y - 1.4), (x + 10.5, y - 5)]
    b.poly(hull, fade(w[2]), LINE)
    b.poly([(x - 9, y - 2.6), (x - 5, y), (x + 5, y), (x + 9, y - 2.6)], fade(w[1]))
    b.poly([(x - 5.5, y - 5), (x - 5.5, y - 7.6), (x + 5.5, y - 7.6), (x + 5.5, y - 5)], fade(w[3]), 0.34)
    b.poly([(x - 6.5, y - 7.4), (x - 4.6, y - 9.2), (x + 4.6, y - 9.2), (x + 6.5, y - 7.4)], fade(w[1]), 0.34)
    for dx in (-2.6, 0.2, 3):
        b.dot(x + dx, y - 6.2, 0.6, fade(pm.hexc('#1e120a')))


def ember_patch(b, x, y, r, seed):
    for i in range(46):
        a, d = pm.hsh(i, 1, seed) * math.tau, math.sqrt(pm.hsh(i, 2, seed)) * r
        b.dot(x + math.cos(a) * d, y + math.sin(a) * d * 0.7, 0.4 + 0.45 * pm.hsh(i, 3, seed),
              fade(pm.hexc('#e0702c' if i % 2 else '#f4b040')))


def compass(b, x, y):
    b.dot(x, y, 16.4, INK)
    b.dot(x, y, 15.8, fade(pm.hexc('#e8d6a0')))
    b.dot(x, y, 14.6, INK)
    b.dot(x, y, 14.1, pm.PAPER[3])
    for i in range(32):
        a = i * math.tau / 32
        b.line([(x + math.sin(a) * 12.6, y + math.cos(a) * 12.6), (x + math.sin(a) * 14, y + math.cos(a) * 14)], 0.25)
    light, dark = fade(pm.hexc('#e8c060')), fade(pm.hexc('#7a5628'))
    for i in (1, 3, 5, 7, 0, 2, 4, 6):
        a, ln, wd = i * math.pi / 4, 10 if i % 2 else 19, 2.4 if i % 2 else 3.2
        tip = (x + math.sin(a) * ln, y - math.cos(a) * ln)
        q = [a + math.pi / 4, a - math.pi / 4]
        one, two = [(x + math.sin(t) * wd, y - math.cos(t) * wd) for t in q]
        red = i == 0
        b.poly([tip, one, (x, y), two], pm.hexc('#a83a30') if red else light, 0.3)
        b.poly([tip, one, (x, y)], pm.hexc('#74241e') if red else dark)
    b.dot(x, y, 1.3, INK)
    b.line([(x - 1.9, y - 21.6), (x - 1.9, y - 26.4), (x + 1.9, y - 21.6), (x + 1.9, y - 26.4)], 0.85)


SPRITES = (tree, olive, palm, bush, thorn, mountain, hill, dune, boulder, obelisk, hut, reed, field, tower, pyramid, granary,
           tent, garden_tomb, prison, house, ark, ember_patch, compass)


# ── The land and water ────────────────────────────────────────────────────────


def smoothstep(v, lo, hi):
    t = np.clip((v - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, c, t):
    return a + (np.asarray(c, float) - a) * t[..., None]


def grid(values, w: int, h: int) -> np.ndarray:
    return np.asarray(list(values), float).reshape(h, w)


def big(a: np.ndarray, size: tuple[int, int], soften: float = 0) -> np.ndarray:
    im = Image.fromarray(a.astype(np.float32)).resize(size, Image.BICUBIC)
    out = np.asarray(im, float)
    return ndi.gaussian_filter(out, soften) if soften else out


def shades(ramp, t: np.ndarray) -> np.ndarray:
    r = np.asarray(ramp, float)
    pos = np.clip(t, 0, 1) * (len(r) - 1)
    return np.dstack([np.interp(pos, np.arange(len(r)), r[:, c]) for c in range(3)])


def shore_distance(m: pm.MapPainter, size: tuple[int, int]) -> np.ndarray:
    """World pixels to the coast, positive in the water: paint_map's own coast, its steps smoothed."""
    w, h = m.W, m.H
    coast = grid(pm.noise(w, h, 36, m.seed + 1, 4), w, h)
    soft = np.asarray(m.seas.filter(ImageFilter.GaussianBlur(12)), float)
    bank = grid(pm.noise(w, h, 8, m.seed + 4, 2), w, h)
    river = np.asarray(m.rivers.filter(ImageFilter.GaussianBlur(1)), float)
    sea = np.minimum(soft - 24, soft + (ndi.gaussian_filter(coast, 1.1) - 0.5) * 300 - 128)
    wet = np.maximum(sea, river + (ndi.gaussian_filter(bank, 3) - 0.5) * 40 - 128)
    mask = big(wet, (size[0] * 2, size[1] * 2), 3) > 0
    for keep, area in ((mask, 1500), (~mask, 1500)):  # no specks of water or land
        lab, n = ndi.label(keep)
        small = np.isin(lab, np.nonzero(ndi.sum(keep, lab, np.arange(n + 1)) < area)[0][1:])
        mask = mask ^ small
    d = (ndi.distance_transform_edt(mask) - ndi.distance_transform_edt(~mask)) / 2
    return ndi.gaussian_filter(d, 2)[::2, ::2]


def land_and_water(m: pm.MapPainter) -> tuple[np.ndarray, np.ndarray]:
    W, H = m.W * P, m.H * P
    size = (W, H)
    n = lambda cell, seed, octaves: big(grid(pm.noise(m.W, m.H, cell, m.seed + seed, octaves), m.W, m.H), size, 2)
    tone, stain = n(40, 2, 3), n(70, 5, 3)
    rgb = shades(pm.PAPER, tone * 0.6 + 0.2)
    best = np.full((H, W), 0.5)
    for k, (name, img) in enumerate(m.biomes):
        blur = np.asarray(img.filter(ImageFilter.GaussianBlur(14)), float) / 255
        jit = grid(pm.noise(m.W, m.H, 16, m.seed + 10 + k, 3), m.W, m.H)
        w = big(blur + (jit - 0.5) * 0.8, size, 4)
        a = smoothstep(w - best, -0.03, 0.05)
        wash = shades([pm.muted(c, 0.55) for c in pm.LAND[name]], tone * 0.6 + 0.2)
        rgb = rgb + (wash - rgb) * a[..., None]
        # A wash dries darkest along its edge.
        rgb *= 1 - 0.09 * np.exp(-(((w - best - 0.04) / 0.035) ** 2))[..., None]
        best = np.maximum(best, w)
    rgb = mix(rgb, pm.BURNT, 0.14 * smoothstep(stain, 0.6, 0.85))

    d = shore_distance(m, size)
    gaps = n(10, 3, 2)
    deep = shades(pm.P_WATER, 1 - smoothstep(d, 0, 90) * 0.85 + 0.25 * (tone - 0.5))
    wet = smoothstep(d, -0.7, 0.7)
    rgb = rgb + (deep - rgb) * wet[..., None]
    ripple = lambda at, wide, cut: np.exp(-(((d - at) / wide) ** 2)) * smoothstep(gaps, cut, cut + 0.12)
    for at, wide, cut, dark in ((7, 0.9, 0.22, 0.75), (14, 0.8, 0.4, 0.6), (22, 0.8, 0.55, 0.45)):
        rgb = mix(rgb, pm.P_HATCH, dark * ripple(at, wide, cut))
    rgb *= 1 - 0.2 * np.exp(-((np.minimum(d, 0) / 5) ** 2))[..., None] * (1 - wet)[..., None]
    rgb = mix(rgb, INK, 0.92 * smoothstep(1.7 - np.abs(d), 0, 1.0))
    return rgb, d


def waves(b: Brush, d: np.ndarray) -> None:
    """Little ink waves in open water."""
    for cy in range(d.shape[0] // 26):
        for cx in range(d.shape[1] // 36):
            if pm.hsh(cx, cy, 3) > 0.42:
                continue
            x = cx * 36 + (cy * 17) % 36 + pm.hsh(cx, cy, 4) * 12
            y = cy * 26 + 6 + pm.hsh(cx, cy, 5) * 12
            if y < d.shape[0] and x < d.shape[1] and d[int(y), int(x)] > 30:
                arc = [((x + t * 5) / P, (y + 2.4 * (1 - t * t)) / P) for t in np.linspace(-1, 1, 7)]
                b.line(arc, 0.55, pm.P_HATCH)


def age(rgb: np.ndarray, seed: int) -> np.ndarray:
    """Burnt edges, soft folds and the grain of the paper."""
    h, w = rgb.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    rng = np.random.default_rng(seed)
    rough = ndi.zoom(rng.random((h // 40 + 2, w // 40 + 2)), 40, order=3)[:h, :w]
    d = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) + (rough - 0.5) * 34
    rgb = mix(rgb, pm.BURNT, 0.62 * np.clip(1 - d / 110, 0, 1) ** 2)
    for at, across in [(k * 600, x) for k in range(1, w // 600 + 1)] + [(360, y)]:
        rgb = mix(rgb, (255, 250, 232), 0.16 * np.exp(-(((across - at) / 2.2) ** 2)))
        rgb = mix(rgb, pm.BURNT, 0.13 * np.exp(-(((across - at - 4) / 3.5) ** 2)))
    grain = ndi.gaussian_filter(rng.standard_normal((h, w)), 1.1) * 3 + ndi.gaussian_filter(rng.standard_normal((h, w)), (1, 7)) * 4
    return rgb * (1 + grain * 0.012)[..., None]


def to_image(rgb: np.ndarray) -> Image.Image:
    return Image.fromarray(np.clip(rgb, 0, 255).round().astype(np.uint8), 'RGB')


def paint(name: str, layout: dict) -> Image.Image:
    for fn in SPRITES:
        setattr(pm, fn.__name__, fn)  # paint_map's layouts now draw with these
    base, seed, layout_fn, features = pm.MAPS[name]
    m = pm.MapPainter(layout, base, seed)
    layout_fn(m)
    m.prepare_water()
    features(m)
    rgb, d = land_and_water(m)
    size = (m.W * K, m.H * K)
    sprites: list[tuple[float, object]] = sorted(m.sprites, key=lambda s: s[0])

    # Drawn once for the shadows and once, over them, for the things themselves.
    state = m.rng.getstate()
    shadows = Image.new('L', size, 0)
    ink = Image.new('RGB', size)
    b = Brush(ink, shadows)
    for _, draw in sprites:
        draw(b)  # type: ignore[operator]
    small = (m.W * P, m.H * P)
    shade = ndi.gaussian_filter(np.asarray(shadows.resize(small, Image.BOX), float) / 255, 1.6)
    rgb = mix(rgb, pm.lerp_c(INK, pm.BURNT, 0.4), shade * 0.75)
    m.rng.setstate(state)
    ink = to_image(rgb).resize(size, Image.BICUBIC)
    b = Brush(ink)
    waves(b, d)
    for _, draw in sprites:
        draw(b)  # type: ignore[operator]
    return to_image(age(np.asarray(ink.resize(small, Image.LANCZOS), float), seed))


def cave_mouth() -> Image.Image:
    """A rocky mound with a dark cave mouth, on transparency: 48x40 layout units at 4 pixels each."""
    global FADE
    old, FADE = FADE, 0.0
    big_k = 4
    img, mask = (Image.new('RGB', (48 * K * big_k, 40 * K * big_k), INK) for _ in range(2))

    class Large(Brush):
        def poly(self, pts, fill, line=0):
            super().poly([(x * big_k, y * big_k) for x, y in pts], fill, line * big_k)

        def line(self, pts, width, fill=INK):
            super().line([(x * big_k, y * big_k) for x, y in pts], width * big_k, fill)

    b, c = Large(img), pm.ROCK
    rocks = ((24, 16, 11, 9), (13.5, 23, 10.5, 10), (33.5, 21.5, 11.5, 11), (10, 30, 7.5, 6.5), (38.5, 30.5, 7, 6.5))
    for x, y, rx, ry in rocks:
        b.poly(blob(x, y, rx, ry, 0.05), fade(c[2]), 0.7)
    for x, y, rx, ry in rocks:
        b.poly(blob(x, y, rx, ry, 0.05), fade(c[2]))
        b.poly(blob(x - rx * 0.13, y - ry * 0.15, rx * 0.8, ry * 0.78, 0.06), fade(c[3]))
        b.poly(blob(x - rx * 0.27, y - ry * 0.32, rx * 0.5, ry * 0.45, 0.06), fade(c[4]))
        b.poly(blob(x - rx * 0.36, y - ry * 0.46, rx * 0.24, ry * 0.18, 0.06), fade(c[5]))
    moss = ((18, 9.4, 3.4), (22.4, 8, 3), (7, 17.6, 2.6), (36, 12, 3), (39.6, 14.2, 2.2))
    for x, y, r in moss:
        b.poly(blob(x, y, r, r * 0.55, 0.1), pm.hexc('#4f7832'))
        b.poly(blob(x - 0.4, y - 0.4, r * 0.65, r * 0.3, 0.1), pm.hexc('#7ba04a'))
    arch = lambda k: [(24 + 11 * k * math.cos(t), 37 - 18.5 * k * math.sin(t)) for t in np.linspace(0, math.pi, 30)]
    b.poly(arch(1.08), fade(c[1]), 0.5)
    b.poly(arch(1.0), pm.hexc('#2a2026'))
    b.poly(arch(0.8), pm.hexc('#1a141a'))
    b.poly(arch(0.55), pm.hexc('#0c0810'))
    for x, w, ln in ((17.5, 1.5, 4), (21.6, 1.3, 2.8), (26, 1.6, 4.6), (30.2, 1.2, 3)):
        top = 37 - 18.5 * math.sqrt(1 - ((x - 24) / 11) ** 2) - 0.6
        b.poly([(x - w, top), (x + w, top), (x + 0.2, top + ln)], fade(c[1]))
    FADE = old
    # Everything that was drawn on, and the holes in it, is solid.
    m = Large(mask)
    for x, y, rx, ry in rocks:
        m.poly(blob(x, y, rx, ry, 0.05), (255, 255, 255))
        m.d.line([(px * big_k * K, py * big_k * K) for px, py in (lambda q: [*q, q[0], q[1]])(blob(x, y, rx, ry, 0.05))],
                 fill=(255, 255, 255), width=round(1.4 * big_k * K), joint='curve')
    for x, y, r in moss:
        m.poly(blob(x, y, r, r * 0.55, 0.1), (255, 255, 255))
    m.poly(arch(1.1), (255, 255, 255))
    out = Image.merge('RGBA', (*img.split(), mask.convert('L')))
    return out.convert('RGBa').resize((192, 160), Image.LANCZOS).convert('RGBA')


def job(args: tuple[str, dict, bool]) -> str:
    name, layout, preview = args
    img = paint(name, layout)
    for old in OUT.glob(f'{name}-*.webp'):
        old.unlink()
    parts = -(-img.width // PART_W)
    w = -(-img.width // parts)
    for i in range(parts):
        img.crop((i * w, 0, min(img.width, (i + 1) * w), img.height)).save(OUT / f'{name}-{i}.webp', quality=88, method=6)
    if preview:
        img.save(pm.PREVIEW / f'{name}-smooth.png')
    return f'{name}: {img.width}x{img.height} in {parts} parts of {w}'


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('maps', nargs='*', help=f'maps to paint (default: all of {", ".join(pm.MAPS)})')
    ap.add_argument('--preview', action='store_true')
    args = ap.parse_args()
    if unknown := [n for n in args.maps if n not in pm.MAPS]:
        sys.exit(f'unknown map(s): {", ".join(unknown)}')
    layouts = pm.load_layout()
    with ProcessPoolExecutor(2) as pool:
        for line in pool.map(job, [(n, layouts[n], args.preview) for n in args.maps or pm.MAPS]):
            print(line)
    if not args.maps:
        cave_mouth().save(OUT / 'cave.webp', quality=92, method=6)


if __name__ == '__main__':
    main()
