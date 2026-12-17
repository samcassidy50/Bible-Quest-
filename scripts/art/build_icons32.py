#!/usr/bin/env python3
"""
Builds src/assets/items/icons32.png: the 32 px icons for Attack, Sword of the Spirit, Shield,
Breastplate, Sandals and the Full Armor helmet, one 32x32 cell each in ORDER (keep in sync with
BIG_ORDER in src/scenes/icons.ts).

    python3 scripts/art/build_icons32.py <unzipped idylwilds_armory> <unzipped idylwilds_arsenal>

Sources (both by Idylwild, CC0, see art/README.md; needs Pillow):
  - Idylwild's Armory   https://opengameart.org/content/idylwilds-armory
  - Idylwilds Arsenal   https://opengameart.org/content/idylwilds-arsenal
Attack is `sword2.png` as drawn. The Sword of the Spirit is `sword3.png` recoloured here: its
blade is mapped onto a light-blue ramp and its hilt onto gold (blade = pixels above the guard).
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'src' / 'assets' / 'items' / 'icons32.png'
CELL = 32
ORDER = ['attack', 'sword', 'shield', 'breastplate', 'sandals', 'ultimate']
ARMORY = {
    'shield': 'wood_kite_shield.png',
    'breastplate': 'breastplate.png',
    'sandals': 'cloth_shoes.png',
    'ultimate': 'platemail_helmet.png',
}
GUARD_LINE = -7  # x - y above this is blade (the guard lies along x - y = -10)


def hexc(s: str) -> tuple[int, int, int]:
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


BLUE = [hexc(c) for c in ('1b3f75', '4a9bd6', '8fd0f5', 'd4f1ff', 'ffffff')]
GOLD = [hexc(c) for c in ('553118', 'c9952e', 'f4c95d', 'fff0a8')]


def ramp(stops: list[tuple[int, int, int]], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    x = t * (len(stops) - 1)
    i = min(int(x), len(stops) - 2)
    f = x - i
    a, b = stops[i], stops[i + 1]
    return (round(a[0] + (b[0] - a[0]) * f), round(a[1] + (b[1] - a[1]) * f), round(a[2] + (b[2] - a[2]) * f))


def spirit_sword(src: Image.Image) -> Image.Image:
    out = src.copy()
    for y in range(CELL):
        for x in range(CELL):
            r, g, b, a = src.getpixel((x, y))
            if a == 0:
                continue
            lum = (0.3 * r + 0.59 * g + 0.11 * b) / 255
            if x - y > GUARD_LINE:
                c = ramp(BLUE, (lum - 0.12) / 0.8)
            elif lum > 0.25:
                c = ramp(GOLD, (lum - 0.2) / 0.7)
            else:
                c = (r, g, b)  # keep the dark outline
            out.putpixel((x, y), (*c, a))
    return out


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    armory, arsenal = Path(sys.argv[1]), Path(sys.argv[2])
    cells = {
        'attack': Image.open(arsenal / 'sword2.png').convert('RGBA'),
        'sword': spirit_sword(Image.open(arsenal / 'sword3.png').convert('RGBA')),
    }
    for name, file in ARMORY.items():
        cells[name] = Image.open(armory / file).convert('RGBA')
    sheet = Image.new('RGBA', (CELL * len(ORDER), CELL), (0, 0, 0, 0))
    for i, name in enumerate(ORDER):
        assert cells[name].size == (CELL, CELL), name
        sheet.paste(cells[name], (i * CELL, 0))
    sheet.save(OUT, optimize=True)
    print(f'wrote {OUT.relative_to(ROOT)} ({sheet.width}x{sheet.height})')


if __name__ == '__main__':
    main()
