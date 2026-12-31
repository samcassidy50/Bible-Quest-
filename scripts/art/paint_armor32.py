#!/usr/bin/env python3
"""
Paints the 32 px Breastplate, Sandals and Shepherd's Sling icons in the look of the Idylwild ability icons
(icons32.png: black outline, steel and leather ramps lit from the upper left). Original designs,
deterministic. They are both the action-button icons and the gifts the angel presents.

    python3 scripts/art/paint_armor32.py            # writes src/assets/items/armor32.png
    python3 scripts/art/paint_armor32.py --preview  # also art/armor32-preview.png (8x, beside icons32)

One 32x32 cell per icon, in ORDER (keep in sync with ARMOR_ORDER in src/scenes/icons.ts).
  - breastplate: steel cuirass with round shoulder guards, gold trim and a red heart.
  - sandals: one strapped sandal with a gold buckle and a small white wing at the heel.
  - sling: a leather pouch cradling a stone, on two cords that meet in a finger loop.
Needs Pillow.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pixel_kit import ellipse, polygon  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'src' / 'assets' / 'items' / 'armor32.png'
PREVIEW = ROOT / 'art' / 'armor32-preview.png'
ICONS32 = ROOT / 'src' / 'assets' / 'items' / 'icons32.png'
N = 32
ORDER = ['breastplate', 'sandals', 'sling']

Color = tuple[int, int, int, int]
Mask = set[tuple[int, int]]


def hx(s: str) -> Color:
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


# Ramps sampled from icons32.png so the new icons sit beside the old ones.
BLACK = hx('000000')
STEEL = [hx(c) for c in ('27262b', '555664', '737375', '8f95a3', 'b5bec6', 'cfd0d2', 'e7f0f4')]
GOLD = [hx(c) for c in ('665a19', '99882a', 'c6bc5f', 'e8dc8a')]
LEATHER = [hx(c) for c in ('261711', '4d291a', '7c4b26', 'ae754f', 'dcb48a')]
RED = [hx(c) for c in ('4a1020', '8c2236', 'c93a4a', 'ee6f6f')]
WING = [hx(c) for c in ('8f95a3', 'cfd0d2', 'e7f0f4', 'ffffff')]
SANDAL_INSIDE = hx('140b08')


class Icon:
    def __init__(self) -> None:
        self.px: dict[tuple[int, int], Color] = {}

    def put(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < N and 0 <= y < N:
            self.px[(x, y)] = c

    def fill(self, mask: Mask, c: Color) -> None:
        for x, y in mask:
            self.put(x, y, c)

    def outline(self) -> None:
        """A one-pixel black outline around everything painted."""
        ring = [
            (x, y)
            for y in range(N)
            for x in range(N)
            if (x, y) not in self.px
            and any((x + dx, y + dy) in self.px for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        ]
        for p in ring:
            self.px[p] = BLACK

    def image(self) -> Image.Image:
        im = Image.new('RGBA', (N, N), (0, 0, 0, 0))
        for p, c in self.px.items():
            im.putpixel(p, c)
        return im


def rows(mask: Mask) -> dict[int, list[int]]:
    out: dict[int, list[int]] = {}
    for x, y in mask:
        out.setdefault(y, []).append(x)
    return out


def shade_cylinder(icon: Icon, mask: Mask, ramp: list[Color], peak: float, lift: float = 0.0) -> None:
    """Shade each row like an upright cylinder lit from the left: brightest at `peak` across."""
    for y, xs in rows(mask).items():
        lo, hi = min(xs), max(xs)
        for x in xs:
            t = (x + 0.5 - lo) / max(1, hi + 1 - lo)
            v = 1 - abs(t - peak) * (1.6 if t > peak else 2.6) + lift
            icon.put(x, y, ramp[max(0, min(len(ramp) - 1, round(v * (len(ramp) - 1))))])


def shade_edges(icon: Icon, mask: Mask, ramp: list[Color]) -> None:
    """Flat-ish shading for straps: lit top/left edges, shadowed bottom/right edges."""
    for x, y in mask:
        up, left = (x, y - 1) not in mask, (x - 1, y) not in mask
        down, right = (x, y + 1) not in mask, (x + 1, y) not in mask
        i = 2
        if up or left:
            i = 3
        if down or right:
            i = 1
        if up and left:
            i = 4
        icon.put(x, y, ramp[min(len(ramp) - 1, i)])


def strap(x0: float, y0: float, x1: float, y1: float, w: int) -> Mask:
    out: Mask = set()
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
    for k in range(n + 1):
        t = k / n
        x, y = round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t)
        out |= {(x + dx, y + dy) for dx in range(w) for dy in range(w)}
    return out


# ---------------------------------------------------------------- breastplate


def heart(icon: Icon, cx: int, cy: int) -> None:
    shape = {(cx - 2, cy - 1), (cx - 1, cy - 1), (cx + 1, cy - 1), (cx + 2, cy - 1)}
    shape |= {(cx + dx, cy) for dx in range(-2, 3)}
    shape |= {(cx + dx, cy + 1) for dx in range(-1, 2)}
    shape.add((cx, cy + 2))
    for x, y in shape:
        shadowed = (x + 1, y) not in shape or (x, y + 1) not in shape
        icon.put(x, y, RED[1] if shadowed else RED[2])
    icon.put(cx - 2, cy - 1, RED[3])
    icon.put(cx - 1, cy, RED[3])
    ring = {
        (x + dx, y + dy)
        for x, y in shape
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
        if (x + dx, y + dy) not in shape
    }
    icon.fill(ring, GOLD[0])


def breastplate() -> Icon:
    icon = Icon()
    torso = polygon(
        [(7, 6), (12, 4), (20, 4), (25, 6), (25, 12), (23, 15), (23, 25), (16, 27.5), (9, 25), (9, 15), (7, 12)]
    )
    holes = ellipse(16, 3.6, 4.6, 3.6) | ellipse(5.6, 11, 3.2, 5.2) | ellipse(26.4, 11, 3.2, 5.2)
    body = torso - holes
    shade_cylinder(icon, body, STEEL[1:], peak=0.36, lift=0.08)
    # Ridge down the chest: lit on the left, shadowed on the right.
    for y in range(8, 26):
        icon.put(16, y, STEEL[2])
        icon.put(15, y, STEEL[6] if y < 18 else STEEL[5])
    # Pectoral curve.
    for x in range(10, 22):
        y = 15 + round(abs(x - 15.5) * 0.35)
        if (x, y) in body and x != 16:
            icon.put(x, y, STEEL[2])
    # Gold trim along the neck, arm holes and hem, with bright studs on the hem.
    trim: Mask = set()
    for x, y in body:
        if (x, y - 1) in holes or (y < 17 and ((x - 1, y) in holes or (x + 1, y) in holes)):
            trim.add((x, y))
        if (x, y + 1) not in body and y > 20:
            trim |= {(x, y), (x, y - 1)}
    for x, y in trim:
        icon.put(x, y, GOLD[2] if x < 16 else GOLD[1])
    for x in range(9, 24, 3):
        hem = sorted(y for tx, y in trim if tx == x and y >= 20)
        if hem:
            icon.put(x, hem[0], GOLD[3])
    # Round shoulder guards, gold-edged underneath.
    for cx in (7.5, 24.5):
        dome = {p for p in ellipse(cx, 7.5, 4.2, 3.6) if p[1] <= 9}
        shade_cylinder(icon, dome, STEEL[1:], peak=0.3)
        for x, y in dome:
            if (x, y + 1) not in dome:
                icon.put(x, y, GOLD[1])
        lo = min(x for x, _ in dome)
        icon.put(lo + 2, 6, STEEL[6])
        icon.put(lo + 3, 5, STEEL[6])
    heart(icon, 16, 13)
    icon.outline()
    return icon


# ---------------------------------------------------------------- sandals

WING_ART = [
    '........44.',
    '......4443.',
    '....444332.',
    '4444333322.',
    '1223332221.',
    '...4443321.',
    '.122332211.',
    '....443221.',
    '...12221...',
]


def sandals() -> Icon:
    icon = Icon()
    # The wing goes first so the ankle straps lie over its root.
    for gy, row in enumerate(WING_ART):
        for gx, ch in enumerate(row):
            if ch != '.':
                icon.put(gx, 11 + gy, WING[int(ch) - 1])

    ox, oy, s = 10, 26, 0.92  # heel end of the sole's top edge; size

    def P(x: float, y: float) -> tuple[float, float]:
        return (ox + x * s, oy + y * s)

    # Dark inside of the sandal, where the foot would be.
    icon.fill(polygon([P(1, -12), P(7, -12), P(8, -6), P(14, -4.5), P(20, -2.5), P(21.5, 0), P(1, 0)]), SANDAL_INSIDE)
    # Thick sole with a lighter top edge and a rounded toe.
    for x, y in polygon([P(-0.5, 0), P(21, 0), P(23, 1), P(22.5, 3), P(0.5, 3), P(-0.5, 2)]):
        rel = (y - oy) / s
        icon.put(x, y, LEATHER[3] if rel < 1 else LEATHER[2] if rel < 2 else LEATHER[1])
    shade_edges(icon, polygon([P(0, -4), P(4, -4), P(4, 0), P(0, 0)]), LEATHER)  # heel cup
    straps = [
        ((9, -6), (11, 0)),  # over the foot
        ((14, -4.5), (16, 0)),
        ((18.5, -3), (19.5, 0)),
        ((5, -4), (15, -4)),
        ((1, -12), (7, -12)),  # ankle wraps
        ((1, -8), (7.5, -8)),
        ((1, -12), (7, -4)),
    ]
    for a, b in straps:
        mask = strap(*map(round, P(*a)), *map(round, P(*b)), 2)
        shade_edges(icon, mask, LEATHER[1:])
    # Gold buckle where the ankle straps meet.
    bx, by = map(round, P(6.5, -8.5))
    icon.fill({(bx, by), (bx + 1, by), (bx, by + 1), (bx + 1, by + 1)}, GOLD[1])
    icon.put(bx, by, GOLD[3])
    icon.outline()
    return icon


# ---------------------------------------------------------------- sling


def sling() -> Icon:
    icon = Icon()
    # Two cords from the ends of the pouch up to the finger loop, the far one darker.
    far = strap(19, 19, 25, 7, 2)
    shade_edges(icon, far, LEATHER)
    near = strap(3, 18, 12, 8, 2) | strap(12, 8, 24, 5, 2)
    shade_edges(icon, near, LEATHER[1:])
    loop = ellipse(26, 5, 3.6, 3.6) - ellipse(26, 5, 1.6, 1.6)
    shade_edges(icon, loop, LEATHER[1:])
    # The stone, round and pale, sits in the pouch.
    stone = ellipse(11.5, 17.5, 6.6, 6.2)
    for x, y in stone:
        v = 1 - ((x - 8.5) ** 2 + (y - 14.5) ** 2) ** 0.5 / 10
        icon.put(x, y, STEEL[max(1, min(6, round(v * 6)))])
    pouch = {p for p in ellipse(11.5, 19, 10, 8.4) if p[1] >= 19 + abs(p[0] - 11.5) * -0.12}
    shade_cylinder(icon, pouch, LEATHER, peak=0.3, lift=0.0)
    for x in range(3, 21):  # a lit lip, and stitches under it
        ys = [y for px, y in pouch if px == x]
        if ys:
            icon.put(x, min(ys), LEATHER[4])
            if x % 3 == 0 and len(ys) > 4:
                icon.put(x, min(ys) + 2, LEATHER[4])
    icon.outline()
    return icon


PAINTERS = {'breastplate': breastplate, 'sandals': sandals, 'sling': sling}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument('--preview', action='store_true', help='also write art/armor32-preview.png')
    args = ap.parse_args()

    sheet = Image.new('RGBA', (N * len(ORDER), N), (0, 0, 0, 0))
    for i, name in enumerate(ORDER):
        sheet.alpha_composite(PAINTERS[name]().image(), (i * N, 0))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT)
    print(f'wrote {OUT.relative_to(ROOT)}')

    if args.preview:
        # The new icons after the Idylwild sword, shield and helmet, so the styles can be compared.
        icons32 = Image.open(ICONS32).convert('RGBA')
        cells = [icons32.crop((i * N, 0, i * N + N, N)) for i in (1, 2)]
        cells += [sheet.crop((i * N, 0, i * N + N, N)) for i in range(len(ORDER))]
        cells.append(icons32.crop((5 * N, 0, 6 * N, N)))
        scale, pad = 8, 4
        field = Image.new('RGBA', ((N + pad) * len(cells) + pad, N + 2 * pad), hx('3c3247'))
        for i, c in enumerate(cells):
            field.alpha_composite(c, (pad + i * (N + pad), pad))
        field.resize((field.width * scale, field.height * scale), Image.NEAREST).save(PREVIEW)
        print(f'wrote {PREVIEW.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
