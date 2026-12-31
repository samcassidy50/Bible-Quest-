#!/usr/bin/env python3
"""
Paints the small battle icons (action buttons, the energy bolt and the foes' next moves) as pixel art. Original
designs, deterministic.

    python3 scripts/art/paint_icons.py            # writes src/assets/items/icons.png
    python3 scripts/art/paint_icons.py --preview  # also art/icons-preview.png (8x, on a dark field)

Same style as the armor items (paint_items.py): warm dark outline, three-tone shading lit from
the upper left. One S x S cell per icon, in ORDER (keep in sync with src/scenes/icons.ts). The
game shows them at whole-number scales. Needs Pillow.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pixel_kit import Canvas, OUTLINE, ellipse, hexc, polygon, union  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'src' / 'assets' / 'items' / 'icons.png'
PREVIEW = ROOT / 'art' / 'icons-preview.png'

S = 20
ORDER = ['attack', 'sword', 'shield', 'breastplate', 'sandals', 'ultimate', 'energy',
         'move-hit', 'move-burn', 'move-charge', 'move-strike',
         'move-drain', 'move-armor', 'move-thorns', 'move-stunned']

STEEL = [hexc(c) for c in ('ffffff', 'dfe6ee', 'a9b4c2', '6e7a8a')]
SPIRIT = [hexc(c) for c in ('ffffff', 'd4f1ff', '8fd0f5', '4a9bd6')]
GOLD = [hexc(c) for c in ('fff0a8', 'f4c95d', 'c9952e', '8a5e1a')]
LEATHER = [hexc(c) for c in ('d79b62', 'a86a3c', '7a4a26', '553118')]
BLUE = [hexc(c) for c in ('8fc3f2', '3b82d6', '275ea8', '1b3f75')]
RUBY = [hexc(c) for c in ('ffc2d6', 'e8517f', 'b22e5a', '7a1a3a')]
BOLT = [hexc(c) for c in ('fffbe0', 'ffd94a', 'f2a51e', 'c9780f')]
WING = [hexc(c) for c in ('ffffff', 'f8f4e8', 'ddd4bf', 'b4a587')]
SPARK = hexc('fff6c2')
CLAW = [hexc(c) for c in ('ffffff', 'f3ead6', 'cdbfa4', '9a8a70')]
FIRE = [hexc(c) for c in ('ffb347', 'f2641e', 'c93a12', '8a1f0c')]
EMBER = [hexc(c) for c in ('fffbe0', 'ffe066', 'ffc23d', 'f79a1e')]
WIND = [hexc(c) for c in ('ffffff', 'c9ecff', '7cc4ee', '3f86bd')]
HEART = [hexc(c) for c in ('ffb3c0', 'f2415f', 'b81f42', '74102c')]
LIFE = [hexc(c) for c in ('e2ffd0', '8ee86b', '4bb544', '2a7a35')]
THORN = [hexc(c) for c in ('d9f0a0', '8dbb4a', '5a8a34', '365a26')]
BURST = [hexc(c) for c in ('ff9a8a', 'e23b3b', 'a81f2c', '6e1220')]


class IconCanvas(Canvas):
    """Canvas sized to an icon cell."""

    def image(self) -> Image.Image:  # type: ignore[override]
        im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        for (x, y), c in self.px.items():
            if 0 <= x < S and 0 <= y < S:
                im.putpixel((x, y), (*c, 255))
        return im

    def outline(self) -> None:  # type: ignore[override]
        add = {}
        for (x, y) in self.px:
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n not in self.px and 0 <= n[0] < S and 0 <= n[1] < S:
                    add[n] = OUTLINE
        self.px.update(add)


def attack() -> Image.Image:
    """A broad steel sword raised diagonally, with a bright slash streak and a spark."""
    c = IconCanvas()
    # Blade: a thick diagonal slab with a pointed tip, bright along the upper edge.
    c.paint(polygon([(6, 11), (15, 2), (18, 1), (17, 4), (9, 14)]), STEEL)
    c.dot([(8, 10), (9, 9), (10, 8), (11, 7), (12, 6), (13, 5), (14, 4), (15, 3)], STEEL[0])
    c.dot([(9, 12), (10, 11), (11, 10), (12, 9), (13, 8), (14, 7), (15, 6)], STEEL[3])
    # Crossguard across the blade foot, then grip and pommel.
    c.paint(polygon([(3, 10), (6, 8), (11, 13), (9, 16)]), GOLD)
    c.dot([(4, 10), (5, 9)], GOLD[0])
    c.paint(polygon([(5, 14), (7, 12), (9, 14), (6, 17)]), LEATHER, edge=False)
    c.dot([(6, 14), (7, 15)], LEATHER[0])
    c.paint(ellipse(4.5, 17.5, 1.5, 1.5), GOLD)
    c.outline()
    # Slash streak and sparks sit outside the outline, so they stay clean.
    streak = [(19, 8), (19, 9), (19, 10), (19, 11), (18, 12), (18, 13), (17, 14), (16, 15), (15, 16), (14, 17), (13, 17), (12, 18), (11, 18)]
    c.dot(streak, SPIRIT[1])
    c.dot([(x - 1, y) for x, y in streak[3:11]], SPIRIT[0])
    c.dot([(3, 3), (2, 3), (4, 3), (3, 2), (3, 4)], SPARK)
    c.dot([(18, 6), (19, 5)], SPARK)
    return c.image()


def sword() -> Image.Image:
    """Sword of the Spirit: an upright blade of light, with sparks around it."""
    c = IconCanvas()
    cx = 10
    blade = polygon([(cx - 2, 4), (cx + 2, 4), (cx + 2, 13), (cx - 2, 13)]) | polygon([(cx - 2, 4), (cx + 2, 4), (cx, 1)])
    c.paint(blade, SPIRIT)
    c.dot([(cx - 1, y) for y in range(3, 13)], SPIRIT[0])
    c.dot([(cx, y) for y in range(2, 13)], SPIRIT[1])
    c.paint(polygon([(cx - 5, 13), (cx + 5, 13), (cx + 5, 15), (cx - 5, 15)]), GOLD, edge=False)
    c.dot([(cx - 5, 13), (cx - 4, 13)], GOLD[0])
    c.paint(polygon([(cx - 1, 15), (cx + 1, 15), (cx + 1, 17), (cx - 1, 17)]), LEATHER, edge=False)
    c.dot([(cx - 1, 17), (cx, 17), (cx - 1, 18), (cx, 18)], GOLD[1])
    c.outline()
    for sx, sy in ((3, 5), (16, 8)):  # sparks sit outside the outline
        c.dot([(sx, sy), (sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)], SPARK)
    c.dot([(15, 2), (4, 11)], SPARK)
    return c.image()


def shield() -> Image.Image:
    c = IconCanvas()
    cx = 10
    body = polygon([(cx - 8, 2), (cx + 8, 2), (cx + 8, 9), (cx, 19), (cx - 8, 9)])
    inner = polygon([(cx - 6, 4), (cx + 6, 4), (cx + 6, 9), (cx, 16), (cx - 6, 9)])
    c.paint(body, GOLD)
    c.paint(inner, BLUE)
    c.dot([(cx - 1, y) for y in range(5, 13)] + [(cx, y) for y in range(5, 13)], GOLD[1])  # cross
    c.dot([(x, 7) for x in range(cx - 4, cx + 4)] + [(x, 8) for x in range(cx - 4, cx + 4)], GOLD[1])
    c.dot([(cx - 1, 5), (cx - 4, 7)], GOLD[0])
    c.outline()
    return c.image()


def breastplate() -> Image.Image:
    c = IconCanvas()
    cx = 10
    plate = polygon([(cx - 8, 4), (cx - 4, 2), (cx + 4, 2), (cx + 8, 4), (cx + 7, 12), (cx + 4, 18), (cx - 4, 18), (cx - 7, 12)])
    plate -= ellipse(cx, 1.5, 3, 2)
    c.paint(plate, STEEL)
    c.paint({p for p in plate if p[1] >= 16}, GOLD, edge=False)
    heart = union(ellipse(cx - 2.5, 8.5, 2.5, 2.5), ellipse(cx + 2.5, 8.5, 2.5, 2.5), polygon([(cx - 5, 9), (cx + 5, 9), (cx, 15)]))
    heart -= {(cx - 1, 6), (cx, 6), (cx - 1, 7), (cx, 7)}  # the notch between the lobes
    c.paint(heart, RUBY, edge=False)
    c.dot([(cx - 4, 8), (cx - 3, 7)], RUBY[0])
    c.outline()
    return c.image()


def sandals() -> Image.Image:
    """Sandals of Peace: one winged sandal seen from the side."""
    c = IconCanvas()
    sole = polygon([(2, 14), (16, 14), (18, 13), (18, 17), (2, 17)])
    c.paint(sole, LEATHER)
    for x in range(10, 17):  # toe strap arching over the foot
        t = (x - 13) / 3.5
        y = 13 - int(round(3 * (1 - t * t)))
        c.dot([(x, y), (x, y + 1)], LEATHER[1])
    c.dot([(3, y) for y in range(8, 14)] + [(4, y) for y in range(8, 14)], LEATHER[1])  # heel strap
    c.dot([(x, 8) for x in range(3, 9)] + [(x, 9) for x in range(3, 9)], LEATHER[0])  # ankle strap
    c.dot([(8, 8), (8, 9)], GOLD[1])
    wing = union(polygon([(2, 8), (9, 2), (9, 5), (6, 8)]), polygon([(2, 8), (7, 1), (5, 6)]))
    c.paint(wing, WING, edge=False)
    c.outline()
    return c.image()


def helmet() -> Image.Image:
    """Full Armor of God: the golden helmet with its plume."""
    c = IconCanvas()
    cx = 10
    dome = {p for p in ellipse(cx, 12, 7, 7) if p[1] <= 13}
    c.paint(dome, GOLD)
    cheek = polygon([(cx - 7, 12), (cx - 3, 12), (cx - 3, 18), (cx - 6, 18)]) | polygon([(cx + 3, 12), (cx + 7, 12), (cx + 6, 18), (cx + 3, 18)])
    c.paint(cheek, GOLD)
    c.paint(polygon([(cx - 7, 11), (cx + 7, 11), (cx + 7, 13), (cx - 7, 13)]), STEEL, edge=False)
    plume = union(ellipse(cx, 4, 2.5, 3.5), ellipse(cx + 3, 3.5, 2, 2.5), ellipse(cx - 3, 4, 2, 2.5))
    c.paint(plume, RUBY)
    c.dot([(cx - 4, 8), (cx - 3, 7)], GOLD[0])
    c.outline()
    return c.image()


def energy() -> Image.Image:
    c = IconCanvas()
    bolt = polygon([(8, 1), (15, 1), (11, 8), (16, 8), (6, 19), (8, 11), (3, 11)])
    c.paint(bolt, BOLT)
    c.outline()
    return c.image()


def move_hit() -> Image.Image:
    """A plain hit: three claw marks."""
    c = IconCanvas()
    for dx in (0, 5, 10):
        c.paint(polygon([(6 + dx, 2), (8 + dx, 3), (5 + dx, 12), (1 + dx, 18), (2 + dx, 11)]), CLAW, edge=False)
    c.outline()
    return c.image()


def move_burn() -> Image.Image:
    """A burning hit: a flame with a bright heart."""
    c = IconCanvas()
    outer = union(ellipse(10, 13, 6.5, 6), polygon([(3.5, 13), (5, 6), (8, 9), (10, 1), (14, 7), (15, 5), (16.5, 13)]))
    c.paint(outer, FIRE)
    inner = union(ellipse(10, 15, 3.5, 3.5), polygon([(6.5, 15), (10, 7), (13.5, 15)]))
    c.paint(inner, EMBER, edge=False)
    c.outline()
    return c.image()


def move_charge() -> Image.Image:
    """Gathering strength: a swirl winding in to a bright centre."""
    c = IconCanvas()
    path: set[tuple[int, int]] = set()
    for i in range(0, 260):
        t = i / 259
        a = -math.pi / 2 + t * math.pi * 3.6
        r = 8.4 * (1 - t) + 1.2 * t
        x, y = 10 + math.cos(a) * r, 10 + math.sin(a) * r
        path |= {(int(x), int(y)), (int(x - 0.8), int(y))} if t < 0.8 else {(int(x), int(y))}
    c.paint({p for p in path if 0 < p[0] < S - 1 and 0 < p[1] < S - 1}, WIND, edge=False)
    c.dot([(9, 9), (10, 9), (9, 10), (10, 10)], BOLT[1])
    c.outline()
    return c.image()


def move_strike() -> Image.Image:
    """A big strike: a spiky burst with a warning mark."""
    c = IconCanvas()
    pts = []
    for i in range(16):
        a = -math.pi / 2 + i * math.pi / 8
        r = 9.4 if i % 2 == 0 else 5.8
        pts.append((10 + math.cos(a) * r, 10 + math.sin(a) * r))
    c.paint(polygon(pts), BURST, edge=False)
    c.dot([(x, y) for x in (9, 10) for y in range(5, 11)] + [(x, y) for x in (9, 10) for y in (13, 14)], SPARK)
    c.outline()
    return c.image()


def move_drain() -> Image.Image:
    """Life drain: a heart with a green arrow of life rising out of it."""
    c = IconCanvas()
    heart = union(ellipse(5.5, 8, 4.2, 4.2), ellipse(12, 8, 4.2, 4.2), polygon([(1.6, 9.5), (15.9, 9.5), (8.8, 18)]))
    c.paint(heart, HEART)
    c.dot([(4, 6), (5, 5), (4, 7)], HEART[0])
    arrow = polygon([(14, 5), (18.9, 11), (16, 11), (16, 18), (12, 18), (12, 11), (9.1, 11)])
    c.px = {p: v for p, v in c.px.items() if not any((p[0] + dx, p[1] + dy) in arrow for dx in (-1, 0, 1) for dy in (-1, 0, 1))}
    c.paint(arrow, LIFE, edge=False)
    c.outline()
    return c.image()


def move_armor() -> Image.Image:
    """Armor: a riveted steel plate, square-shouldered so it never reads as the hero's gold shield."""
    c = IconCanvas()
    plate = polygon([(2, 3), (6, 2), (10, 4), (14, 2), (18, 3), (18, 13), (14, 17), (10, 18.5), (6, 17), (2, 13)])
    c.paint(plate, STEEL)
    c.dot([(9, y) for y in range(5, 18)], STEEL[3])
    c.dot([(10, y) for y in range(5, 18)], STEEL[0])
    c.dot([(x, 10) for x in range(3, 17)], STEEL[3])
    c.dot([(x, 11) for x in range(3, 17)], STEEL[0])
    for x, y in ((5, 6), (14, 6), (5, 14), (14, 14)):
        c.dot([(x, y)], GOLD[1])
        c.dot([(x, y + 1)], GOLD[3])
    c.outline()
    return c.image()


