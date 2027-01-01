#!/usr/bin/env python3
"""
Paints the passage maps (src/scenes/map/MapScene.ts) as pixel art in the style of an old
parchment map. All art is original and deterministic.

    python3 scripts/art/paint_map.py                   # every map, plus the cave mouth
    python3 scripts/art/paint_map.py egypt             # only this map
    python3 scripts/art/paint_map.py --preview         # also art/map-previews/<map>.png (2x)
    python3 scripts/art/paint_map.py --style painted   # full-colour version, to try out

Writes art/map-pixel/<map>.png and cave.png there. The game shows the smooth maps instead, which
paint_map_smooth.py draws from the layouts in this file: change a layout here, then run that. One painted pixel covers 2x2 world
pixels; the game scales the images up with nearest filtering. A map is painted 1000 world pixels
tall (the layout uses 720) so taller screens, like 4:3 tablets, still show land below it.

The look: aged paper with stains, folds and burnt edges; land drawn as faded colour washes;
trees, peaks and buildings faded and outlined in brown ink. Water is static: a pale wash, darker
where it is deep, with an ink coastline, ink hatching along the shore and small ink waves. The
painted style (`--style painted`, files end in -painted, not used by the game) keeps full colour,
with foam, beaches and wave glints.

Stop positions come from src/core/map/worldMap.ts (through map_layout.ts and vite-node), so
trees, peaks and buildings are kept off them. Trails, stops, names and labels are drawn by the
game on top. Needs Pillow; run from the repository so `npx vite-node` works.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import subprocess
import sys
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'art' / 'map-pixel'
PREVIEW = ROOT / 'art' / 'map-previews'

P = 2  # world pixels per painted pixel
PAINT_H = 1000  # world pixels painted, top down

Color = tuple[int, int, int]


def hexc(s: str) -> Color:
    s = s.lstrip('#')
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def ramp(*cs: str) -> list[Color]:
    return [hexc(c) for c in cs]


def lerp_c(a: Color, b: Color, f: float) -> Color:
    return (
        round(a[0] + (b[0] - a[0]) * f),
        round(a[1] + (b[1] - a[1]) * f),
        round(a[2] + (b[2] - a[2]) * f),
    )


def scale_c(c: Color, f: float) -> Color:
    return (round(c[0] * f), round(c[1] * f), round(c[2] * f))


BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def bayer(x: int, y: int) -> float:
    return (BAYER4[y & 3][x & 3] + 0.5) / 16


def shade(r: list[Color], t: float, x: int, y: int) -> Color:
    """Colour from a ramp for t in [0, 1], ordered-dithered between neighbouring tones."""
    t = min(max(t, 0.0), 1.0)
    v = t * (len(r) - 1)
    i = int(v)
    if i + 1 >= len(r):
        return r[-1]
    return r[i + 1] if v - i > bayer(x, y) else r[i]


def hsh(a: int, b: int, s: int) -> float:
    """Deterministic hash of two integers to [0, 1)."""
    n = (a * 374761393 + b * 668265263 + s * 982451653) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / 0x1000000


# ── Palette ───────────────────────────────────────────────────────────────────

LAND = {
    'grass': ramp('#3f6e2e', '#4c7d34', '#5b8c3a', '#6b9b41', '#7caa4a'),
    'lush': ramp('#2a5627', '#33662b', '#3d7630', '#488535', '#57963b'),
    'dry': ramp('#7d6b3c', '#8e7a44', '#9f8a4e', '#b09a5a', '#bfa867'),
    'plain': ramp('#a08852', '#ae965b', '#bca465', '#c8b16f', '#d3bd7b'),
    'rock': ramp('#695d50', '#786b5c', '#887a68', '#978974', '#a59781'),
    'scorch': ramp('#3a2a22', '#4a3428', '#5a3e2c', '#6a4830', '#7a5334'),
    'stony': ramp('#8c7458', '#9a8062', '#a88c6c', '#b49876', '#c0a480'),
    'sand': ramp('#c49e5e', '#cea967', '#d8b371', '#e0bd7b', '#e7c787'),
    'fertile': ramp('#4a7a30', '#568733', '#639438', '#71a13e', '#80ad46'),
    'farm': ramp('#6a8a38', '#789740', '#86a447', '#93af4f', '#a1ba58'),
}
# Deep to shallow.
WATER = ramp(
    '#173563', '#1c4172', '#224e83', '#295b93', '#3169a2', '#3b79b0', '#4a8bbd', '#5d9ec7', '#73b0d0'
)
FOAM = hexc('#e6f6f3')
RIPPLE = hexc('#a6d4df')
GLINT = hexc('#d2edf2')
WET_SAND = hexc('#b49c68')
BEACH = ramp('#d6c086', '#e0cb92', '#e8d59e')

OUTLINE = hexc('#2c2118')
TREE = ramp('#1f3f1c', '#295024', '#33622b', '#3f7432', '#4f873a', '#64993f')
EDEN_TREE = ramp('#1b3a1d', '#234b25', '#2d5e2b', '#397232', '#4a883a', '#64a046')
OLIVE = ramp('#3e4a32', '#4b5a3b', '#5a6b44', '#6b7d4f', '#7f915d')
PALM = ramp('#2f5222', '#3c6828', '#4c7e2f', '#5f9338')
TRUNK = hexc('#4a3220')
STONE = ramp('#4f4a47', '#625c57', '#777069', '#8d857c', '#a29a90')
ROCK = ramp('#3f352e', '#54483d', '#6b5c4d', '#82705e', '#998571', '#ad9a85')
SNOW = ramp('#a9b9c8', '#c8d5df', '#e6eef2', '#f8fbfc')
BRICK = ramp('#7a5434', '#946a42', '#ad8150', '#c39a62', '#d6b074')
SANDSTONE = ramp('#9c7a48', '#b59258', '#ccaa6a', '#dfc07e', '#ecd396')
# The parchment style (the default): an old hand-tinted map. Everything is faded toward the
# paper, drawn in brown ink, and the water is a pale wash with ink hatching along the coasts.
STYLE = 'parchment'
PAPER = ramp('#c8a96a', '#d2b578', '#dcc087', '#e4cb95', '#ecd6a3')
INK = hexc('#4a3220')
BURNT = hexc('#4a2a0c')
P_WATER = ramp('#557a80', '#62878b', '#709394', '#7f9f9e', '#8eaaa6', '#9eb5ad')  # deep to shallow
P_HATCH = hexc('#46666c')
_muted: dict[tuple[Color, float], Color] = {}


def muted(c: Color, k: float) -> Color:
    """Half-desaturated and faded toward the paper, like a colour wash on an old map."""
    key = (c, k)
    if key not in _muted:
        g = round((c[0] + c[1] + c[2]) / 3)
        _muted[key] = lerp_c(lerp_c(c, (g, g, g), 0.35), PAPER[2], k)
    return _muted[key]


WHITEWASH = ramp('#a89c88', '#c6baa4', '#ddd2bc', '#efe7d6', '#faf5ea')


# ── Smooth noise and masks, done by Pillow in C ───────────────────────────────


def noise(w: int, h: int, cell: int, seed: int, octaves: int = 3) -> list[float]:
    """Value noise in [0, 1]: random grids scaled up bicubically, blended over octaves."""
    rnd = random.Random(seed)
    acc: Image.Image | None = None
    weight = 1.0
    total = 0.0
    for _ in range(octaves):
        cw, ch = w // cell + 3, h // cell + 3
        small = Image.new('L', (cw, ch))
        small.putdata([rnd.randrange(256) for _ in range(cw * ch)])
        big = small.resize((cw * cell, ch * cell), Image.BICUBIC).crop((cell, cell, cell + w, cell + h))
        total += weight
        acc = big if acc is None else Image.blend(acc, big, weight / total)
        weight *= 0.5
        cell = max(2, cell // 2)
    assert acc is not None
    acc = ImageOps.autocontrast(acc, cutoff=1)
    return [v / 255 for v in flat(acc)]


def flat(img: Image.Image):
    """An L image's values, row by row (getdata is deprecated from Pillow 13)."""
    return img.get_flattened_data() if hasattr(img, 'get_flattened_data') else img.getdata()


