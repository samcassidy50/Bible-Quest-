#!/usr/bin/env python3
"""
Paints the glow that lights up the hero's sword after a right answer.

    python3 scripts/art/paint_blade_glow.py            # both heroes
    python3 scripts/art/paint_blade_glow.py --preview  # also art/hero-blade-preview*.png

Reads the pixel sheets in art/hero-guides/ (process_hero.py) and art/hero-blades.json, which marks the blade
in every frame as a rough hilt→tip line. Each line is snapped onto the blade's pixels, the light
pixels along it are the blade, and a soft gold glow is painted around them. The result is a
second sheet with exactly the hero sheet's cells, so the game draws it as an overlay sprite on
the same frame (additive blend). The hero sheet itself is never changed.

Run it again after process_hero.py (and re-mark art/hero-blades.json if the cells moved).
The glow is painted on the pixel sheet's cells; the game draws it 3× larger over the smooth
sheet (same layout), where its soft rings stay soft.

Needs Pillow. Outputs:
  src/assets/hero/hero-blade.png, hero-girl-blade.png   glow sheets
  src/core/anim/heroBlade.ts                            blade tip per frame (for sparkles)
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
MARKS = ROOT / 'art' / 'hero-blades.json'
OUT_TS = ROOT / 'src' / 'core' / 'anim' / 'heroBlade.ts'
HEROES = {
    'boy': (ROOT / 'art/hero-guides/hero.png', ROOT / 'src/core/anim/heroSheet.ts', 'hero-blade'),
    'girl': (
        ROOT / 'art/hero-guides/hero-girl.png',
        ROOT / 'src/core/anim/heroGirlSheet.ts',
        'hero-girl-blade',
    ),
}
FRAME_ORDER_TS = ROOT / 'src' / 'core' / 'anim' / 'heroSheet.ts'

LIGHT = 430  # r+g+b at or above this counts as blade metal (the dark outline does not)
MIN_BLADE = 6  # fewer blade pixels than this means the mark missed the blade
TUCKED = 'sling_'  # frames with the sword in the belt: only a sliver shows, so 1 pixel will do
CORE_RADIUS = 1.6  # blade pixels: within this distance of the snapped line
SNAP = 2  # each end may move this far when snapping
# Glow colours: the blade itself, then rings 1, 2 and 3 px out (alpha = strength when added).
CORE = (255, 238, 170, 215)
RINGS = [(255, 206, 96, 150), (255, 190, 70, 80), (255, 180, 60, 34)]


def sheet_layout(ts: Path) -> dict[str, int]:
    text = ts.read_text()
    return {k: int(re.search(rf'{k}: (\d+)', text).group(1)) for k in ('frameWidth', 'frameHeight', 'originX', 'originY')}


def frame_order() -> list[str]:
    text = FRAME_ORDER_TS.read_text()
    block = text.split('export const HERO_FRAMES = {')[1].split('}')[0]
    return [m.group(1) for m in re.finditer(r'(\w+): \d+,', block)]


class Cell:
    def __init__(self, sheet: Image.Image, x0: int, y0: int, w: int, h: int):
        self.img = sheet.crop((x0, y0, x0 + w, y0 + h))
        self.px = self.img.load()
        self.w, self.h = w, h

    def light(self, x: float, y: float) -> bool:
        xi, yi = round(x), round(y)
        if not (0 <= xi < self.w and 0 <= yi < self.h):
            return False
        r, g, b, a = self.px[xi, yi]
        return a > 0 and r + g + b >= LIGHT


def line_score(cell: Cell, seg: tuple[float, float, float, float]) -> float:
    x0, y0, x1, y1 = seg
    n = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
    return sum(1 if cell.light(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) else -2 for i in range(n + 1))


def snap(cell: Cell, mark: list[int]) -> tuple[int, int, int, int]:
    """Moves each end of the marked line up to SNAP px to lie best along light pixels."""
    best, best_seg = -1e9, tuple(mark)
    r = range(-SNAP, SNAP + 1)
    for dx0 in r:
        for dy0 in r:
            for dx1 in r:
                for dy1 in r:
                    seg = (mark[0] + dx0, mark[1] + dy0, mark[2] + dx1, mark[3] + dy1)
                    s = line_score(cell, seg) - 0.3 * (abs(dx0) + abs(dy0) + abs(dx1) + abs(dy1))
                    if s > best:
                        best, best_seg = s, seg
    return best_seg  # type: ignore[return-value]


def dist_to_segment(px: float, py: float, seg: tuple[int, int, int, int]) -> float:
    x0, y0, x1, y1 = seg
    dx, dy = x1 - x0, y1 - y0
    t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / (dx * dx + dy * dy or 1)))
    return math.hypot(px - (x0 + t * dx), py - (y0 + t * dy))


def paint_cell(cell: Cell, seg: tuple[int, int, int, int]) -> tuple[Image.Image, int]:
    """The glow for one frame: the blade's own light pixels, then soft rings around them."""
    core = {
        (x, y)
        for y in range(cell.h)
        for x in range(cell.w)
        if cell.light(x, y) and dist_to_segment(x, y, seg) <= CORE_RADIUS
    }
    out = Image.new('RGBA', (cell.w, cell.h), (0, 0, 0, 0))
    op = out.load()
    for x, y in core:
        op[x, y] = CORE
    done = set(core)
    edge = core
    for colour in RINGS:
        ring = set()
        for x, y in edge:
            for nx in (x - 1, x, x + 1):
                for ny in (y - 1, y, y + 1):
                    if 0 <= nx < cell.w and 0 <= ny < cell.h and (nx, ny) not in done:
                        ring.add((nx, ny))
        for x, y in ring:
            op[x, y] = colour
        done |= ring
        edge = ring
    return out, len(core)