def move_thorns() -> Image.Image:
    """Thorns: a thick upright bramble with big hooked spikes on both sides."""
    c = IconCanvas()
    for spike in ([(9, 3), (9, 8), (1, 1)], [(9, 10), (9, 15), (1, 8)],
                  [(11, 6), (11, 11), (19, 4)], [(11, 13), (11, 18), (19, 11)]):
        c.paint(polygon(spike), CLAW, edge=False)
    c.paint(polygon([(8, 1), (12, 1), (12, 19), (8, 19)]), THORN)
    c.dot([(9, y) for y in range(2, 18)], THORN[0])
    c.outline()
    return c.image()


def move_stunned() -> Image.Image:
    """Seeing stars: one big star and two small ones."""
    c = IconCanvas()

    def star(cx: float, cy: float, r: float) -> set[tuple[int, int]]:
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            k = r if i % 2 == 0 else r * 0.46
            pts.append((cx + math.cos(a) * k, cy + math.sin(a) * k))
        return polygon(pts)

    c.paint(star(8, 12, 8), BOLT, edge=False)
    c.paint(star(15.5, 5, 4), BOLT, edge=False)
    c.paint({(17, 14), (16, 15), (17, 15), (18, 15), (17, 16)}, BOLT, edge=False)
    c.outline()
    return c.image()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--preview', action='store_true')
    args = ap.parse_args()
    painters = {'attack': attack, 'sword': sword, 'shield': shield, 'breastplate': breastplate,
                'sandals': sandals, 'ultimate': helmet, 'energy': energy,
                'move-hit': move_hit, 'move-burn': move_burn, 'move-charge': move_charge,
                'move-strike': move_strike, 'move-drain': move_drain, 'move-armor': move_armor,
                'move-thorns': move_thorns,
                'move-stunned': move_stunned}
    sheet = Image.new('RGBA', (S * len(ORDER), S), (0, 0, 0, 0))
    for i, name in enumerate(ORDER):
        sheet.paste(painters[name](), (i * S, 0))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT, optimize=True)
    print(f'wrote {OUT.relative_to(ROOT)} ({sheet.width}x{sheet.height})')
    if args.preview:
        bg = Image.new('RGBA', sheet.size, (59, 51, 92, 255))
        bg.alpha_composite(sheet)
        bg.resize((sheet.width * 8, sheet.height * 8), Image.NEAREST).save(PREVIEW)
        print(f'wrote {PREVIEW.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
