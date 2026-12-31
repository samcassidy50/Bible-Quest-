"""Paints the chain snarl's parts one by one, large, as guides for gen_qwen_edit.py (CELL=400).

    python scripts/art/comfy/snarl_parts_guide.py <out.png>

Cells, left to right: lock (closed keyhole), lock roaring, lock wincing, chain heap, links and cuff
(iron and rusty link seen flat, the same two edge-on, and the open cuff). build_smooth_snarl.py
puts the redrawn parts back together in the painter's poses.
"""
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import foe_engine
import paint_foes as pf

CELL, SCALE = 100, 4  # native pixels per part cell, and fine pixels per native pixel


def lock(eye, gape):
    c = foe_engine.Canvas()
    pf.paint_lock(c, 42, 74, 0, (1, 1), eye, gape, -1.0, 0)
    return c, 8, 8


def heap():
    c = foe_engine.Canvas()
    pf.snarl_heap(c, 50, 1, 1)
    return c, 0, -45


def bits():
    c = foe_engine.Canvas()
    for y, flat in ((15, True), (38, False)):
        for x, rusty in ((21, False), (63, True)):
            pf.chain_link(c, x, y, 0, flat, 2.3, rusty)
    pf.cuff(c, 42, 77, -math.pi / 2, 0.7, 9.5)
    return c, 8, 8


PARTS = [lambda: lock('open', 0.1), lambda: lock('wide', 1.0), lambda: lock('shut', 0.6), heap, bits]


def paint(i):
    foe_engine.SCALE = SCALE
    c, ox, oy = PARTS[i]()
    c.outline()
    return c.image(CELL, ox, oy)


if __name__ == '__main__':
    size = CELL * SCALE
    sheet = Image.new('RGBA', (size * len(PARTS), size))
    with ProcessPoolExecutor(len(PARTS)) as pool:
        for i, im in enumerate(pool.map(paint, range(len(PARTS)))):
            sheet.paste(im, (i * size, 0))
    sheet.save(sys.argv[1])
    print('wrote', sys.argv[1], sheet.size)