def bits(img: Image.Image) -> list[bool]:
    return [v > 127 for v in flat(img)]


def catmull(pts: list[tuple[float, float]], n: int = 24) -> list[tuple[float, float]]:
    """Points along a Catmull-Rom spline through pts (like Phaser's Spline)."""
    q = [pts[0], *pts, pts[-1]]
    out: list[tuple[float, float]] = []
    for i in range(1, len(q) - 2):
        p0, p1, p2, p3 = q[i - 1], q[i], q[i + 1], q[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(
                tuple(  # type: ignore[arg-type]
                    0.5
                    * (
                        2 * p1[j]
                        + (-p0[j] + p2[j]) * t
                        + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                        + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3
                    )
                    for j in range(2)
                )
            )
    out.append(pts[-1])
    return out


# ── Canvas and sprite stamping ────────────────────────────────────────────────


class Canvas:
    def __init__(self, w: int, h: int):
        self.w, self.h = w, h
        self.px: list[Color] = [(0, 0, 0)] * (w * h)
        # Parchment style: sprites are faded toward the paper as they are drawn.
        self.mute = False

    def inside(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def put(self, x: int, y: int, c: Color) -> None:
        if self.mute:
            c = muted(c, 0.3)
        if self.inside(x, y):
            self.px[y * self.w + x] = c

    def get(self, x: int, y: int) -> Color:
        return self.px[y * self.w + x] if self.inside(x, y) else (0, 0, 0)

    def darken(self, x: int, y: int, f: float) -> None:
        if self.inside(x, y):
            self.px[y * self.w + x] = scale_c(self.px[y * self.w + x], f)

    def shadow(self, cx: float, cy: float, rx: float, ry: float, f: float = 0.72) -> None:
        """A soft-edged ground shadow: darker inside, dithered at the rim."""
        if STYLE == 'parchment':
            f = 1 - (1 - f) * 0.45
        for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
            for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
                d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2
                if d <= 1 and (d < 0.6 or bayer(x, y) > 0.5):
                    self.darken(x, y, f)

    def stamp(self, pts: dict[tuple[int, int], Color], outline: Color | None = OUTLINE) -> None:
        if STYLE == 'parchment' and outline is not None:
            outline = INK
        for (x, y), c in pts.items():
            self.put(x, y, c)
        if outline is None:
            return
        mute, self.mute = self.mute, False  # the ink outline stays dark
        for x, y in pts:
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n not in pts:
                    self.put(n[0], n[1], outline)
        self.mute = mute

    def image(self) -> Image.Image:
        img = Image.new('RGB', (self.w, self.h))
        img.putdata(self.px)
        return img


def ball(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    r: list[Color],
    top_only: bool = False,
    lift: float = 0.0,
) -> dict[tuple[int, int], Color]:
    """A shaded ellipse lit from the upper left (a tree crown, a hill, a dome)."""
    out: dict[tuple[int, int], Color] = {}
    for y in range(math.floor(cy - ry) - 1, math.ceil(cy + ry) + 2):
        for x in range(math.floor(cx - rx) - 1, math.ceil(cx + rx) + 2):
            nx = (x + 0.5 - cx) / rx
            ny = (y + 0.5 - cy) / ry
            d = nx * nx + ny * ny
            if d > 1 or (top_only and y + 0.5 > cy):
                continue
            nz = math.sqrt(1 - d)
            light = -0.5 * nx - 0.55 * ny + 0.67 * nz
            out[(x, y)] = shade(r, (light + 0.35) / 1.25 + lift, x, y)
    return out


def in_tri(px: float, py: float, a, b, c) -> bool:
    def s(p, q, r):
        return (p[0] - r[0]) * (q[1] - r[1]) - (q[0] - r[0]) * (p[1] - r[1])

    d1, d2, d3 = s((px, py), a, b), s((px, py), b, c), s((px, py), c, a)
    neg = d1 < 0 or d2 < 0 or d3 < 0
    pos = d1 > 0 or d2 > 0 or d3 > 0
    return not (neg and pos)


def tri_pts(a, b, c) -> list[tuple[int, int]]:
    xs = [a[0], b[0], c[0]]
    ys = [a[1], b[1], c[1]]
    out = []
    for y in range(math.floor(min(ys)), math.ceil(max(ys)) + 1):
        for x in range(math.floor(min(xs)), math.ceil(max(xs)) + 1):
            if in_tri(x + 0.5, y + 0.5, a, b, c):
                out.append((x, y))
    return out


# ── Sprites (painted pixel units; (x, y) is where the thing meets the ground) ─


def tree(cv: Canvas, x: float, y: float, s: float, tones: list[Color] = TREE) -> None:
    r = 3.2 + 1.6 * s
    cv.shadow(x + 1.5, y + 0.5, r * 1.05, r * 0.45)
    cv.put(round(x), round(y) - 1, TRUNK)
    cv.put(round(x), round(y), TRUNK)
    cv.stamp(ball(x + 0.5, y - r - 0.5, r, r * 0.92, tones))


def olive(cv: Canvas, x: float, y: float, s: float) -> None:
    r = 2.6 + 1.2 * s
    cv.shadow(x + 1.2, y + 0.5, r, r * 0.45)
    for dy in range(0, 3):
        cv.put(round(x), round(y) - dy, TRUNK)
    crown = ball(x - r * 0.4, y - r - 1.5, r * 0.8, r * 0.7, OLIVE)
    crown.update(ball(x + r * 0.45, y - r - 1, r * 0.75, r * 0.65, OLIVE))
    cv.stamp(crown)


def palm(cv: Canvas, x: float, y: float, s: float) -> None:
    h = round(6 + 3 * s)
    cv.shadow(x + 3, y + 0.5, 4, 1.4)
    lean = 1 if hsh(round(x), round(y), 9) > 0.5 else -1
    top = (x, y)
    for k in range(h):
        px = round(x + lean * (k * k) / (h * 2.5))
        cv.put(px, round(y) - k, TRUNK if k % 2 else hexc('#6a4a2c'))
        top = (px, round(y) - k)
    tx, ty = top
    for dx, dy in ((-4, 1), (-3, -1), (0, -3), (3, -1), (4, 1), (-2, 2), (2, 2)):
        steps = max(abs(dx), abs(dy))
        for i in range(1, steps + 1):
            fx = tx + round(dx * i / steps)
            fy = ty + round(dy * i / steps) + (1 if i == steps and abs(dx) > 2 else 0)
            cv.put(fx, fy, PALM[3] if dy < 0 or i < steps else PALM[1])
            cv.put(fx, fy + 1, PALM[0])
    cv.put(tx, ty, hexc('#4a3018'))


def bush(cv: Canvas, x: float, y: float, tones: list[Color]) -> None:
    """A lumpy shrub: three overlapping round clumps (one small ellipse reads as a square)."""
    cv.shadow(x + 1.5, y + 0.5, 4.5, 1.4)
    pts: dict[tuple[int, int], Color] = {}
    for dx, dy, r in ((-2, -2.2, 2.6), (2, -2.4, 2.5), (0, -4, 2.8)):
        pts.update(ball(x + dx + 0.5, y + dy + 0.5, r, r * 0.9, tones))
    cv.stamp(pts, scale_c(tones[0], 0.7))


def thorn(cv: Canvas, x: float, y: float) -> None:
    c = hexc('#4a3420')
    for dx, dy in ((0, 0), (-1, -1), (1, -1), (-2, -2), (2, -1), (0, -2), (1, -3)):
        cv.put(round(x) + dx, round(y) + dy, c)


def mountain(cv: Canvas, x: float, y: float, s: float, snow: bool = True) -> None:
    h = s * 1.3
    apex = (x, y - h)
    left, right = (x - s, y), (x + s, y)
    ridge_bottom = x + s * 0.18
    cv.shadow(x + s * 0.35, y, s * 1.05, s * 0.28, 0.65)
    pts: dict[tuple[int, int], Color] = {}
    for px, py in tri_pts(apex, left, right):
        f = (py + 0.5 - apex[1]) / h  # 0 at the peak, 1 at the base
        rx = apex[0] + (ridge_bottom - apex[0]) * f
        jag = hsh(px // 2, 0, 31) * 0.08
        lit = px + 0.5 < rx
        if snow and f < 0.3 + jag:
            c = shade(SNOW, 0.95 if lit else 0.25, px, py)
        else:
            c = shade(ROCK, (0.85 - 0.45 * f) if lit else (0.35 - 0.25 * f), px, py)
        pts[(px, py)] = c
    cv.stamp(pts)


def hill(cv: Canvas, x: float, y: float, s: float, tones: list[Color]) -> None:
    cv.stamp(ball(x, y, s, s * 0.6, tones, top_only=True, lift=0.08), scale_c(tones[0], 0.75))


def dune(cv: Canvas, x: float, y: float, s: float) -> None:
    """A crescent dune: a lit windward slope and a shaded slip face below the crest."""
    for py in range(round(y - s * 0.5), round(y) + 1):
        for px in range(round(x - s), round(x + s) + 1):
            nx = (px + 0.5 - x) / s
            ny = (py + 0.5 - y) / (s * 0.5)
            if nx * nx + ny * ny > 1:
                continue
            crest = y - s * 0.5 * math.sqrt(max(0.0, 1 - nx * nx)) * 0.35
            if py + 0.5 < crest:
                cv.put(px, py, shade(LAND['sand'], 0.95, px, py))
            else:
                cv.put(px, py, shade(LAND['sand'], 0.15, px, py))


def boulder(cv: Canvas, x: float, y: float, s: float) -> None:
    s = max(s, 2.6)  # smaller rounds off into a square
    cv.shadow(x + 1, y + 0.5, s + 1, s * 0.4)
    cv.stamp(ball(x, y - s * 0.5, s, s * 0.75, ROCK, lift=0.1))


def obelisk(cv: Canvas, x: float, y: float) -> None:
    cv.shadow(x + 4, y, 5, 1.2)
    pts: dict[tuple[int, int], Color] = {}
    for k in range(16):
        half = 2 if k < 13 else 1 if k < 15 else 0
        for dx in range(-half, half + 1):
            pts[(round(x) + dx, round(y) - k)] = shade(SANDSTONE, 0.85 if dx <= 0 else 0.25, round(x) + dx, k)
    pts[(round(x), round(y) - 16)] = hexc('#f0d070')
    cv.stamp(pts)


def hut(cv: Canvas, x: float, y: float, s: float) -> None:
    """A small flat-roofed mud-brick house."""
    w, h = round(6 + 4 * s), round(4 + 2 * s)
    cv.shadow(x + 3, y, w * 0.7, 1.5)
    pts: dict[tuple[int, int], Color] = {}
    x0 = round(x - w / 2)
    for py in range(round(y) - h, round(y)):
        for px in range(x0, x0 + w):
            pts[(px, py)] = shade(SANDSTONE, 0.3 if px >= x0 + w - 2 else 0.7, px, py)
    for px in range(x0 - 1, x0 + w + 1):
        pts[(px, round(y) - h - 1)] = SANDSTONE[4]
    pts[(x0 + 2, round(y) - 2)] = hexc('#3a2614')
    pts[(x0 + 2, round(y) - 1)] = hexc('#3a2614')
    cv.stamp(pts)


def reed(cv: Canvas, x: float, y: float) -> None:
    for dx, hgt in ((0, 4), (2, 3), (-2, 3)):
        for k in range(hgt):
            cv.put(round(x) + dx, round(y) - k, PALM[2] if k < hgt - 1 else hexc('#9a7a3c'))


def field(cv: Canvas, x: float, y: float, w: int, h: int, tones: list[Color], vertical: bool) -> None:
    hedge = scale_c(tones[0], 0.7)
    for py in range(round(y), round(y) + h):
        for px in range(round(x), round(x) + w):
            edge = py in (round(y), round(y) + h - 1) or px in (round(x), round(x) + w - 1)
            if edge:
                c = hedge
            else:
                k = (px if vertical else py) // 2
                c = tones[2] if k % 2 else tones[4]
            cv.put(px, py, c)


def tower(cv: Canvas, x: float, y: float) -> None:
    """The unfinished tower on the plain of Shinar: stepped tiers of brick and a ragged top."""
    cv.shadow(x + 10, y, 24, 5, 0.68)
    tiers = [(30, 7), (24, 7), (18, 7), (12, 6)]
    by = y
    pts: dict[tuple[int, int], Color] = {}
    for i, (w, h) in enumerate(tiers):
        for py in range(round(by - h), round(by)):
            for px in range(round(x - w / 2), round(x + w / 2)):
                front = px < x + w / 2 - 4
                mortar = (py - round(by)) % 3 == 0 or (px + (py // 3) * 2) % 5 == 0
                t = 0.75 if front else 0.3
                if mortar:
                    t -= 0.25
                pts[(px, py)] = shade(BRICK, t, px, py)
        # A dark doorway or stair on each tier.
        for py in range(round(by - 3), round(by)):
            pts[(round(x) - 1, py)] = BRICK[0]
            pts[(round(x), py)] = BRICK[0]
        by -= h
    # Ragged unfinished top.
    for px in range(round(x - 6), round(x + 6)):
        for k in range(int(hsh(px, 3, 41) * 4)):
            pts[(px, round(by) - 1 - k)] = shade(BRICK, 0.6, px, round(by) - k)
    cv.stamp(pts)
    # Scaffold poles.
    for px in (round(x - 8), round(x + 7)):
        for py in range(round(by) - 5, round(by) + 6):
            cv.put(px, py, hexc('#5a3a1e'))


def pyramid(cv: Canvas, x: float, y: float, s: float) -> None:
    h = s * 0.85
    apex = (x, y - h)
    cv.shadow(x + s * 0.6, y, s * 0.9, s * 0.2, 0.65)
    pts: dict[tuple[int, int], Color] = {}
    for px, py in tri_pts(apex, (x - s, y), (x + s, y)):
        lit = px + 0.5 < x + (py + 0.5 - apex[1]) / h * s * 0.25
        course = (py - round(apex[1])) % 3 == 0
        t = (0.85 if lit else 0.25) - (0.15 if course else 0)
        pts[(px, py)] = shade(SANDSTONE, t, px, py)
    cv.stamp(pts)


def granary(cv: Canvas, x: float, y: float) -> None:
    cv.shadow(x + 2, y, 7, 2)
    pts: dict[tuple[int, int], Color] = {}
    for py in range(round(y) - 6, round(y)):
        for px in range(round(x) - 5, round(x) + 6):
            pts[(px, py)] = shade(SANDSTONE, 0.7 if px < x + 3 else 0.3, px, py)
    pts.update(ball(x, y - 6, 5.5, 5, SANDSTONE, top_only=True, lift=0.05))
    pts[(round(x), round(y) - 1)] = hexc('#3a2614')
    pts[(round(x), round(y) - 2)] = hexc('#3a2614')
    cv.stamp(pts)


def tent(cv: Canvas, x: float, y: float) -> None:
    cv.shadow(x + 2, y, 7, 2)
    pts = {}
    for px, py in tri_pts((x, y - 7), (x - 7, y), (x + 7, y)):
        pts[(px, py)] = shade(ramp('#3a2a20', '#4d3a2a', '#644c36', '#7a5e42'), 0.8 if px < x else 0.25, px, py)
    for py in range(round(y) - 3, round(y)):
        pts[(round(x), py)] = hexc('#1e140e')
    cv.stamp(pts)


def prison(cv: Canvas, x: float, y: float) -> None:
    """A squat stone fort with barred windows."""
    cv.shadow(x + 4, y, 16, 3)
    pts: dict[tuple[int, int], Color] = {}
    w, h, d = 26, 12, 5
    for py in range(round(y) - h, round(y)):
        for px in range(round(x - w / 2), round(x + w / 2)):
            side = px >= round(x + w / 2) - d
            pts[(px, py)] = shade(STONE, 0.25 if side else 0.65 + (0.1 if (px + py // 3) % 4 else -0.15), px, py)
    for px in range(round(x - w / 2), round(x + w / 2)):
        if (px // 3) % 2 == 0:
            for k in range(1, 3):
                pts[(px, round(y) - h - k)] = shade(STONE, 0.8, px, round(y) - h - k)
    for wx in (round(x) - 8, round(x) - 1):
        for py in range(round(y) - 9, round(y) - 5):
            for px in range(wx, wx + 4):
                pts[(px, py)] = hexc('#1a1412') if px % 2 else STONE[3]
    for py in range(round(y) - 5, round(y)):
        for px in range(round(x) + 4, round(x) + 7):
            pts[(px, py)] = hexc('#2a1c14')
    cv.stamp(pts)


def house(cv: Canvas, x: float, y: float) -> None:
    """A great Egyptian house: whitewashed walls, a columned porch and a blue door."""
    cv.shadow(x + 6, y, 22, 4)
    pts: dict[tuple[int, int], Color] = {}
    w, h = 34, 14
    for py in range(round(y) - h, round(y)):
        for px in range(round(x - w / 2), round(x + w / 2)):
            side = px >= round(x + w / 2) - 6
            pts[(px, py)] = shade(WHITEWASH, 0.3 if side else 0.8, px, py)
    for py in range(round(y) - h - 3, round(y) - h):
        for px in range(round(x - w / 2) - 1, round(x + w / 2) + 1):
            pts[(px, py)] = shade(WHITEWASH, 1.0 if py == round(y) - h - 3 else 0.55, px, py)
    for cx in range(round(x - w / 2) + 3, round(x + w / 2) - 7, 5):
        for py in range(round(y) - h, round(y)):
            pts[(cx, py)] = WHITEWASH[1]
    for py in range(round(y) - 7, round(y)):
        for px in range(round(x) - 2, round(x) + 2):
            pts[(px, py)] = hexc('#2f5f9a') if px < round(x) + 1 else hexc('#24497a')
    # A red-and-gold band under the roof.
    for px in range(round(x - w / 2), round(x + w / 2)):
        pts[(px, round(y) - h)] = hexc('#b0442c') if (px // 2) % 2 else hexc('#d8a640')
    cv.stamp(pts)


def ark(cv: Canvas, x: float, y: float) -> None:
    pts: dict[tuple[int, int], Color] = {}
    wood = ramp('#4a2e18', '#5e3c20', '#76502c', '#8e6438')
    for py in range(round(y) - 4, round(y)):
        inset = round(y) - 1 - py == 0
        for px in range(round(x) - 9 + (2 if inset else 0), round(x) + 10 - (2 if inset else 0)):
            pts[(px, py)] = shade(wood, 0.7 if py < round(y) - 2 else 0.3, px, py)
    for py in range(round(y) - 7, round(y) - 4):
        for px in range(round(x) - 5, round(x) + 6):
            pts[(px, py)] = shade(wood, 0.9 if px < x + 2 else 0.4, px, py)
    pts[(round(x) - 1, round(y) - 6)] = hexc('#1e120a')
    pts[(round(x) + 2, round(y) - 6)] = hexc('#1e120a')
    cv.stamp(pts)


def ember_patch(cv: Canvas, x: float, y: float, r: float, seed: int) -> None:
    for py in range(round(y - r), round(y + r)):
        for px in range(round(x - r), round(x + r)):
            if hsh(px, py, seed) < 0.03 and (px - x) ** 2 + (py - y) ** 2 < r * r:
                cv.put(px, py, hexc('#e0702c') if hsh(px, py, seed + 1) < 0.5 else hexc('#f4b040'))


GLYPH_N = ['1001', '1101', '1011', '1001', '1001']


def compass(cv: Canvas, x: float, y: float) -> None:
    """An eight-point compass rose, painted onto the map, with an N above it."""
    ring = {}
    for py in range(round(y) - 17, round(y) + 18):
        for px in range(round(x) - 17, round(x) + 18):
            d = math.hypot(px + 0.5 - x, py + 0.5 - y)
            if 14.5 <= d <= 16:
                ring[(px, py)] = hexc('#e8d6a0') if px + py < x + y else hexc('#a88850')
    cv.stamp(ring)
    pts: dict[tuple[int, int], Color] = {}
    gold, dark = ramp('#c89a40', '#e8c060'), ramp('#6a4a22', '#8a6430')
    for ang, ln, wd in [(a * math.pi / 4, 9 if a % 2 else 19, 3) for a in range(8)]:
        tip = (x + math.sin(ang) * ln, y - math.cos(ang) * ln)
        side = (math.cos(ang) * wd, math.sin(ang) * wd)
        a = (x + side[0], y + side[1])
        b = (x - side[0], y - side[1])
        for p in tri_pts(tip, (x, y), a):
            pts[p] = gold[1] if ang < math.pi else dark[1]
        for p in tri_pts(tip, (x, y), b):
            pts[p] = dark[0] if ang < math.pi else gold[0]
    for p in tri_pts((x, y - 19), (x, y), (x - 3, y)):
        pts[p] = hexc('#b0302a')
    for p in tri_pts((x, y - 19), (x, y), (x + 3, y)):
        pts[p] = hexc('#7a1e1a')
    cv.stamp(pts)
    n = {}
    for j, row in enumerate(GLYPH_N):
        for i, ch in enumerate(row):
            if ch == '1':
                n[(round(x) - 2 + i, round(y) - 27 + j)] = hexc('#f4e6bc')
    cv.stamp(n)


# ── A map ─────────────────────────────────────────────────────────────────────


class MapPainter:
    def __init__(self, layout: dict, base: str, seed: int):
        self.id = layout['id']
        self.W = layout['width'] // P
        self.H = PAINT_H // P
        self.base = base
        self.rng = random.Random(seed)
        self.seed = seed
        self.stops = [(x / P, y / P) for x, y in layout['stops']]
        self.labels = [(x / P, y / P) for x, y in layout['regions']]
        self.roads = [(x / P, y / P) for x, y in layout['roads']]
        self.seas = Image.new('L', (self.W, self.H), 0)
        self.rivers = Image.new('L', (self.W, self.H), 0)
        self.biomes: list[tuple[str, Image.Image]] = []
        self.sprites: list[tuple[float, Callable[[Canvas], None]]] = []

    # Layout helpers take world coordinates.

    def sea(self, cx: float, cy: float, rx: float, ry: float) -> None:
        ImageDraw.Draw(self.seas).ellipse(
            ((cx - rx) / P, (cy - ry) / P, (cx + rx) / P, (cy + ry) / P), fill=255
        )

    def pool(self, cx: float, cy: float, rx: float, ry: float) -> None:
        """A small pond with a smooth shore (too small for the sea's ragged coast)."""
        ImageDraw.Draw(self.rivers).ellipse(
            ((cx - rx) / P, (cy - ry) / P, (cx + rx) / P, (cy + ry) / P), fill=255
        )

    def river(self, width: float, *pts: tuple[float, float]) -> None:
        line = [(x / P, y / P) for x, y in catmull(list(pts))]
        ImageDraw.Draw(self.rivers).line(line, fill=255, width=max(2, round(width / P)), joint='curve')

    def biome(self, name: str, cx: float, cy: float, rx: float, ry: float) -> None:
        img = Image.new('L', (self.W, self.H), 0)
        ImageDraw.Draw(img).ellipse(((cx - rx) / P, (cy - ry) / P, (cx + rx) / P, (cy + ry) / P), fill=255)
        self.biomes.append((name, img))

    def river_banks(self, name: str, spread: float) -> None:
        size = round(spread / P) | 1
        self.biomes.append((name, self.rivers.filter(ImageFilter.MaxFilter(min(size, 31)))))

    def add(self, x: float, y: float, fn: Callable[[Canvas, float, float], None]) -> None:
        """Queues a sprite at world (x, y); sprites are drawn back to front."""
        px, py = x / P, y / P
        self.sprites.append((py, lambda cv: fn(cv, px, py)))

    def clear(self, x: float, y: float, r: float) -> bool:
        """True if world (x, y) is at least r from every stop and label; big things (r >= 34) also
        keep off the roads."""
        px, py = x / P, y / P
        rr = r / P
        for sx, sy in self.stops:
            # Stops have a name plate under them, so keep a taller clearing below.
            dy = py - sy
            if (px - sx) ** 2 + (dy * (0.6 if dy > 0 else 1)) ** 2 < rr * rr:
                return False
        for lx, ly in self.labels:
            if abs(px - lx) < 120 / P + rr / 2 and abs(py - ly) < 22 / P + rr / 3:
                return False
        if r >= 34:
            road = max(14, r * 0.45) / P
            for qx, qy in self.roads:
                if abs(px - qx) < road and abs(py - qy) < road:
                    return False
        return True

    def scatter(
        self,
        n: int,
        box: tuple[float, float, float, float],
        fn: Callable[[Canvas, float, float], None],
        r: float = 30,
        dry: bool = True,
        where: Callable[[float, float], bool] | None = None,
    ) -> None:
        x0, y0, x1, y1 = box
        for _ in range(n):
            x = x0 + self.rng.random() * (x1 - x0)
            y = y0 + self.rng.random() * (y1 - y0)
            if not self.clear(x, y, r):
                continue
            if where and not where(x, y):
                continue
            if dry and self.is_water(x, y, 6):
                continue
            self.add(x, y, fn)

    # Water lookups (valid once render() has built the masks).

    def is_water(self, x: float, y: float, margin: float = 0) -> bool:
        px, py = round(x / P), round(y / P)
        m = round(margin / P)
        for dx, dy in ((0, 0), (m, 0), (-m, 0), (0, m), (0, -m)):
            qx, qy = px + dx, py + dy
            if 0 <= qx < self.W and 0 <= qy < self.H and self._wet[qy * self.W + qx]:
                return True
        return False

    def is_green(self, x: float, y: float) -> bool:
        px, py = round(x / P), round(y / P)
        if not (0 <= px < self.W and 0 <= py < self.H):
            return False
        return any(
            name in ('grass', 'farm', 'fertile') and img.getpixel((px, py)) > 127 for name, img in self.biomes
        )

    def prepare_water(self) -> None:
        W, H = self.W, self.H
        coast = noise(W, H, 36, self.seed + 1, 4)
        soft = self.seas.filter(ImageFilter.GaussianBlur(12))
        bank = noise(W, H, 8, self.seed + 4, 2)
        river = self.rivers.filter(ImageFilter.GaussianBlur(1))
        shaped = Image.new('L', (W, H))
        shaped.putdata(
            [
                255 if (v > 24 and v + (j - 0.5) * 300 > 128) or r + (b - 0.5) * 70 > 128 else 0
                for v, j, r, b in zip(flat(soft), coast, flat(river), bank)
            ]
        )
        self.water_img = shaped
        self._wet = bits(shaped)

    def age(self, cv: Canvas) -> None:
        """Burnt edges and fold creases, for the parchment style."""
        W, H = self.W, self.H
        edge = 55
        for y in range(H):
            for x in range(W):
                d = min(x, W - 1 - x, y, H - 1 - y)
                i = y * W + x
                if d < edge:
                    f = (1 - d / edge) ** 2
                    steps = f * 4
                    level = int(steps) + (1 if steps - int(steps) > bayer(x, y) else 0)
                    if level:
                        cv.px[i] = lerp_c(cv.px[i], BURNT, 0.17 * level)
                if (x % 300 == 0 and x) or y == 180:
                    cv.px[i] = lerp_c(cv.px[i], (255, 255, 255), 0.14)
                elif (x % 300 == 1 and x > 1) or y == 181:
                    cv.px[i] = lerp_c(cv.px[i], BURNT, 0.1)

    def render(self, features: Callable[['MapPainter'], None]) -> Image.Image:
        W, H = self.W, self.H
        self.prepare_water()
        features(self)
        cv = Canvas(W, H)

        wet = self._wet
        e1 = bits(self.water_img.filter(ImageFilter.MinFilter(3)))
        e3 = bits(self.water_img.filter(ImageFilter.MinFilter(7)))
        e4 = bits(self.water_img.filter(ImageFilter.MinFilter(9)))
        d1 = bits(self.water_img.filter(ImageFilter.MaxFilter(3)))
        d2 = bits(self.water_img.filter(ImageFilter.MaxFilter(5)))
        depth = [v / 255 for v in flat(self.water_img.filter(ImageFilter.GaussianBlur(16)))]
        tone = noise(W, H, 40, self.seed + 2, 4)
        ripple_n = noise(W, H, 6, self.seed + 3, 1)

        # Biomes: each claims pixels where its blurred, jittered mask beats the base land.
        names = [self.base]
        weights: list[list[float]] = []
        for k, (name, img) in enumerate(self.biomes):
            names.append(name)
            blur = flat(img.filter(ImageFilter.GaussianBlur(14)))
            jit = noise(W, H, 16, self.seed + 10 + k, 4)
            weights.append([b / 255 + (j - 0.5) * 0.8 for b, j in zip(blur, jit)])
        ramps = [LAND[n] for n in names]
        parch = STYLE == 'parchment'
        if parch:
            ramps = [PAPER] + [[muted(c, 0.6) for c in LAND[n]] for n in names[1:]]
            e6 = bits(self.water_img.filter(ImageFilter.MinFilter(13)))
            e7 = bits(self.water_img.filter(ImageFilter.MinFilter(15)))
            e9 = bits(self.water_img.filter(ImageFilter.MinFilter(19)))
            stain = noise(W, H, 70, self.seed + 5, 3)

        for y in range(H):
            for x in range(W):
                i = y * W + x
                if parch and wet[i]:
                    if not e1[i]:
                        cv.px[i] = INK
                        continue
                    t = min(1.0, max(0.0, (depth[i] - 0.45) / 0.55))
                    c = shade(P_WATER, (1 - t) * 0.8 + 0.2 * (tone[i] - 0.5) + 0.15, x, y)
                    # Ink hatching that follows the coast, broken here and there.
                    if (e3[i] and not e4[i] and ripple_n[i] > 0.25) or (e6[i] and not e7[i] and ripple_n[i] > 0.5):
                        c = P_HATCH
                    elif e9[i]:
                        # Little ink waves in open water.
                        cy = y // 9
                        off = (cy * 7) % 13
                        cx = (x + off) // 13
                        if hsh(cx, cy, 3) < 0.4:
                            gx = cx * 13 - off + 3 + int(hsh(cx, cy, 4) * 4)
                            gy = cy * 9 + 3 + int(hsh(cx, cy, 5) * 3)
                            if (y == gy and x in (gx, gx + 4)) or (y == gy + 1 and gx + 1 <= x <= gx + 3):
                                c = P_HATCH
                    cv.px[i] = c
                    continue
                if wet[i]:
                    if not e1[i]:
                        cv.px[i] = FOAM if bayer(x, y) < 0.75 else RIPPLE
                        continue
                    t = min(1.0, max(0.0, (depth[i] - 0.45) / 0.55))
                    u = 1 - t
                    c = shade(WATER, u * 0.85 + 0.22 * (tone[i] - 0.5) + 0.05, x, y)
                    if e3[i] and not e4[i] and ripple_n[i] > 0.35:
                        c = lerp_c(c, RIPPLE, 0.55)
                    elif e4[i]:
                        # Wave glints: short light dashes with a dark line under them.
                        cy = y // 7
                        off = (cy * 5) % 11
                        cx = (x + off) // 11
                        if hsh(cx, cy, 3) < 0.45:
                            gx = cx * 11 - off + 2 + int(hsh(cx, cy, 4) * 5)
                            gy = cy * 7 + 2 + int(hsh(cx, cy, 5) * 3)
                            ln = 3 + int(hsh(cx, cy, 6) * 2)
                            if y == gy and gx <= x < gx + ln:
                                c = lerp_c(c, GLINT, 0.5)
                            elif y == gy + 1 and gx + 1 <= x < gx + ln + 1:
                                c = lerp_c(c, WATER[0], 0.35)
                    cv.px[i] = c
                    continue
                if d1[i] and not parch:
                    cv.px[i] = WET_SAND
                    continue
                if d2[i] and not parch:
                    cv.px[i] = shade(BEACH, tone[i], x, y)
                    continue
                best, bw = 0, 0.5
                for k in range(len(weights)):
                    w = weights[k][i]
                    if w > bw:
                        best, bw = k + 1, w
                r = ramps[best]
                c = shade(r, tone[i] * 0.6 + 0.2, x, y)
                if parch:
                    # Stains, and a few ink specks.
                    st = stain[i]
                    if st > 0.62 and (st - 0.62) * 3 > bayer(x, y):
                        c = lerp_c(c, BURNT, 0.12)
                    if hsh(x, y, 7) < 0.003:
                        c = lerp_c(c, INK, 0.5)
                    cv.px[i] = c
                    continue
                # Tufts: a light pixel over a dark one, scattered.
                if hsh(x, y, 7) < 0.012:
                    c = r[-1]
                elif hsh(x, y - 1, 7) < 0.012:
                    c = r[0]
                elif names[best] == 'lush' and hsh(x, y, 8) < 0.004:
                    c = (hexc('#f2e6a0'), hexc('#e8a0b8'), hexc('#f4f4ec'))[int(hsh(x, y, 9) * 3)]
                cv.px[i] = c

        cv.mute = parch
        for _, draw in sorted(self.sprites, key=lambda s: s[0]):
            draw(cv)
        cv.mute = False

        if STYLE == 'parchment':
            self.age(cv)
            return cv.image()
        # Darker ends and top, like the worn edge of a map.
        edge = 34
        for y in range(H):
            for x in range(W):
                d = min(x, W - 1 - x, y)
                if d < edge:
                    f = (1 - d / edge) ** 2
                    steps = f * 3
                    level = int(steps) + (1 if steps - int(steps) > bayer(x, y) else 0)
                    if level:
                        cv.darken(x, y, 1 - 0.13 * level)
        return cv.image()


# ── Genesis and Joseph ──────────────────────────────────────────────────────────────


def genesis(m: MapPainter) -> None:
    r = m.rng
    grass = LAND['grass']
    # Hills scattered over the open grass, away from Eden's forest.
    m.scatter(90, (700, 60, 4150, 960), lambda cv, x, y: hill(cv, x, y, 5 + r.random() * 4, grass), 34)
    # Eden: a dense, varied forest around the rivers.
    m.scatter(
        420,
        (1080, 120, 1980, 700),
        lambda cv, x, y: tree(cv, x, y, r.random(), EDEN_TREE if r.random() < 0.6 else TREE),
        30,
        where=lambda x, y: ((x - 1500) / 470) ** 2 + ((y - 410) / 300) ** 2 < 1,
    )
    # Woods dotted around the rest of the land.
    for cx, cy, n in ((900, 160, 30), (760, 640, 26), (2460, 80, 24), (3600, 80, 18), (4050, 520, 26), (1200, 860, 40), (2500, 880, 30)):
        m.scatter(n, (cx - 160, cy - 90, cx + 160, cy + 90), lambda cv, x, y: tree(cv, x, y, r.random() * 0.7), 30)
    m.scatter(160, (700, 40, 4150, 980), lambda cv, x, y: tree(cv, x, y, r.random() * 0.6), 34,
              where=lambda x, y: not (1000 < x < 2000 and 100 < y < 720))
    # The wilderness east of Eden: thorns and scrub.
    m.scatter(90, (1990, 380, 2330, 700), lambda cv, x, y: thorn(cv, x, y), 26)
    m.scatter(30, (1990, 380, 2330, 700), lambda cv, x, y: bush(cv, x, y, LAND['dry']), 26)
    # Ararat: a range of snowy peaks, the ark resting on one of them.
    peaks = []
    for _ in range(26):
        x = 3170 + r.random() * 720
        y = 470 + r.random() * 120
        peaks.append((x, y, 22 + r.random() * 18))
    for x, y, s in peaks:
        if m.clear(x, y, 70):
            m.add(x, y, lambda cv, px, py, s=s: mountain(cv, px, py, s))
    def ararat(cv: Canvas, x: float, y: float) -> None:
        mountain(cv, x, y, 34)
        ark(cv, x, y - 34 * 1.3 + 5)

    m.add(3560, 600, ararat)
    # Shinar: brick fields and the unfinished tower.
    m.add(2590, 610, lambda cv, x, y: tower(cv, x, y))
    for fx, fy in ((2480, 680), (2760, 700), (2900, 690), (2780, 610)):
        if m.clear(fx, fy, 40):
            m.add(fx, fy, lambda cv, x, y: field(cv, x - 8, y - 6, 16 + int(r.random() * 8), 10, LAND['plain'], r.random() < 0.5))
    # The ash of the cities of the plain, beyond Zoar.
    m.add(3150, 690, lambda cv, x, y: ember_patch(cv, x, y, 26, 5))
    # Reeds along the banks of Eden's rivers.
    m.scatter(160, (1250, 0, 1800, 720), lambda cv, x, y: reed(cv, x, y), 30, dry=False,
              where=lambda x, y: m.is_water(x + 10, y, 0) and not m.is_water(x, y, 0))
    # Boulders and meadow flowers here and there.
    m.scatter(50, (700, 40, 4150, 980), lambda cv, x, y: boulder(cv, x, y, 1.5 + r.random() * 1.5), 30)
    m.add(560, 630, lambda cv, x, y: compass(cv, x, y))


def genesis_layout(m: MapPainter) -> None:
    # The Deep, where creation begins.
    m.sea(160, 330, 480, 430)
    m.sea(420, 150, 210, 120)
    m.sea(400, 640, 230, 150)
    # The flood waters on Noah's way.
    m.sea(3000, 250, 300, 160)
    m.sea(2840, 300, 160, 110)
    m.sea(3220, 190, 170, 100)
    m.river(18, (1400, -20), (1370, 160), (1450, 300), (1400, 450), (1480, 720), (1440, 1000))
    m.river(12, (1450, 300), (1560, 260), (1700, 280), (1760, 200), (1840, 40))
    m.river(10, (1400, 450), (1280, 520), (1180, 600), (1000, 760))
    m.biome('lush', 1500, 410, 520, 330)
    m.biome('dry', 2160, 540, 230, 200)
    m.biome('plain', 2760, 660, 470, 170)
    m.biome('rock', 3530, 540, 420, 110)
    m.biome('scorch', 3150, 690, 70, 40)


def egypt(m: MapPainter) -> None:
    r = m.rng
    # Canaan: green hills with olive groves and Jacob's tents.
    m.scatter(70, (60, 40, 700, 330), lambda cv, x, y: olive(cv, x, y, r.random()), 30)
    m.scatter(20, (60, 40, 700, 330), lambda cv, x, y: hill(cv, x, y, 5 + r.random() * 3, LAND['grass']), 34)
    m.add(540, 380, lambda cv, x, y: tent(cv, x, y))
    m.add(585, 395, lambda cv, x, y: tent(cv, x, y))
    # The road south: dunes, with palms at an oasis.
    m.scatter(80, (700, 40, 2150, 340), lambda cv, x, y: dune(cv, x, y, 6 + r.random() * 6), 30)
    m.scatter(60, (2400, 40, 4650, 340), lambda cv, x, y: dune(cv, x, y, 6 + r.random() * 6), 30)
    m.scatter(30, (2900, 760, 4650, 980), lambda cv, x, y: dune(cv, x, y, 6 + r.random() * 6), 30)
    m.scatter(14, (1100, 60, 1350, 200), lambda cv, x, y: palm(cv, x, y, r.random()), 30)
    # The prison: a stone fort.
    m.add(1680, 408, lambda cv, x, y: prison(cv, x, y))
    # The Nile: reeds and palms along its green banks; pyramids on the far bank.
    m.scatter(160, (2120, 0, 2480, 1000), lambda cv, x, y: reed(cv, x, y), 24, dry=False,
              where=lambda x, y: m.is_water(x + 8, y, 0) != m.is_water(x - 8, y, 0) and not m.is_water(x, y, 0))
    m.scatter(40, (2080, 0, 2540, 1000), lambda cv, x, y: palm(cv, x, y, r.random()), 30)
    for x, y, s in ((2640, 430, 22), (2720, 440, 16), (2590, 446, 11)):
        m.add(x, y, lambda cv, px, py, s=s: pyramid(cv, px, py, s))
    # The storehouses.
    for i in range(10):
        gx, gy = 3420 + (i % 5) * 44, 412 + (i // 5) * 26
        if m.clear(gx, gy, 24):
            m.add(gx, gy, lambda cv, x, y: granary(cv, x, y))
    # Joseph's house, with palms in its garden.
    m.add(4380, 420, lambda cv, x, y: house(cv, x, y))
    for px, py in ((4320, 424), (4450, 422), (4470, 410)):
        m.add(px, py, lambda cv, x, y: palm(cv, x, y, 0.6))
    # Goshen: fields and trees along the canals.
    for _ in range(70):
        fx = 120 + r.random() * 1950
        fy = 470 + r.random() * 470
        if ((fx - 1100) / 1000) ** 2 + ((fy - 640) / 260) ** 2 < 1 and m.clear(fx, fy, 40) and not m.is_water(fx, fy, 24):
            w, h = 14 + int(r.random() * 14), 8 + int(r.random() * 8)
            v = r.random() < 0.5
            m.add(fx, fy, lambda cv, x, y, w=w, h=h, v=v: field(cv, x - w / 2, y - h / 2, w, h, LAND['farm'], v))
    m.scatter(70, (100, 440, 2100, 980), lambda cv, x, y: tree(cv, x, y, r.random() * 0.5), 30,
              where=lambda x, y: ((x - 1100) / 1000) ** 2 + ((y - 640) / 260) ** 2 < 1.2)
    # East of the Nile: a canal to the storehouses, with fields and a town along it.
    for _ in range(40):
        fx = 2450 + r.random() * 1500
        fy = 600 + r.random() * 180
        if m.clear(fx, fy, 40) and not m.is_water(fx, fy, 20) and m.is_green(fx, fy):
            w, h = 12 + int(r.random() * 12), 8 + int(r.random() * 6)
            v = r.random() < 0.5
            m.add(fx, fy, lambda cv, x, y, w=w, h=h, v=v: field(cv, x - w / 2, y - h / 2, w, h, LAND['farm'], v))
    m.scatter(40, (2480, 640, 3000, 800), lambda cv, x, y: hut(cv, x, y, r.random()), 26)
    m.scatter(24, (2450, 600, 3950, 820), lambda cv, x, y: palm(cv, x, y, r.random()), 30)
    for x, y in ((2790, 420), (4250, 424)):
        m.add(x, y, lambda cv, px, py: obelisk(cv, px, py))
    # Oases with palms.
    for ox, oy in ((3020, 110), (4120, 860), (1480, 320)):
        m.scatter(12, (ox - 120, oy - 80, ox + 120, oy + 80), lambda cv, x, y: palm(cv, x, y, r.random()), 26)
    # Rocky ridges and scrub in the desert.
    m.scatter(40, (3500, 20, 4650, 130), lambda cv, x, y: boulder(cv, x, y, 2 + r.random() * 2), 28)
    for _ in range(14):
        x, y = 4250 + r.random() * 400, 800 + r.random() * 150
        if m.clear(x, y, 60):
            s = 14 + r.random() * 10
            m.add(x, y, lambda cv, px, py, s=s: mountain(cv, px, py, s, snow=False))
    m.scatter(60, (700, 20, 4650, 980), lambda cv, x, y: bush(cv, x, y, LAND['dry']), 26,
              where=lambda x, y: not m.is_green(x, y))
    m.scatter(30, (700, 20, 4650, 980), lambda cv, x, y: boulder(cv, x, y, 1.5 + r.random() * 1.5), 26,
              where=lambda x, y: not m.is_green(x, y))
    m.add(4560, 630, lambda cv, x, y: compass(cv, x, y))


def egypt_layout(m: MapPainter) -> None:
    m.river(52, (2240, -20), (2320, 160), (2260, 330), (2360, 520), (2300, 720), (2340, 1000))
    m.river(14, (2310, 640), (1700, 660), (1100, 630), (400, 670), (-20, 650))
    m.river(10, (1700, 660), (1600, 800), (1500, 1000))
    m.river(12, (2330, 690), (2800, 720), (3300, 690), (3700, 720), (3950, 690))
    m.sea(1120, 990, 500, 90)  # the delta's lagoons at the bottom
    m.pool(3020, 110, 50, 26)  # oases
    m.pool(4120, 860, 64, 32)
    m.pool(1480, 320, 40, 20)
    m.biome('grass', 330, 190, 420, 260)
    m.river_banks('fertile', 90)
    m.biome('farm', 1100, 640, 1020, 280)
    m.biome('farm', 3150, 700, 820, 110)
    m.biome('stony', 4050, 70, 620, 70)
    m.biome('stony', 4450, 880, 260, 120)

# ── The Gospel of John: three maps ────────────────────────────────────────────


def john_town(m: MapPainter, x: float, y: float, n: int, w: float = 130, h: float = 60) -> None:
    """A town of small houses round (x, y)."""
    r = m.rng
    m.scatter(n, (x - w, y - h, x + w, y + h), lambda cv, a, b: hut(cv, a, b, r.random()), 24)


def john_country(m: MapPainter, width: int) -> None:
    """Olives, hills, trees and stones over the whole land, thinner where it is dry."""
    r = m.rng
    m.scatter(150, (60, 30, width - 60, 980), lambda cv, x, y: olive(cv, x, y, r.random()), 30, where=lambda x, y: m.is_green(x, y))
    m.scatter(110, (60, 30, width - 60, 980), lambda cv, x, y: tree(cv, x, y, r.random() * 0.6), 32, where=lambda x, y: m.is_green(x, y))
    m.scatter(80, (60, 30, width - 60, 980), lambda cv, x, y: hill(cv, x, y, 5 + r.random() * 4, LAND['grass']), 34)
    m.scatter(60, (60, 30, width - 60, 980), lambda cv, x, y: bush(cv, x, y, LAND['dry']), 26, where=lambda x, y: not m.is_green(x, y))
    m.scatter(60, (60, 30, width - 60, 980), lambda cv, x, y: boulder(cv, x, y, 1.5 + r.random() * 1.8), 28)


def john_range(m: MapPainter, x0: float, x1: float, y0: float, y1: float, n: int) -> None:
    r = m.rng
    for _ in range(n):
        x, y, s = x0 + r.random() * (x1 - x0), y0 + r.random() * (y1 - y0), 14 + r.random() * 12
        if m.clear(x, y, 56):
            m.add(x, y, lambda cv, px, py, s=s: mountain(cv, px, py, s, snow=False))


def john_1_layout(m: MapPainter) -> None:
    m.river(20, (330, -20), (380, 160), (320, 330), (390, 450), (430, 700), (520, 800))  # the Jordan
    m.sea(800, 860, 520, 150)  # the Sea of Galilee
    m.biome('lush', 420, 330, 220, 260)
    m.biome('dry', 2050, 200, 520, 200)
    m.biome('farm', 3330, 330, 420, 230)
    m.biome('stony', 2450, 850, 520, 150)
    m.river_banks('fertile', 60)


def john_1(m: MapPainter) -> None:
    r = m.rng
    john_town(m, 1130, 420, 14)  # Cana
    john_town(m, 2060, 425, 26, 210, 50)  # Jerusalem
    m.add(2060, 345, lambda cv, x, y: house(cv, x, y))  # the temple
    for _ in range(30):  # Samaria's harvest fields
        fx, fy = 3000 + r.random() * 640, 320 + r.random() * 190
        if m.clear(fx, fy, 40):
            m.add(fx, fy, lambda cv, x, y: field(cv, x - 9, y - 6, 18, 11, LAND['farm'], x % 2 < 1))
    m.scatter(120, (240, 0, 620, 800), lambda cv, x, y: reed(cv, x, y), 24, dry=False,
              where=lambda x, y: m.is_water(x + 8, y, 0) != m.is_water(x - 8, y, 0) and not m.is_water(x, y, 0))
    m.scatter(24, (240, 40, 620, 700), lambda cv, x, y: palm(cv, x, y, r.random()), 30)
    john_range(m, 1450, 1800, 340, 430, 12)
    john_range(m, 2100, 3000, 700, 960, 26)
    john_country(m, 3900)
    m.add(3700, 700, lambda cv, x, y: compass(cv, x, y))


def john_2_layout(m: MapPainter) -> None:
    m.pool(2480, 445, 74, 26)  # the pool of Siloam
    m.river(18, (3760, -20), (3700, 200), (3790, 420), (3740, 700), (3800, 1000))  # the Jordan
    m.biome('dry', 1000, 330, 620, 230)
    m.biome('grass', 3370, 330, 330, 220)
    m.biome('lush', 2300, 760, 520, 180)
    m.biome('stony', 1500, 900, 420, 120)


def john_2(m: MapPainter) -> None:
    r = m.rng
    john_town(m, 1000, 430, 34, 320, 50)  # Jerusalem round the temple
    m.add(1000, 340, lambda cv, x, y: house(cv, x, y))  # the temple
    john_town(m, 2480, 340, 10, 150, 30)
    john_town(m, 2300, 740, 16, 170, 50)  # Bethany
    m.scatter(60, (450, 640, 1400, 800), lambda cv, x, y: palm(cv, x, y, r.random()), 28)  # palms on the road in
    m.scatter(70, (1700, 660, 2900, 940), lambda cv, x, y: olive(cv, x, y, r.random()), 28)
    john_range(m, 1500, 2100, 340, 430, 14)
    john_range(m, 3000, 3600, 720, 950, 18)
    john_country(m, 3900)
    m.add(3480, 660, lambda cv, x, y: compass(cv, x, y))


def john_3_layout(m: MapPainter) -> None:
    m.sea(420, 880, 460, 160)  # the Sea of Galilee (Tiberias)
    m.river(9, (3180, -20), (3150, 200), (3220, 400), (3170, 700), (3230, 1000))  # the brook Kidron
    m.biome('dry', 900, 330, 600, 220)
    m.biome('farm', 2000, 330, 430, 220)
    m.biome('lush', 3600, 330, 380, 260)
    m.biome('scorch', 2700, 760, 260, 110)
    m.biome('lush', 1650, 760, 380, 150)


def john_3(m: MapPainter) -> None:
    r = m.rng
    john_town(m, 900, 430, 32, 330, 50)
    m.add(900, 335, lambda cv, x, y: house(cv, x, y))  # the temple
    for _ in range(34):  # rows of vines
        fx, fy = 1640 + r.random() * 720, 320 + r.random() * 190
        if m.clear(fx, fy, 40):
            m.add(fx, fy, lambda cv, x, y: field(cv, x - 10, y - 6, 20, 12, LAND['farm'], True))
    m.scatter(80, (3260, 40, 4020, 640), lambda cv, x, y: olive(cv, x, y, 0.5 + r.random() * 0.5), 28)  # Gethsemane
    m.scatter(40, (2480, 690, 2920, 860), lambda cv, x, y: thorn(cv, x, y), 28)
    m.add(2700, 760, lambda cv, x, y: hill(cv, x, y, 24, LAND['dry']))  # the bare hill
    m.scatter(70, (1330, 690, 1980, 900), lambda cv, x, y: tree(cv, x, y, r.random(), EDEN_TREE), 28)  # the garden
    m.add(1650, 745, lambda cv, x, y: garden_tomb(cv, x, y))
    john_range(m, 2550, 3100, 330, 430, 10)
    john_range(m, 3000, 4000, 760, 950, 24)
    john_country(m, 4100)
    m.add(3880, 700, lambda cv, x, y: compass(cv, x, y))


def garden_tomb(cv: Canvas, x: float, y: float) -> None:
    """The garden tomb: a rock with a dark doorway, its round stone rolled aside."""
    pts = {}
    for dx, dy, rx, ry in ((-9, -7, 10, 8), (6, -9, 12, 10), (0, -4, 17, 6)):
        pts.update(ball(x + dx, y + dy, rx, ry, ROCK, lift=0.05))
    cv.stamp(pts)
    cv.stamp({(int(x) + i, int(y) - j): hexc('#1a120e') for i in range(-3, 4) for j in range(1, 9 - (abs(i) == 3))}, None)
    cv.stamp(ball(x + 9, y - 4, 5, 5, SNOW, lift=0.05))


MAPS: dict[str, tuple[str, int, Callable[[MapPainter], None], Callable[[MapPainter], None]]] = {
    'genesis': ('grass', 11, genesis_layout, genesis),
    'egypt': ('sand', 37, egypt_layout, egypt),
    'john-1': ('grass', 41, john_1_layout, john_1),
    'john-2': ('grass', 53, john_2_layout, john_2),
    'john-3': ('grass', 67, john_3_layout, john_3),
}


# ── The cave mouth (Cave Run entrances) ───────────────────────────────────────


def cave() -> Image.Image:
    """A rocky mound with a dark cave mouth, on transparency (48x40)."""
    W, H = 48, 40
    cv = Canvas(W, H)
    pts: dict[tuple[int, int], Color] = {}
    for cx, cy, rx, ry in ((24, 26, 21, 13), (15, 22, 11, 10), (31, 20, 12, 11), (24, 16, 10, 8)):
        pts.update(ball(cx, cy, rx, ry, ROCK, lift=0.05))
    moss = ramp('#3d5e2a', '#4f7832', '#64913c')
    for (x, y), c in list(pts.items()):
        if hsh(x, y, 51) < 0.1 and y < 22:
            pts[(x, y)] = moss[int(hsh(x, y, 52) * 3)]
    # The mouth: a dark arch, deepest at the back.
    for y in range(18, 38):
        for x in range(12, 37):
            nx = (x + 0.5 - 24) / 11
            ny = (y + 0.5 - 37) / 18
            if nx * nx + ny * ny <= 1 and y < 37:
                d = math.sqrt(nx * nx + ny * ny)
                pts[(x, y)] = lerp_c(hexc('#0c0810'), hexc('#2a2026'), d)
    # Teeth of rock at the top of the mouth.
    for x in (17, 21, 26, 30):
        for k in range(2 + (x % 3)):
            pts[(x, 20 + k)] = ROCK[1]
    alpha: set[tuple[int, int]] = set(pts)
    cv.stamp(pts)
    for x, y in list(alpha):
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            alpha.add(n)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for x, y in alpha:
        if 0 <= x < W and 0 <= y < H:
            img.putpixel((x, y), (*cv.get(x, y), 255))
    return img


# ── Main ──────────────────────────────────────────────────────────────────────


def load_layout() -> dict[str, dict]:
    cmd = 'npx vite-node scripts/art/map_layout.ts'
    res = subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True, text=True)
    if res.returncode != 0:
        sys.exit(f'{cmd} failed:\n{res.stderr}')
    return {m['id']: m for m in json.loads(res.stdout.strip().splitlines()[-1])}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('maps', nargs='*', help=f'maps to paint (default: all of {", ".join(MAPS)})')
    ap.add_argument('--preview', action='store_true', help='also write 2x previews to art/map-previews/')
    ap.add_argument(
        '--style',
        choices=('painted', 'parchment'),
        default='parchment',
        help='parchment (an old inked map, the game\'s look) or painted (full colour, to try out; '
        'its files end in -painted)',
    )
    args = ap.parse_args()
    unknown = [m for m in args.maps if m not in MAPS]
    if unknown:
        sys.exit(f'unknown map(s): {", ".join(unknown)}')
    global STYLE
    STYLE = args.style
    suffix = '' if STYLE == 'parchment' else f'-{STYLE}'
    layouts = load_layout()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.preview:
        PREVIEW.mkdir(parents=True, exist_ok=True)
    outputs: list[tuple[str, Image.Image]] = []
    for mid in args.maps or list(MAPS):
        base, seed, layout_fn, features = MAPS[mid]
        m = MapPainter(layouts[mid], base, seed)
        layout_fn(m)
        outputs.append((mid, m.render(features)))
    if not args.maps:
        outputs.append(('cave', cave()))
    for name, img in outputs:
        path = OUT / f'{name}{suffix}.png'
        img.save(path, optimize=True)
        print(f'wrote {path} ({img.width}x{img.height})')
        if args.preview:
            img.resize((img.width * P, img.height * P), Image.NEAREST).save(PREVIEW / f'{name}{suffix}.png')


if __name__ == '__main__':
    main()
