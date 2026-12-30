"""Paints the blessing stones and the Forge's recipe scrolls, smooth like the action icons.

    python scripts/art/paint_runes.py [--preview]

Needs Pillow, numpy and scipy. Every stone is a small cluster of solid crystals, really built in
3D and lit from the upper left, one shape for each item so a blessing reads without colour too:
sword (ruby) upright six-sided columns, shield (sapphire) square-cut blocks, breastplate (emerald)
rounded many-sided gems, sandals (topaz) pointed shards. Writes src/assets/items/runes-smooth-<cell>.webp
for each cell in CELLS and with --preview art/runes-preview.png. Keep FRAMES, CELLS and ITEMS'
colours in sync with src/scenes/runeIcon.ts and src/core/battle/runes.ts.
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "src" / "assets" / "items"
CELLS = (32, 64, 128, 256)
FRAMES = ["sword", "shield", "breastplate", "sandals"] + [
    f"scroll-{s}" for s in ("sword", "shield", "breastplate", "sandals", "unknown")
]
N = 768  # painted this big, then shrunk
FILL = 0.92  # how much of its cell a picture fills
INK = np.array((62, 28, 22), float)
SEALS = {
    "sword": (0xE0, 0x41, 0x3A),
    "shield": (0x3A, 0x7B, 0xE0),
    "breastplate": (0x2F, 0xB3, 0x5A),
    "sandals": (0xE8, 0xB0, 0x21),
    "unknown": (0x8A, 0x7A, 0x6A),
}
# From deepest shade to brightest light.
TONES = {
    "sword": ("4a0618", "8e0f22", "cf2230", "ef4a44", "ff9a88"),
    "shield": ("12225f", "1f46a6", "3a7be0", "6fb0fa", "c9ecff"),
    "breastplate": ("0a4030", "13784a", "2fb35a", "6fdc84", "d3fbc4"),
    "sandals": ("7c3a0c", "bf6d10", "eeaa1e", "ffd457", "fff6bd"),
    "stone": ("2c2030", "46364a", "655268", "8a7690", "b5a2ba"),
}
LIGHT = np.array((-0.5, -0.72, 0.62))
LIGHT /= np.linalg.norm(LIGHT)


def rgb(h):
    return np.array([int(h[i : i + 2], 16) for i in (0, 2, 4)], float)


def ring(n, r, y, turn=0.0):
    a = np.arange(n) * 2 * np.pi / n + turn
    return np.stack([np.cos(a) * r, np.full(n, y), np.sin(a) * r], -1)


# Solids stand on y = 0 and grow towards -y (up on screen); z points at the viewer.
def column(r, h, cap=0.4):
    """A six-sided column with a low cut cap."""
    return np.concatenate([ring(6, r, 0), ring(6, r, -h), ring(6, r * 0.52, -h - r * cap)])


def shard(r, h):
    """A crystal that widens a little, then comes to a point."""
    return np.concatenate([ring(6, r * 0.62, 0), ring(6, r, -h * 0.6), [[r * 0.08, -h, 0]]])


def block(w, h, d, cut=0.24):
    """A block with its corners cut."""
    p = []
    c = cut * min(w, h, d)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                x, y, z = sx * w / 2, sy * h / 2, sz * d / 2
                p += [(x - sx * c, y, z), (x, y - sy * c, z), (x, y, z - sz * c)]
    return np.array(p) - (0, h / 2, 0)


def cabochon(r, h):
    """An egg-shaped gem cut into rings of facets."""
    rings = [ring(8, r * np.cos(e), -h / 2 - h / 2 * np.sin(e)) for e in np.radians((-70, -34, 4, 40, 68))]
    return np.concatenate(rings)


def place(points, at, tilt=0.0, lean=0.0, turn=0.0):
    """Turns a solid about its own height, leans it sideways, tips it towards us, and moves it."""
    r = Rotation.from_euler("yzx", (turn, tilt, lean), degrees=True)
    return r.apply(points) + np.array(at, float)


STONES = {
    "sword": [
        ("sword", column(74, 215), (-20, 118, -30), -3, 28, 12),
        ("sword", column(56, 160), (92, 120, -10), 8, 28, 28),
        ("sword", column(50, 112), (-112, 132, 30), -10, 28, 5),
        ("sword", column(44, 78), (28, 150, 78), 5, 28, 20),
        ("sword", column(33, 44), (112, 160, 74), 13, 28, 0),
        ("sword", column(30, 34), (-48, 172, 104), -5, 28, 25),
    ],
    "shield": [
        ("shield", block(150, 175, 130), (-32, 92, -40), -16, 24, 38),
        ("shield", block(118, 128, 110), (84, 112, -6), 19, 26, 24),
        ("shield", block(96, 92, 92), (-104, 142, 36), 24, 24, 52),
        ("shield", block(92, 84, 84), (14, 156, 84), -8, 28, 30),
        ("shield", block(58, 54, 54), (120, 162, 74), -20, 26, 12),
    ],
    "breastplate": [
        ("breastplate", cabochon(94, 236), (-6, 122, -40), -7, 20, 10),
        ("breastplate", cabochon(64, 158), (92, 136, -6), 20, 20, 30),
        ("breastplate", cabochon(62, 140), (-94, 146, 20), -26, 20, 0),
        ("breastplate", cabochon(50, 96), (26, 162, 88), 7, 24, 15),
        ("breastplate", cabochon(32, 58), (-40, 170, 104), -14, 22, 6),
    ],
    "sandals": [
        ("sandals", shard(56, 318), (-6, 140, -40), -3, 14, 14),
        ("sandals", shard(42, 226), (40, 142, -10), 27, 14, 30),
        ("sandals", shard(42, 206), (-44, 144, -4), -33, 14, 8),
        ("sandals", shard(32, 138), (66, 154, 36), 50, 18, 20),
        ("sandals", shard(32, 136), (-68, 156, 40), -58, 18, 0),
        ("sandals", shard(32, 118), (8, 160, 82), 7, 22, 24),
        ("stone", block(216, 48, 104), (4, 186, 54), 0, 20, 12),
    ],
}


class Canvas:
    def __init__(self):
        self.c = np.zeros((N, N, 3))
        self.a = np.zeros((N, N))

    def over(self, colour, alpha):
        alpha = np.clip(alpha, 0, 1)
        k = alpha[..., None]
        self.c = np.asarray(colour, float) * k + self.c * (1 - k)
        self.a = alpha + self.a * (1 - alpha)

    def image(self):
        """Cut to its contents and centred, filling FILL of a square."""
        col = np.divide(self.c, self.a[..., None], out=np.zeros_like(self.c), where=self.a[..., None] > 0)
        im = Image.fromarray(np.dstack([col, self.a * 255]).round().clip(0, 255).astype("uint8"), "RGBA")
        im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
        side = round(max(im.size) / FILL)
        out = Image.new("RGBA", (side, side))
        out.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
        return out


def spread(mask, px):
    return np.clip(px - ndi.distance_transform_edt(~mask) + 0.5, 0, 1)


def edges(ids, px):
    """Soft lines where neighbouring pixels belong to different things."""
    e = np.zeros(ids.shape, bool)
    e[:, 1:] |= ids[:, 1:] != ids[:, :-1]
    e[1:] |= ids[1:] != ids[:-1]
    return np.clip(px / 2 - ndi.distance_transform_edt(~e) + 0.5, 0, 1)


def stone(name):
    k = 1.28  # painted pixels to a unit
    yy, xx = np.mgrid[0:N, 0:N]
    X, Y = (xx - N / 2) / k, (yy - N * 0.56) / k
    depth = np.full((N, N), -np.inf)
    solid, face = np.full((N, N), -1), np.full((N, N), -1)
    normals, kinds, spans = [], [], []
    for i, (kind, points, at, tilt, lean, turn) in enumerate(STONES[name]):
        p = place(points, at, tilt, lean, turn)
        planes = np.unique(ConvexHull(p).equations.round(5), axis=0)
        front, back = np.full((N, N), np.inf), np.full((N, N), -np.inf)
        which = np.zeros((N, N), int)
        out = np.zeros((N, N), bool)
        for nx, ny, nz, d in planes:
            s = nx * X + ny * Y + d
            if nz > 1e-4:
                z = -s / nz
                near = z < front
                front[near] = z[near]
                which[near] = len(normals)
            elif nz < -1e-4:
                back = np.maximum(back, -s / nz)
            else:
                out |= s > 0
            normals.append((nx, ny, nz))
            kinds.append(kind)
        hit = (front >= back) & ~out & (front > depth)
        depth[hit], solid[hit], face[hit] = front[hit], i, which[hit]
        spans.append((p[:, 1].min(), p[:, 1].max()))
    inside = solid >= 0
    normals = np.array(normals)
    col = np.zeros((N, N, 3))
    rng = np.random.default_rng(5)
    for f in np.unique(face[inside]):
        m = face == f
        n = normals[f]
        top, foot = spans[solid[m][0]]
        up = np.clip((foot - Y[m]) / (foot - top), 0, 1)
        # Each facet is one tone, brightening towards its upper left as polished stone does; light
        # that has passed through the gem gathers again low on its shaded side.
        base = 0.36 + 0.55 * float(n @ LIGHT) + rng.uniform(-0.04, 0.04)
        cx, cy = X[m] - X[m].mean(), Y[m] - Y[m].mean()
        size = max(np.ptp(X[m]), np.ptp(Y[m]), 1)
        t = base - (cx * 0.6 + cy) / size * 0.2 + (up - 0.5) * 0.12
        if kinds[f] != "stone":
            t += np.clip(0.4 - base, 0, 0.4) * np.clip(1 - up * 1.8, 0, 1) * 0.9
        tn = np.array([rgb(h) for h in TONES[kinds[f]]])
        t = np.clip(t, 0, 1) * 4
        col[m] = np.stack([np.interp(t, range(5), tn[:, c]) for c in range(3)], -1)
    # Solids behind are darker where one in front meets them.
    for i in range(len(STONES[name])):
        behind = inside & (solid != i) & (depth < np.where(solid == i, depth, np.inf))
        shade = ndi.gaussian_filter((solid == i).astype(float), 11) * behind
        later = ndi.maximum_filter(np.where(solid == i, depth, -np.inf), 25) > depth
        col *= 1 - (shade * later * 0.75)[..., None]
    pic = Canvas()
    pic.over(INK, spread(inside, 10))
    pic.over(col, ndi.gaussian_filter(inside.astype(float), 0.8) * inside)
    light = rgb(TONES[name][4])
    facet = edges(face, 4.5) * inside * ndi.gaussian_filter(1 - edges(solid, 8), 1)
    pic.over(light, facet * np.clip(0.8 - (Y + 60) / 420, 0.2, 0.62) * (np.take(np.array([x == "stone" for x in kinds] + [False]), face) == 0))
    pic.over(rgb(TONES[name][0]) * 0.75, edges(solid, 6) * inside * 0.9)
    # Bright glints on the best lit facets.
    order = sorted(np.unique(face[inside]), key=lambda f: -(normals[f] @ LIGHT) * min((face == f).sum(), 9000) ** 0.4)
    for f in order[:4]:
        if kinds[f] == "stone":
            continue
        m = face == f
        d = ndi.distance_transform_edt(m)
        gx, gy = X[m], Y[m]
        lit = (gx * 0.7 + gy < np.quantile(gx * 0.7 + gy, 0.38)).astype(float)
        g = np.zeros((N, N))
        g[m] = lit
        pic.over((255, 255, 255), ndi.gaussian_filter(g * (d > 9), 2.2) * 0.62 * m)
    sparkle(pic, *SPARKLES[name])
    return pic.image()


SPARKLES = {"sword": (-52, -66, 34), "shield": (-66, -48, 34), "breastplate": (-36, -50, 32), "sandals": (-14, -90, 30)}


def sparkle(pic, x, y, r):
    yy, xx = np.mgrid[0:N, 0:N]
    dx, dy = np.abs((xx - N / 2) / 1.28 - x) / r, np.abs((yy - N * 0.56) / 1.28 - y) / r
    star = np.clip((1 - (np.sqrt(dx) + np.sqrt(dy))) * 7, 0, 1)
    pic.over((255, 255, 255), star * 0.95 * (pic.a > 0.9))


def scroll(seal):
    """A recipe: a parchment rolled at both ends, held by a wax seal in its blessing's colour."""
    pic = Canvas()
    yy, xx = np.mgrid[0:N, 0:N].astype(float)

    def mask(draw):
        im = Image.new("L", (N, N), 0)
        draw(ImageDraw.Draw(im))
        return np.asarray(im) > 127

    rng = np.random.default_rng(3)
    ys = np.linspace(170, 600, 30)
    wob = ndi.gaussian_filter1d(rng.normal(size=(2, 30)), 1.5) * 9
    sheet = mask(lambda d: d.polygon([(196 + w, y) for w, y in zip(wob[0], ys)] + [(572 + w, y) for w, y in zip(wob[1][::-1], ys[::-1])], fill=255))
    rolls = [mask(lambda d, y=y: d.rounded_rectangle((146, y - 46, 622, y + 46), 40, fill=255)) for y in (168, 600)]
    pic.over(INK, spread(sheet | rolls[0] | rolls[1], 10))
    grain = ndi.gaussian_filter(rng.normal(size=(N, N)), (6, 22))
    grain /= grain.std()
    side = np.clip((xx - 196) / 376, 0, 1)
    t = 0.75 - np.abs(side - 0.42) * 0.55 + grain * 0.03
    t -= np.clip(1 - (yy - 214) / 60, 0, 1) * 0.35 + np.clip(1 - (554 - yy) / 40, 0, 1) * 0.15
    parchment = np.array([rgb(h) for h in ("9a6a3a", "cf9f60", "eccb8c", "faeac0")])
    tone = lambda v: np.stack([np.interp(np.clip(v, 0, 1) * 3, range(4), parchment[:, c]) for c in range(3)], -1)
    pic.over(tone(t), sheet)
    ink = np.zeros((N, N), bool)
    for i, w in enumerate((262, 226, 250)):
        y = 266 + i * 50
        xs = np.linspace(250, 250 + w, 40)
        line = [(x, y + 3.5 * np.sin(x / 13 + i)) for x in xs]
        ink |= mask(lambda d, line=line: d.line(line, fill=255, width=13, joint="curve"))
    pic.over((150, 98, 54), ndi.gaussian_filter(ink.astype(float), 1.2) * 0.85)
    for y, m in zip((168, 600), rolls):
        v = (yy - y) / 46
        pic.over(INK, spread(m, 7) * sheet)
        pic.over(tone(0.82 - 0.55 * np.clip(v + 0.25, 0, 1) - 0.25 * np.clip(-v - 0.6, 0, 1) + grain * 0.03), m)
        pic.over((255, 250, 226), np.exp(-(((v + 0.38) / 0.13) ** 2)) * m * 0.7 * (np.abs(xx - 384) < 200))
        for x in (182, 586):  # the ends of the roll, wound up
            for r, a in ((26, 0.9), (13, 0.8)):
                d = np.hypot((xx - x) * 1.5, yy - y)
                pic.over((138, 88, 48), np.clip(4.5 - np.abs(d - r), 0, 1) * m * a)
    c = np.array(SEALS[seal], float)
    ang = np.arctan2(yy - 478, xx - 384)
    r = np.hypot(xx - 384, yy - 478)
    blob = r < 84 + 6 * np.sin(ang * 7 + 0.6) + 4 * np.sin(ang * 4)
    pic.over(INK, spread(blob, 9))
    lit = ((384 - xx) * 0.6 + (478 - yy)) / 100
    wax = lambda v: np.where(v[..., None] > 0, c + (255 - c) * np.clip(v, 0, 1)[..., None] * 0.6, c * (1 + np.clip(v, -1, 0)[..., None] * 0.6))
    pic.over(wax(lit * 0.8), blob)
    pic.over(wax(-lit * 0.75 - 0.12), np.clip(58 - r, 0, 1))
    pic.over(c * 0.45, np.clip(3.5 - np.abs(r - 58), 0, 1) * 0.6)
    cross = mask(lambda d: (d.rounded_rectangle((374, 440, 394, 520), 5, fill=255), d.rounded_rectangle((354, 460, 414, 480), 5, fill=255)))
    pic.over(c * 0.5, np.roll(spread(cross, 1), (4, 3), (0, 1)) * 0.8)
    pic.over(c + (255 - c) * 0.55, cross)
    pic.over((255, 255, 255), np.exp(-(((xx - 344) / 17) ** 2 + ((yy - 424) / 10) ** 2)) * 0.85 * blob)
    return pic.image()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    args = ap.parse_args()
    pics = [scroll(f[7:]) if f.startswith("scroll-") else stone(f) for f in FRAMES]
    for cell in CELLS:
        sheet = Image.new("RGBA", (cell * len(pics), cell))
        for i, p in enumerate(pics):
            sheet.paste(p.resize((cell, cell), Image.LANCZOS), (i * cell, 0))
        path = OUT / f"runes-smooth-{cell}.webp"
        sheet.save(path, quality=92, method=6)
        print(path.relative_to(ROOT), sheet.size, f"{path.stat().st_size // 1024} KB")
    if args.preview:
        out = Image.new("RGBA", (256 * 5, 256 * 2 + 72), (42, 29, 22, 255))
        for i, p in enumerate(pics):
            big, small = p.resize((256, 256), Image.LANCZOS), p.resize((44, 44), Image.LANCZOS)
            out.alpha_composite(big, (i % 4 * 256 + 128, 0) if i < 4 else ((i - 4) * 256, 256))
            out.alpha_composite(small, (i * 64 + 350, 520))
        out.convert("RGB").save(ROOT / "art" / "runes-preview.png")


if __name__ == "__main__":
    main()
