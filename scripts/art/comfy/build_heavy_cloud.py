"""Build the thunder cloud's charging and heavy-attack sheet from one body and two redrawn faces.

    python build_heavy_cloud.py <parts dir> <out.png>

Qwen-Image-Edit drew the same cloud twice more (gen_qwen_edit.py, CELL=1024, seed 7), changing only
the face: <parts>/charge/idle-0.png grits its teeth, <parts>/roar/idle-0.png roars. Those faces are
laid on <parts>/body.png, so no frame can drift, and code does the rest: the swelling, the shaking,
the light inside and the lightning crawling over it (Qwen's own bolts are left out, as they stand still).

Three rows of eight 352px cells, drawn at the scale of thunder-cloud-smooth.png with its feet at
(176, 320), so the game can swap between the sheets in place:
  row 0, charge: 0-3 gather once, 4-7 loop while the foe waits for its next turn
  row 1, heavy:  0-1 wind up, 2-5 roar (the bolt itself is drawn by the game), 6-7 spent
Needs numpy and scipy (ComfyUI's embedded Python). Also writes <parts>/sheet-preview.png."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

SRC, OUT = sys.argv[1:3]
SCALE = 4                          # working px per sheet px
CELL, COLS = 352, 8
W = CELL * SCALE
OFF = (48 * SCALE, 80 * SCALE)     # where the 1024px source picture sits in the cell
ANCHOR = (510, 690)                # bottom middle of the cloud in the source
YY, XX = np.mgrid[0:1024, 0:1024].astype(float)
BG = np.array([180, 179, 182.0])


def load(name):
    return np.asarray(Image.open(f"{SRC}/{name}").convert("RGB")).astype(float)


def blob(diff, limit):
    """The largest solid shape that differs from the grey, as a soft mask."""
    lab, n = ndi.label(diff > limit)
    sizes = ndi.sum(np.ones_like(lab), lab, range(1, n + 1))
    solid = ndi.binary_fill_holes(lab == 1 + int(np.argmax(sizes)))
    return ndi.gaussian_filter(ndi.binary_erosion(solid, iterations=1).astype(float), 1.0)


def oval(cx, cy, rx, ry, soft):
    d = np.hypot((XX - cx) / rx, (YY - cy) / ry)
    return np.clip((1 - d) * min(rx, ry) / soft, 0, 1)


body = load("body.png")
body_a = blob(np.sqrt(((body - BG) ** 2).sum(2)), 45)


def with_face(picture, mask, extra):
    """The body with `picture` inside `mask`; `extra` is alpha the face adds outside the body."""
    m = mask[..., None]
    rgb = body * (1 - m) + picture * m
    a = np.maximum(body_a, extra)
    return np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8)


charge, roar, hurt = load("charge/idle-0.png"), load("roar/idle-0.png"), load("hurt.png")
calm = with_face(body, np.zeros((1024, 1024)), 0)
grit = with_face(charge, np.maximum(oval(420, 525, 150, 85, 22), oval(435, 622, 95, 60, 16)), 0)
jaw = oval(470, 658, 118, 148, 10)   # the open mouth hangs below the cloud's edge
jaw_a = blob(np.sqrt(((roar - BG) ** 2).sum(2)), 45) * (jaw > 0)
howl = with_face(roar, np.maximum(oval(440, 505, 185, 115, 22), jaw), jaw_a)

wince = with_face(hurt, np.maximum(oval(420, 525, 165, 95, 22), oval(435, 622, 125, 80, 16)), 0)

FACES = {k: Image.fromarray(v, "RGBA") for k, v in {"calm": calm, "grit": grit, "howl": howl, "wince": wince}.items()}


def place(im, sx, sy, dx, dy):
    """Scales a 1024px picture about the cloud's foot and moves it (in sheet px)."""
    ox, oy = OFF[0] + ANCHOR[0] + dx * SCALE, OFF[1] + ANCHOR[1] + dy * SCALE
    return im.transform(
        (W, W), Image.AFFINE,
        (1 / sx, 0, ANCHOR[0] - ox / sx, 0, 1 / sy, ANCHOR[1] - oy / sy), Image.BICUBIC)


def bolt(rng, start, angle, length):
    pts, (x, y) = [start], start
    n = max(3, int(length / 34))
    for i in range(n):
        a = angle + rng.uniform(-0.75, 0.75)
        x, y = x + math.cos(a) * length / n, y + math.sin(a) * length / n
        pts.append((x, y))
    return pts


def lightning(img, seed, count, length, thick):
    """Fresh arcs over the cloud's puffs, starting on it and reaching out past its edge."""
    rng = np.random.default_rng(seed)
    cx, cy = OFF[0] + 520, OFF[1] + 480
    glow, core = Image.new("L", (W, W)), Image.new("L", (W, W))
    dg, dc = ImageDraw.Draw(glow), ImageDraw.Draw(core)
    for i in range(count):
        a = -math.pi * (0.02 + 0.96 * (i + rng.uniform(0.1, 0.9)) / count)   # round the top half
        if i % 4 == 3:
            a = rng.choice([0.25, math.pi - 0.25]) + rng.uniform(-0.2, 0.2)  # and out of the sides
        start = (cx + math.cos(a) * 235, cy + math.sin(a) * 150)
        pts = bolt(rng, start, a, length * rng.uniform(0.7, 1.15))
        for j in range(len(pts) - 1):
            w = max(2, thick * (1 - j / len(pts)))
            dg.line(pts[j:j + 2], 255, int(w * 2.4))
            dc.line(pts[j:j + 2], 255, int(w))
        if len(pts) > 4:
            twig = bolt(rng, pts[2], a + rng.choice([-0.9, 0.9]), length * 0.4)
            dg.line(twig, 255, int(thick * 1.4))
            dc.line(twig, 255, max(2, int(thick * 0.5)))
    halo = glow.filter(ImageFilter.GaussianBlur(16)).point(lambda v: min(255, int(v * 0.8)))
    edge = glow.filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * 0.95))
    for colour, mask in (((255, 190, 40), halo), ((255, 205, 60), edge), ((255, 253, 225), core)):
        img.alpha_composite(Image.merge("RGBA", [Image.new("L", (W, W), c) for c in colour] + [mask]))
    return img


