"""Paints the interface's smooth pieces: the card and menu frame, the stars and the hint arrow.

    python scripts/art/paint_ui.py

Needs Pillow, numpy and scipy. Writes to src/assets/ui/:
  panel-smooth.webp         cream paper in a rounded gold rim, two picture pixels to each design
                            pixel. src/scenes/ui/pixelUi.ts stretches its middle to any size and
                            keeps the outer SLICE design pixels as they are, so nothing but plain
                            paper and straight rim may lie between them.
  star[-empty]-<size>.webp  a star of cut gold, and the same in dull stone for one not earned
  arrow.webp                the double arrow that points at something to tap
(The buttons are drawn by the game itself, in pixelUi.ts.)
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

OUT = Path(__file__).resolve().parents[2] / "src" / "assets" / "ui"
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


def panel():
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
    save(im, "panel-smooth")



def save(im, name):
    path = OUT / f"{name}.webp"
    im.save(path, lossless=True, method=6)
    print(path.name, im.size, f"{path.stat().st_size // 1024} KB")


# The stars and the arrow are painted on a square of N and shrunk.
N = 640
INK = "4a2210"
STAR_GOLD = ("8a4a10", "c97f1c", "f3b43a", "ffdb6e", "fff6c4")
STAR_DULL = ("6b6058", "8d8074", "b0a393", "cdc2b0", "e9e0d0")
STAR_SIZES = (64, 192)


class Piece:
    def __init__(self):
        self.c, self.a = np.zeros((N, N, 3)), np.zeros((N, N))

    def over(self, col, a):
        k = np.clip(a, 0, 1)[..., None]
        self.c = np.asarray(col, float) * k + self.c * (1 - k)
        self.a = k[..., 0] + self.a * (1 - k[..., 0])

    def image(self, size):
        col = np.divide(self.c, self.a[..., None], out=np.zeros_like(self.c), where=self.a[..., None] > 0)
        im = Image.fromarray(np.dstack([col, self.a * 255]).round().clip(0, 255).astype("uint8"), "RGBA")
        return im.resize((size, size), Image.LANCZOS)


def polygon(points):
    im = Image.new("L", (N * 2, N * 2))
    ImageDraw.Draw(im).polygon([(x * 2, y * 2) for x, y in points], fill=255)
    return np.asarray(im.resize((N, N), Image.BOX)) / 255


def outline(mask, px=17):
    return np.clip(px - ndi.distance_transform_edt(mask < 0.5) + 0.5, 0, 1)


def star_points(points, tip, notch, cx, cy):
    out = []
    for k in range(2 * points):
        r, a = (notch if k % 2 else tip), k * np.pi / points
        out.append((cx + np.sin(a) * r, cy - np.cos(a) * r))
    return out


def star(lit):
    """Ten facets meeting in the middle, each one shade by the way it faces the light."""
    tones = STAR_GOLD if lit else STAR_DULL
    pts, middle, pic = star_points(5, 295, 130, 320, 338), (320, 338), Piece()
    whole = polygon(pts)
    pic.over(rgb(INK), outline(whole))
    for k, a in enumerate(pts):
        b = pts[(k + 1) % 10]
        nx, ny = b[1] - a[1], a[0] - b[0]
        shade = 0.5 - (nx * 0.5 + ny * 0.8) / np.hypot(nx, ny) * 0.42
        pic.over(ramp(shade, tones), polygon([a, b, middle]) * (whole > 0.5))
    for k, a in enumerate(pts):
        line = Image.new("L", (N, N))
        ImageDraw.Draw(line).line([a, middle], fill=255, width=5)
        pic.over(rgb(tones[4]), np.asarray(line) / 255 * (0.3 if k % 2 else 0.75) * whole)
    if lit:
        pic.over((255, 255, 255), polygon(star_points(4, 56, 9, 258, 236)))
    return pic


def arrow():
    """Two rounded gold chevrons, the lower one's point near the foot of the picture."""
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    pic = Piece()
    masks = []
    for y in (130, 330):
        m = polygon([(90, y), (165, y - 70), (320, y + 80), (475, y - 70), (550, y), (320, y + 235)])
        masks.append(np.clip((ndi.gaussian_filter(m, 14) - 0.5) * 31 + 0.5, 0, 1))
    for m in masks:
        pic.over(rgb(INK), outline(m))
        d = np.clip(ndi.distance_transform_edt(m > 0.5) / 50, 0, 1)
        gy, gx = np.gradient(ndi.gaussian_filter(np.sqrt(1 - (1 - d) ** 2) * 50, 5))
        pic.over(ramp(0.55 + (gx * 0.5 + gy * 0.8) * 0.42 + (0.5 - yy / N) * 0.2, STAR_GOLD), m)
    for y in (112, 312):
        c, s = np.cos(0.8), np.sin(0.8)
        u, v = (xx - 165) * c + (yy - y) * s, (yy - y) * c - (xx - 165) * s
        pic.over((255, 255, 255), 0.7 * np.exp(-(((u / 34) ** 2 + (v / 11) ** 2) ** 2)))
    return pic


def main():
    panel()
    for name, lit in (("star", True), ("star-empty", False)):
        pic = star(lit)
        for size in STAR_SIZES:
            save(pic.image(size), f"{name}-{size}")
    save(arrow().image(160), "arrow")


if __name__ == "__main__":
    main()
