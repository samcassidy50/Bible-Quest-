#!/usr/bin/env python3
"""Repaints the sword in the run frames so it is as long and as wide as the idle sword (both heroes).

While running the blade trails behind and half of it hides under the cape, so it looks shorter and
thinner than in idle. For each run frame this takes the blade line (art/hero-blades.json, snapped
like the glow painter does), pushes the tip out to the hero's idle blade length, and paints the
whole blade again three pixels wide: a shaded top edge, a bright body, a dark outline, tapering to
a point. It only paints over empty pixels, old blade and outline, never over the hero's body or
cape. The tip mark in the JSON moves to match. Running it twice changes nothing more.

Run after process_hero.py and unify_blade.py, before paint_blade_glow.py:
    python3 scripts/art/extend_run_blade.py
"""
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paint_blade_glow import CORE_RADIUS, HEROES, MARKS, Cell, dist_to_segment, frame_order, sheet_layout, snap  # noqa: E402


def idle_colours(cell: Cell, seg: tuple[int, int, int, int]) -> tuple[tuple, tuple, tuple]:
    """Bright, shade and outline colours of the idle blade."""
    blade: Counter = Counter()
    edge: Counter = Counter()
    for y in range(cell.h):
        for x in range(cell.w):
            r, g, b, a = cell.px[x, y]
            if a == 0:
                continue
            d = dist_to_segment(x, y, seg)
            if d <= CORE_RADIUS and cell.light(x, y):
                blade[(r, g, b)] += 1
            elif 1.5 < d <= 2.6 and r + g + b < 260:
                edge[(r, g, b)] += 1
    (bright, _), (shade, _) = sorted(blade.items(), key=lambda kv: -sum(kv[0]))[:1] + sorted(
        blade.items(), key=lambda kv: -kv[1]
    )[1:2] or [((250, 230, 183), 0), ((237, 198, 139), 0)]
    return bright, shade, edge.most_common(1)[0][0]


def repaint(cell: Cell, seg: tuple[int, int, int, int], length: float, cols) -> None:
    bright, shade, outline = cols
    x0, y0, x1, y1 = seg
    cur = math.hypot(x1 - x0, y1 - y0)
    dx, dy = (x1 - x0) / cur, (y1 - y0) / cur
    nx, ny = (dy, -dx) if dx >= 0 else (-dy, dx)  # perpendicular, pointing up the sprite
    if ny > 0:
        nx, ny = -nx, -ny
    px, w, h = cell.px, cell.w, cell.h
    # Where the visible blade starts: keep the hilt end of the old line.
    start = 0.18 * cur
    end = max(cur, length) - 0  # tip distance from the hilt
    body: dict[tuple[int, int], tuple] = {}
    steps = int((end - start) * 4)
    for i in range(steps + 1):
        t = start + i / 4
        cx, cy = x0 + dx * t, y0 + dy * t
        to_tip = end - t
        width = 3 if to_tip > 2.2 else 2 if to_tip > 1.0 else 1
        offsets = {3: (-1, 0, 1), 2: (-1, 0), 1: (0,)}[width]
        for o in offsets:
            p = (round(cx + nx * o), round(cy + ny * o))
            col = shade if o == -1 and width > 1 else bright
            if p not in body or col == bright:
                body[p] = col

    def free(x: int, y: int) -> bool:
        r, g, b, a = px[x, y]
        return a == 0 or r + g + b < 260 or (r, g, b) in (bright, shade)

    for (x, y), col in body.items():
        if 0 <= x < w and 0 <= y < h and free(x, y):
            px[x, y] = (*col, 255)
    for (x, y) in body:
        for ax in (-1, 0, 1):
            for ay in (-1, 0, 1):
                q = (x + ax, y + ay)
                if q not in body and 0 <= q[0] < w and 0 <= q[1] < h and px[q][3] == 0:
                    px[q] = (*outline, 255)


def main() -> None:
    marks_all = json.loads(MARKS.read_text())
    order = frame_order()
    for kind in ('boy', 'girl'):
        png, ts, _ = HEROES[kind]
        lay = sheet_layout(ts)
        w, h = lay['frameWidth'], lay['frameHeight']
        sheet = Image.open(png).convert('RGBA')
        cols = sheet.width // w
        marks = marks_all[kind]
        idle_cell = Cell(sheet, 0, 0, w, h)
        idle_seg = snap(idle_cell, marks['idle_0'])
        target = math.hypot(idle_seg[2] - idle_seg[0], idle_seg[3] - idle_seg[1])
        colours = idle_colours(idle_cell, idle_seg)
        for i, name in enumerate(order):
            if not name.startswith('run_'):
                continue
            x0, y0 = (i % cols) * w, (i // cols) * h
            src = Cell(sheet, x0, y0, w, h)
            seg = snap(src, marks[name])
            cur = math.hypot(seg[2] - seg[0], seg[3] - seg[1])
            length = max(cur, target)
            repaint(src, seg, length, colours)
            sheet.paste(src.img, (x0, y0))
            ux, uy = (seg[2] - seg[0]) / cur, (seg[3] - seg[1]) / cur
            marks[name] = [seg[0], seg[1], round(seg[0] + ux * length), round(seg[1] + uy * length)]
            print(f'{kind} {name}: {cur:.1f} -> {length:.1f}px', file=sys.stderr)
        sheet.save(png, optimize=True)
    text = json.dumps(marks_all, indent=2)
    text = re.sub(r'\[\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+)\s*\]', r'[\1, \2, \3, \4]', text)
    MARKS.write_text(text + '\n')


if __name__ == '__main__':
    main()