def lit(img, k):
    """Golden light under the cloud's belly, caught by the puffs' own highlights; the top stays dark."""
    if not k:
        return img
    a = np.asarray(img).astype(float)
    lum = a[..., :3].mean(2) / 255
    y = np.arange(W)[:, None]
    low = np.clip((y - (OFF[1] + 260)) / 440, 0, 1) ** 2.2
    amount = (k * a[..., 3] / 255 * 1.25 * low * np.clip(lum * 2.6, 0.2, 1))[..., None]
    a[..., :3] = a[..., :3] * (1 - amount * np.array([0, 0.15, 0.75])) + amount * np.array([215, 120, 0])
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def frame(face, sx=1.0, sy=1.0, dx=0, dy=0, light=0.0, arcs=0, length=170, thick=11, seed=0):
    img = lit(place(FACES[face], sx, sy, dx, dy), light)
    return lightning(img, seed, arcs, length, thick) if arcs else img


CHARGE = [
    frame("calm", 1.05, 0.90, light=0.10),                                             # squashes down
    frame("grit", 0.97, 1.05, dy=-3, light=0.25, arcs=3, length=110, thick=8, seed=1),
    frame("grit", 1.05, 1.08, dx=-1, dy=-4, light=0.42, arcs=5, length=150, seed=2),
    frame("grit", 1.13, 1.13, dy=-5, light=0.62, arcs=8, length=200, thick=13, seed=3),  # the flare
    frame("grit", 1.09, 1.09, dx=-1, dy=-5, light=0.42, arcs=5, seed=4),                 # held loop
    frame("grit", 1.10, 1.11, dx=1, dy=-6, light=0.52, arcs=6, length=185, seed=5),
    frame("grit", 1.09, 1.10, dx=-1, dy=-6, light=0.44, arcs=5, length=160, seed=6),
    frame("grit", 1.10, 1.08, dx=1, dy=-5, light=0.55, arcs=6, seed=7),
]
HEAVY = [
    frame("grit", 1.17, 0.92, dx=2, light=0.6, arcs=6, seed=11),
    frame("grit", 1.02, 1.20, dx=6, dy=-8, light=0.8, arcs=9, length=210, thick=13, seed=12),
    frame("howl", 1.14, 1.08, dx=-7, light=0.65, arcs=9, length=220, thick=14, seed=13),
    frame("howl", 1.11, 1.10, dx=-4, dy=-2, light=0.55, arcs=7, length=190, seed=14),
    frame("howl", 1.13, 1.07, dx=-6, light=0.6, arcs=7, length=190, seed=15),
    frame("howl", 1.08, 1.05, dx=-3, light=0.35, arcs=4, length=130, thick=9, seed=16),
    frame("calm", 1.06, 0.88, dy=2),                                                   # spent
    frame("calm", 0.99, 0.98),
]
HURT = [                                                                               # struck while charged
    frame("wince", 1.18, 0.98, dx=8, light=0.7, arcs=3, seed=21),
    frame("wince", 1.03, 1.14, dx=13, dy=-5, light=0.4, arcs=9, length=215, thick=13, seed=22),
    frame("wince", 1.12, 1.03, dx=7, dy=-3, light=0.15),
    frame("wince", 1.08, 1.07, dx=10, dy=-5, light=0.35, arcs=4, length=130, seed=23),
    frame("wince", 1.11, 1.05, dx=5, dy=-4, light=0.2, arcs=2, length=110, seed=24),
    frame("wince", 1.09, 1.08, dx=7, dy=-5, light=0.35, arcs=4, length=150, seed=25),
    frame("grit", 1.13, 1.04, dx=2, dy=-4, light=0.45, arcs=5, seed=26),
    frame("grit", 1.11, 1.12, dy=-5, light=0.6, arcs=7, length=195, seed=27),
]

sheet = Image.new("RGBA", (CELL * COLS, CELL * 3))
for r, frames in enumerate([CHARGE, HEAVY, HURT]):
    for c, f in enumerate(frames):
        p = np.asarray(f).astype(float)
        a = p[..., 3:] / 255                                 # average premultiplied, or edges go dark
        q = np.dstack([p[..., :3] * a, a]).reshape(CELL, SCALE, CELL, SCALE, 4).mean((1, 3))
        q[..., :3] = np.where(q[..., 3:] > 0, q[..., :3] / np.maximum(q[..., 3:], 1e-4), 0)
        q[..., 3] *= 255
        small = q.clip(0, 255).round().astype(np.uint8)
        if max(small[[0, -1], :, 3].max(), small[:, [0, -1], 3].max()) > 24:
            print(f"WARNING row {r} frame {c} touches the edge of its cell and will look cut off")
        sheet.paste(Image.fromarray(small, "RGBA"), (c * CELL, r * CELL))
sheet.save(OUT, quality=90, alpha_quality=100, method=6)
prev = Image.new("RGBA", sheet.size, (96, 108, 132, 255))
prev.alpha_composite(sheet)
prev.save(f"{SRC}/sheet-preview.png")
print("done", OUT, os.path.getsize(OUT) // 1024, "KB")