def build(kind: str, marks: dict[str, list[int]], order: list[str], preview: bool):
    sheet_png, layout_ts, out_name = HEROES[kind]
    lay = sheet_layout(layout_ts)
    w, h = lay['frameWidth'], lay['frameHeight']
    sheet = Image.open(sheet_png).convert('RGBA')
    cols = sheet.width // w
    glow = Image.new('RGBA', sheet.size, (0, 0, 0, 0))
    tips: dict[str, tuple[int, int]] = {}
    for i, name in enumerate(order):
        if name not in marks:
            raise SystemExit(f'{kind}: art/hero-blades.json has no blade for {name}')
        x0, y0 = (i % cols) * w, (i // cols) * h
        cell = Cell(sheet, x0, y0, w, h)
        seg = snap(cell, marks[name])
        layer, count = paint_cell(cell, seg)
        if count < (1 if name.startswith(TUCKED) else MIN_BLADE):
            raise SystemExit(f'{kind} {name}: only {count} blade pixels near {seg}; check the mark')
        glow.alpha_composite(layer, (x0, y0))
        tips[name] = (seg[2] - lay['originX'], seg[3] - lay['originY'])
    out = ROOT / 'src' / 'assets' / 'hero' / f'{out_name}.png'
    glow.save(out, optimize=True)
    if preview:
        write_preview(sheet, glow, ROOT / 'art' / f'{out_name}-preview.png')
    print(f'{kind}: {len(order)} frames -> {out.relative_to(ROOT)}', file=sys.stderr)
    return tips


def write_preview(sheet: Image.Image, glow: Image.Image, path: Path) -> None:
    """The hero on a dusk background with the glow added on top, at 3× like the game."""
    bg = Image.new('RGB', sheet.size, (52, 46, 78))
    bg.paste(sheet, (0, 0), sheet)
    a, g = bg.load(), glow.load()
    for y in range(sheet.height):
        for x in range(sheet.width):
            r, gg, b, al = g[x, y]
            if al:
                k = al / 255
                pr, pg, pb = a[x, y]
                a[x, y] = (min(255, round(pr + r * k)), min(255, round(pg + gg * k)), min(255, round(pb + b * k)))
    bg.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(path)


def write_ts(tips: dict[str, dict[str, tuple[int, int]]]) -> None:
    def block(kind: str) -> str:
        return '\n'.join(f'  {n}: [{x}, {y}],' for n, (x, y) in tips[kind].items())

    OUT_TS.write_text(
        f"""// Generated by scripts/art/paint_blade_glow.py from art/hero-blades.json. Do not edit by hand.
import type {{ HeroFrame }} from './heroSheet';

/** Sword tip in each frame, in native pixels from the sprite's origin (feet), facing right. */
export type BladeTips = Readonly<Record<HeroFrame, readonly [number, number]>>;

export const BOY_BLADE_TIPS: BladeTips = {{
{block('boy')}
}};

export const GIRL_BLADE_TIPS: BladeTips = {{
{block('girl')}
}};
""",
        newline="\n",
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--preview', action='store_true')
    args = ap.parse_args()
    marks = json.loads(MARKS.read_text())
    order = frame_order()
    tips = {kind: build(kind, marks[kind], order, args.preview) for kind in HEROES}
    write_ts(tips)


if __name__ == '__main__':
    main()
