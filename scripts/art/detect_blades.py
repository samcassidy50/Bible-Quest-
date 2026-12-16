#!/usr/bin/env python3
"""
Marks the steel-blue sword in art/hero-blades.json by finding it in the built hero sheet.

    python3 scripts/art/detect_blades.py            # re-marks the frames drawn with the new sword

The new sword's blade is the biggest cool-coloured light streak near the old mark (the tunic and the
old cream sword are warm). Its two ends become the hilt→tip line, hilt end first as in the old mark. Frames from strips that still have the old cream sword keep their old mark,
shifted by how far the cell moved (OLD_ORIGIN → the sheet's origin). Run it after process_hero.py,
then run paint_blade_glow.py --preview and check art/hero-blade-preview.png.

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
OLD_ORIGIN = (67, 107)  # marks are now in the current cells, so old-sword frames are left as they are
NEW_SWORD = ('idle_', 'run_', 'slash_', 'power_', 'block_', 'cast_', 'thrust', 'win_', 'hurt_', 'down_')
LIGHT = 430


def layout() -> dict[str, int]:
    text = SHEET_TS.read_text()
    return {k: int(re.search(rf'{k}: (\d+)', text).group(1)) for k in ('frameWidth', 'frameHeight', 'originX', 'originY')}


def frame_order() -> list[str]:
    block = SHEET_TS.read_text().split('export const HERO_FRAMES = {')[1].split('}')[0]
    return [m.group(1) for m in re.finditer(r'(\w+): \d+,', block)]


def is_blade(p: tuple[int, int, int, int]) -> bool:
    r, g, b, a = p
    return a > 0 and r + g + b >= LIGHT and b >= r - 12


def components(points: set[tuple[int, int]]) -> list[list[tuple[int, int]]]:
    seen: set[tuple[int, int]] = set()
    out = []
    for start in points:
        if start in seen:
            continue
        stack, comp = [start], []
        seen.add(start)
        while stack:
            x, y = stack.pop()
            comp.append((x, y))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (x + dx, y + dy)
                    if n in points and n not in seen:
                        seen.add(n)
                        stack.append(n)
        out.append(comp)
    return out


TUBE = 8  # only light pixels this close to the old mark count (keeps out eyes and the swing arc)


def dist_to_seg(x: float, y: float, m: list[int]) -> float:
    dx, dy = m[2] - m[0], m[3] - m[1]
    t = max(-0.3, min(1.3, ((x - m[0]) * dx + (y - m[1]) * dy) / (dx * dx + dy * dy or 1)))
    return math.hypot(x - (m[0] + t * dx), y - (m[1] + t * dy))


def detect(cell: Image.Image, hint: list[int]) -> list[int] | None:
    px = cell.load()
    pts = {
        (x, y)
        for y in range(cell.height)
        for x in range(cell.width)
        if is_blade(px[x, y]) and dist_to_seg(x, y, hint) <= TUBE
    }
    comps = sorted(components(pts), key=len, reverse=True)
    if not comps or len(comps[0]) < 8:
        return None
    blade = comps[0]
    # Join other streaks lying along the same line (a hand or the crossguard can split the blade).
    cx = sum(x for x, _ in blade) / len(blade)
    cy = sum(y for _, y in blade) / len(blade)
    sxx = sum((x - cx) ** 2 for x, _ in blade)
    syy = sum((y - cy) ** 2 for _, y in blade)
    sxy = sum((x - cx) * (y - cy) for x, y in blade)
    ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
    ux, uy = math.cos(ang), math.sin(ang)
    for comp in comps[1:]:
        if len(comp) < 3:
            continue
        mx = sum(x for x, _ in comp) / len(comp)
        my = sum(y for _, y in comp) / len(comp)
        off = abs((mx - cx) * -uy + (my - cy) * ux)
        if off <= 2.0:
            blade = blade + comp
    ts = [((x - cx) * ux + (y - cy) * uy, x, y) for x, y in blade]
    lo = min(ts)
    hi = max(ts)
    ends = [(lo[1], lo[2]), (hi[1], hi[2])]

    def cost(e_hilt: tuple[int, int], e_tip: tuple[int, int]) -> float:
        return math.hypot(e_hilt[0] - hint[0], e_hilt[1] - hint[1]) + math.hypot(e_tip[0] - hint[2], e_tip[1] - hint[3])

    # The pose is the same as in the old art, so the hilt end is the one nearer the old hilt.
    hilt, tip = (ends[0], ends[1]) if cost(ends[0], ends[1]) <= cost(ends[1], ends[0]) else (ends[1], ends[0])
    return [hilt[0], hilt[1], tip[0], tip[1]]


def main() -> None:
    lay = layout()
    w, h = lay['frameWidth'], lay['frameHeight']
    sheet = Image.open(SHEET_PNG).convert('RGBA')
    cols = sheet.width // w
    data = json.loads(MARKS.read_text())
    dx, dy = lay['originX'] - OLD_ORIGIN[0], lay['originY'] - OLD_ORIGIN[1]
    for i, name in enumerate(frame_order()):
        if name.startswith(NEW_SWORD):
            cell = sheet.crop(((i % cols) * w, (i // cols) * h, (i % cols) * w + w, (i // cols) * h + h))
            old = data['boy'][name]
            mark = detect(cell, [old[0] + dx, old[1] + dy, old[2] + dx, old[3] + dy])
            if mark is None:
                raise SystemExit(f'{name}: no blade found')
            data['boy'][name] = mark
            print(name, mark)
        else:
            m = data['boy'][name]
            data['boy'][name] = [m[0] + dx, m[1] + dy, m[2] + dx, m[3] + dy]
    MARKS.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
