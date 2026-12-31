"""Paints the game's smooth card and menu frame: cream paper in a rounded gold rim.

    python scripts/art/paint_ui.py

Needs Pillow, numpy and scipy. Writes src/assets/ui/panel-smooth.webp, two picture pixels to each
design pixel. src/scenes/ui/pixelUi.ts stretches its middle to any size and keeps the outer SLICE
design pixels as they are, so nothing but plain paper and straight rim may lie inside them.
"""

from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

OUT = Path(__file__).resolve().parents[2] / "src" / "assets" / "ui" / "panel-smooth.webp"
DENSITY = 2
SLICE = 28  # keep in sync with pixelUi.ts
SIDE = 2 * SLICE + 200
GOLD = ("6e3f0e", "b8741c", "e9ae3a", "ffdc7a", "fff6cf")
PAPER = ("e6c98f", "f5e3b8", "fcefd0", "fff6e0")

n = SIDE * DENSITY
yy, xx = (np.mgrid[0:n, 0:n] + 0.5) / DENSITY


def rgb(h):
    return np.array([int(h[i : i + 2], 16) for i in (0, 2, 4)], float)


def ramp(t, colours):
    c = np.array([rgb(h) for h in colours])
    t = np.clip(t, 0, 1) * (len(c) - 1)
    return np.stack([np.interp(t, range(len(c)), c[:, k]) for k in range(3)], -1)


def inside(inset, r):
    """How far each point lies inside a rounded square drawn `inset` from the edge."""
    half = SIDE / 2 - inset - r
    qx, qy = np.abs(xx - SIDE / 2) - half, np.abs(yy - SIDE / 2) - half
    return r - np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) - np.minimum(np.maximum(qx, qy), 0)


def cover(d):
    return np.clip(d * DENSITY + 0.5, 0, 1)


def main():
    colour, alpha = np.zeros((n, n, 3)), np.zeros((n, n))

    def over(col, a):
        nonlocal colour, alpha
        colour = np.asarray(col, float) * a[..., None] + colour * (1 - a[..., None])
        alpha = a + alpha * (1 - a)

    outer = inside(0, 20)
    over(rgb("5a2f0e"), cover(outer))
    # The rim: a rounded gold moulding 6 px wide, lit from the upper left.
    rim = inside(2, 18)
    gy, gx = np.gradient(ndi.gaussian_filter(rim, 1.5))
    lit = (gx * 0.55 + gy * 0.85) / (np.hypot(gx, gy) + 1e-6)
    t = np.clip(rim / 6, 0, 1)
    gold = 0.5 + lit * 0.32 * (1 - 2 * t) + 0.16 * np.exp(-(((t - 0.32) / 0.16) ** 2))
    over(ramp(gold, GOLD), cover(rim) * (1 - cover(inside(8, 12))))
    over(rgb("7a4512"), cover(inside(8, 13)))
    paper = inside(9.5, 12)
    over(ramp(0.35 + 0.65 * np.clip(paper / 16, 0, 1), PAPER), cover(paper))
    over((255, 255, 255), cover(paper) * (1 - cover(inside(11.5, 10))) * 0.5)
    col = np.divide(colour, alpha[..., None], out=np.zeros_like(colour), where=alpha[..., None] > 0)
    im = Image.fromarray(np.dstack([col, alpha * 255]).round().clip(0, 255).astype("uint8"), "RGBA")
    im.save(OUT, lossless=True, method=6)
    print(OUT.name, im.size, f"{OUT.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
