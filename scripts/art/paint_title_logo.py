"""Paints the title screen's logo: "Bible Quest" in bevelled gold over a sword.

    python scripts/art/paint_title_logo.py [--font berkshire-swash] [--out FILE]

Needs Pillow, numpy and scipy. Writes src/assets/title/logo.webp at twice its size on screen.
The lettering is an open-licence font (OFL, kept with its licence in art/title-logo/).
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / "art" / "title-logo"
SS = 2  # painted at twice the saved size, then shrunk, for smooth edges
W, H = 1400 * SS, 440 * SS
INK = (52, 24, 12)
# Widths in the saved picture: how tall the letters are, and how far they rise in the middle.
STYLE = {
    "berkshire-swash": {"size": 262, "arch": 16, "base": 262, "gap": 0},
    "cinzel-decorative": {"size": 178, "arch": 14, "base": 236, "gap": 2},
}


def ramp(t, stops):
    """Colour along `stops` [(position, rgb), ...] for every value of t."""
    xs = [s[0] for s in stops]
    return np.stack([np.interp(t, xs, [s[1][c] for s in stops]) for c in range(3)], -1)


def letters(font_name):
    """Mask of the words, each letter lifted along a gentle arch."""
    st = STYLE[font_name]
    font = ImageFont.truetype(str(FONTS / f"{font_name}.ttf"), st["size"] * SS)
    text = "Bible Quest"
    total = font.getlength(text) + st["gap"] * SS * (len(text) - 1)
    left = (W - total) / 2
    mask = Image.new("L", (W, H), 0)
    draw = ImageDraw.Draw(mask)
    for i, ch in enumerate(text):
        # Measured from the whole word, so the font's own kerning is kept.
        x = left + font.getlength(text[: i + 1]) - font.getlength(ch) + st["gap"] * SS * i
        u = (x + font.getlength(ch) / 2 - W / 2) / (total / 2)
        y = (st["base"] - st["arch"] * (1 - u * u)) * SS
        glyph = Image.new("L", (W, H), 0)
        ImageDraw.Draw(glyph).text((x, y), ch, font=font, fill=255, anchor="ls")
        mask.paste(255, (0, 0), glyph)
    return np.asarray(mask, float) / 255


def over(dst, rgb, alpha):
    """Lays a colour (one, or one per pixel) over a premultiplied RGBA picture."""
    a = alpha[..., None]
    dst[..., :3] = np.asarray(rgb, float) * a + dst[..., :3] * (1 - a)
    dst[..., 3:] = a + dst[..., 3:] * (1 - a)


def grow(mask, px):
    """The mask spread outwards by px saved pixels, with a soft edge."""
    d = ndi.distance_transform_edt(mask < 0.5)
    return np.clip(px * SS - d + 0.5, 0, 1)


def bevel(mask, width):
    """Light on a rounded edge: from -1 (in shade) to 1 (lit from the upper left)."""
    d = ndi.distance_transform_edt(mask > 0.5) / (width * SS)
    height = np.sqrt(np.clip(1 - (1 - np.clip(d, 0, 1)) ** 2, 0, 1)) * width * SS
    height = ndi.gaussian_filter(height, 1.6 * SS)
    gy, gx = np.gradient(height)
    return np.clip((gx * 0.45 + gy * 0.9) / 1.1, -1, 1)


def shape(points):
    im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).polygon([(x * SS, y * SS) for x, y in points], fill=255)
    return np.asarray(im, float) / 255


def ellipse(cx, cy, rx, ry):
    im = Image.new("L", (W, H), 0)
    box = [(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS]
    ImageDraw.Draw(im).ellipse(box, fill=255)
    return np.asarray(im, float) / 255


GOLD = [(0, (255, 250, 205)), (0.38, (255, 220, 105)), (0.62, (247, 176, 48)), (1, (205, 104, 22))]


def gold(mask, y0, y1, width):
    yy = np.mgrid[0:H, 0:W][0] / SS
    col = ramp((yy - y0) / (y1 - y0), GOLD)
    lit = bevel(mask, width)[..., None]
    col = col + np.clip(lit, 0, 1) * (np.array([255, 253, 232]) - col) * 0.85
    return col + np.clip(-lit, 0, 1) * (np.array([140, 58, 14]) - col) * 0.75


def sword(pic, cy):
    """A sword lying under the words, its point to the right like the hero's way forward."""
    x0, x1 = 330, 1130
    blade = shape([(x0, cy - 11), (x1 - 46, cy - 9), (x1, cy), (x1 - 46, cy + 9), (x0, cy + 11)])
    grip = shape([(x0 - 82, cy - 7), (x0, cy - 8), (x0, cy + 8), (x0 - 82, cy + 7)])
    guard = np.maximum(
        shape([(x0 - 8, cy - 32), (x0 + 6, cy - 36), (x0 + 12, cy), (x0 + 6, cy + 36), (x0 - 8, cy + 32), (x0 - 4, cy)]),
        ellipse(x0 + 2, cy, 13, 13),
    )
    pommel = ellipse(x0 - 90, cy, 14, 14)
    whole = np.maximum.reduce([blade, grip, guard, pommel])
    over(pic, INK, np.roll(grow(whole, 6), 4 * SS, 0) * 0.55)
    over(pic, INK, grow(whole, 5))
    yy, xx = np.mgrid[0:H, 0:W] / SS
    steel = np.where((yy < cy)[..., None], (240, 248, 255), (150, 176, 208)).astype(float)
    glint = np.exp(-(((xx - 760 + (yy - cy) * 1.5) / 60) ** 2))[..., None]
    over(pic, steel + (255 - steel) * glint * 0.9, blade)
    wrap = ((xx + (yy - cy) * 0.6) % 14 < 4)[..., None]
    over(pic, np.where(wrap, (92, 46, 22), (156, 88, 42)), grip)
    metal = np.maximum(guard, pommel)
    over(pic, gold(metal, cy - 36, cy + 36, 6), metal)
    gem = ellipse(x0 + 2, cy, 7, 7)
    over(pic, ramp((yy - cy + 7) / 14, [(0, (150, 214, 255)), (1, (28, 84, 190))]), gem)


