"""Soften the hard pixel blocks of a --scale 4 guide sheet, so Qwen-Image-Edit draws smooth lines
instead of copying the stair-steps.

    python soften_guide.py <4x guide sheet> <out.png> [blur radius, default 2.2]

Each 512px cell is blurred on its own (premultiplied, so edges get no dark fringe). Needs numpy
(ComfyUI's embedded Python has it)."""
import sys
import numpy as np
from PIL import Image, ImageFilter

SRC, OUT = sys.argv[1:3]
RADIUS = float(sys.argv[3]) if len(sys.argv) > 3 else 2.2
CELL = 512

guide = Image.open(SRC).convert("RGBA")
out = Image.new("RGBA", guide.size)
for y in range(0, guide.height, CELL):
    for x in range(0, guide.width, CELL):
        a = np.asarray(guide.crop((x, y, x + CELL, y + CELL))).astype(float)
        a[..., :3] *= a[..., 3:] / 255
        a = np.asarray(Image.fromarray(a.astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(RADIUS))).astype(float)
        a[..., :3] = np.clip(a[..., :3] * 255 / np.maximum(a[..., 3:], 1), 0, 255)
        out.paste(Image.fromarray(a.astype(np.uint8), "RGBA"), (x, y))
out.save(OUT)
