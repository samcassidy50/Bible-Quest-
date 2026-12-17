#!/usr/bin/env python3
"""Gives the boy's sword the same two blade colours in every frame of src/assets/hero/hero.png.

The strips were drafted separately, so the blade's light/shade mix drifted between idle and the
attacks. For each frame this takes the blade line from art/hero-blades.json (snapped like the glow
painter does) and repaints its pale pixels: bright along the line, shade just beside it.

Run after process_hero.py and before paint_blade_glow.py:
    python3 scripts/art/unify_blade.py
"""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paint_blade_glow import (  # noqa: E402
    CORE_RADIUS, HEROES, MARKS, Cell, dist_to_segment, frame_order, sheet_layout, snap,
)

BRIGHT = (250, 230, 183)
SHADE = (237, 198, 139)
CENTRE = 0.8  # px from the blade line that stay bright


def main() -> None:
    png, ts, _ = HEROES['boy']
    lay = sheet_layout(ts)
    w, h = lay['frameWidth'], lay['frameHeight']
    sheet = Image.open(png).convert('RGBA')
    cols = sheet.width // w
    marks = json.loads(MARKS.read_text())['boy']
    px = sheet.load()
    for i, name in enumerate(frame_order()):
        x0, y0 = (i % cols) * w, (i // cols) * h
        cell = Cell(sheet, x0, y0, w, h)
        seg = snap(cell, marks[name])
        for y in range(h):
            for x in range(w):
                d = dist_to_segment(x, y, seg)
                if d <= CORE_RADIUS and cell.light(x, y):
                    px[x0 + x, y0 + y] = (*(BRIGHT if d <= CENTRE else SHADE), 255)
    sheet.save(png, optimize=True)
    print('boy blade unified', file=sys.stderr)


if __name__ == '__main__':
    main()