def paint(font_name):
    mask = letters(font_name)
    pic = np.zeros((H, W, 4))
    st = STYLE[font_name]
    base, tall = st["base"], st["size"] * 0.78
    edge = grow(mask, 9)
    # A warm light round the words, which keeps them clear of a bright sky.
    halo = ndi.gaussian_filter(grow(mask, 16), 13 * SS)
    over(pic, (70, 28, 60), np.clip(halo * 0.55, 0, 1))
    sword(pic, 330)
    # Thickness: the outline repeated downwards, darkest at the foot.
    for dy in range(12, 0, -1):
        over(pic, np.array([88, 38, 14]) if dy < 9 else np.array(INK), np.roll(edge, dy * SS, 0))
    over(pic, INK, edge)
    over(pic, (255, 236, 170), grow(mask, 2.5) * 0.9)
    over(pic, INK, grow(mask, 1) * 0.55)
    col = gold(mask, base - tall, base + 14, 8)
    # Brush grain, so the gold looks painted like the scenery.
    grain = ndi.gaussian_filter(np.random.default_rng(7).normal(size=(H, W)), (2 * SS, 14 * SS))
    col = np.clip(col * (1 + grain / grain.std() * 0.018)[..., None], 0, 255)
    over(pic, col, mask)
    a = pic[..., 3:]
    rgb = np.divide(pic[..., :3], a, out=np.zeros_like(pic[..., :3]), where=a > 0)
    out = Image.fromarray(np.concatenate([rgb, a * 255], -1).round().clip(0, 255).astype("uint8"), "RGBA")
    return out.resize((W // SS, H // SS), Image.LANCZOS)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", choices=STYLE, default="berkshire-swash")
    ap.add_argument("--out", type=Path, default=ROOT / "src" / "assets" / "title" / "logo.webp")
    args = ap.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    logo = paint(args.font)
    logo.save(args.out, quality=92, method=6)
    print(args.out, logo.size)
