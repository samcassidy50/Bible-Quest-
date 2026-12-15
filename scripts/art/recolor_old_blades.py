#!/usr/bin/env python3
"""
Stopgap: paints the old cream sword blade steel-blue in frames whose strip has not been redrawn yet.

    python3 scripts/art/recolor_old_blades.py     # run after process_hero.py, before paint_blade_glow.py

Reads the blade lines in art/hero-blades.json, finds the cream pixels along each line in the listed
frames of src/assets/hero/hero.png and swaps them for the steel colours the redrawn frames use (by
lightness). The shape stays the old, shorter blade. Delete a frame from FRAMES once its strip is
redrawn and in art/hero-raw (process_hero.py then builds it with the real new sword).

Needs Pillow.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
MARKS = ROOT / 'art' / 'hero-blades.json'
SHEET_TS = ROOT / 'src' / 'core' / 'anim' / 'heroSheet.ts'
SHEET_PNG = ROOT / 'src' / 'assets' / 'hero' / 'hero.png'
FRAMES = ['thrust', 'hurt_0', 'hurt_1', 'hurt_2']
TAN = {'thrust'}  # drawn darker (tan, not cream): take every non-dark pixel on the blade line past the guard
TUBE = 2.2  # px from the blade line
LIGHT = 500  # r+g+b: cream blade metal (gold crossguard and skin are darker or more orange)


def layout() -> dict[str, int]:
    text = SHEET_TS.read_text()
    return {k: int(re.search(rf'{k}: (\d+)', text).group(1)) for k in ('frameWidth', 'frameHeight')}


def frame_order() -> list[str]:
    block = SHEET_TS.read_text().split('export const HERO_FRAMES = {')[1].split('}')[0]
    return [m.group(1) for m in re.finditer(r'(\w+): \d+,', block)]


def is_steel(p: tuple[int, int, int, int]) -> bool:
    r, g, b, a = p
    return a > 0 and b >= r + 15 and r + g + b >= 420


def is_cream(p: tuple[int, int, int, int]) -> bool:
    r, g, b, a = p
    return a > 0 and r + g + b >= LIGHT and g >= 190 and b >= 140 and r - b <= 90


def along(px: float, py: float, m: list[int]) -> float:
    dx, dy = m[2] - m[0], m[3] - m[1]
    return ((px - m[0]) * dx + (py - m[1]) * dy) / (dx * dx + dy * dy or 1)


def dist(px: float, py: float, m: list[int]) -> float:
    dx, dy = m[2] - m[0], m[3] - m[1]
    t = max(0.0, min(1.0, ((px - m[0]) * dx + (py - m[1]) * dy) / (dx * dx + dy * dy or 1)))
    return math.hypot(px - (m[0] + t * dx), py - (m[1] + t * dy))


def main() -> None:
    lay = layout()
    w, h = lay['frameWidth'], lay['frameHeight']
    sheet = Image.open(SHEET_PNG).convert('RGBA')
    px = sheet.load()
    cols = sheet.width // w
    steel = sorted({px[x, y][:3] for y in range(sheet.height) for x in range(sheet.width) if is_steel(px[x, y])}, key=sum)
    if len(steel) < 3:
        raise SystemExit('no steel colours in the sheet; run process_hero.py first')
    marks = json.loads(MARKS.read_text())['boy']
    order = frame_order()
    for name in FRAMES:
        i = order.index(name)
        x0, y0 = (i % cols) * w, (i // cols) * h
        n = 0
        for y in range(h):
            for x in range(w):
                p = px[x0 + x, y0 + y]
                m = marks[name]
                if name in TAN:
                    hit = p[3] > 0 and sum(p[:3]) >= 330 and not is_steel(p) and along(x, y, m) >= 0.2 and dist(x, y, m) <= 2.0
                else:
                    hit = is_cream(p) and dist(x, y, m) <= TUBE
                if hit:
                    k = min(len(steel) - 1, max(0, round((sum(p[:3]) - 330) / (765 - 330) * (len(steel) - 1))))
                    # lighter cream -> lighter steel; the darkest cream still maps to a mid steel
                    px[x0 + x, y0 + y] = (*steel[max(k, len(steel) // 3)], 255)
                    n += 1
        print(name, n, 'pixels')
    sheet.save(SHEET_PNG, optimize=True)


if __name__ == '__main__':
    main()
