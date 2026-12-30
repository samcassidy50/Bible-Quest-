"""Paints the Cave Run's smooth cave: its parallax layers, its ceiling and its obstacles.

    python scripts/art/paint_cave.py [--preview]

Needs Pillow, numpy and scipy. Unlike the passage backgrounds (comfy/paint_scenes.py) the cave is
painted in code, in the same format: a picture SCENE_TILE_W wide that repeats sideways, cut into
sky (the cavern behind), land (stalagmites and crystals) and ground. Writes
  src/assets/scenes/cave-{sky,land,ground}.webp
  src/assets/cave/{ceiling,boulder,spikes,pit}.webp
and with --preview art/cave-preview.jpg. Keep the numbers in sync with src/scenes/backdrop/sceneArt.ts
and src/scenes/caveRun/Obstacle.ts.
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.interpolate import make_interp_spline

ROOT = Path(__file__).resolve().parents[2]
SCENES = ROOT / "src" / "assets" / "scenes"
CAVE = ROOT / "src" / "assets" / "cave"
SS = 2  # painted at twice the size, then shrunk
TILE_W, TILE_H, GROUND_Y = 1856, 720, 504
GROUND_TOP = GROUND_Y - 15
CEILING_H = 250
INK = (24, 16, 44)
rng = np.random.default_rng(11)

TEAL = ((236, 255, 250), (120, 236, 222), (44, 170, 178), (22, 98, 128))
VIOLET = ((252, 240, 255), (214, 160, 250), (148, 92, 214), (84, 48, 150))
GOLD = ((255, 252, 224), (255, 214, 112), (236, 152, 52), (150, 84, 40))


class Picture:
    """A premultiplied RGBA picture. `wrap`: what leaves one side comes back in at the other."""

    def __init__(self, w, h, wrap=True):
        self.w, self.h, self.wrap = w, h, wrap
        self.px = np.zeros((h * SS, w * SS, 4), np.float32)
        self.yy, self.xx = np.mgrid[0 : h * SS, 0 : w * SS].astype(np.float32) / SS

    def mask(self, points):
        im = Image.new("L", (self.w * SS, self.h * SS), 0)
        d = ImageDraw.Draw(im)
        for dx in (-self.w, 0, self.w) if self.wrap else (0,):
            d.polygon([((x + dx) * SS, y * SS) for x, y in points], fill=255)
        return np.asarray(im, np.float32) / 255

    def blur(self, a, s):
        return ndi.gaussian_filter(a, s * SS, mode=("nearest", "wrap" if self.wrap else "nearest"))

    def noise(self, sx, sy):
        n = rng.normal(size=self.yy.shape).astype(np.float32)
        n = ndi.gaussian_filter(n, (sy * SS, sx * SS), mode="wrap")
        return n / n.std()

    def over(self, rgb, alpha):
        a = np.clip(alpha, 0, 1)[..., None]
        self.px[..., :3] = np.asarray(rgb, np.float32) * a + self.px[..., :3] * (1 - a)
        self.px[..., 3:] = a + self.px[..., 3:] * (1 - a)

    def light(self, rgb, amount):
        """Adds coloured light to what is already painted."""
        a = amount[..., None] * self.px[..., 3:]
        self.px[..., :3] += (np.asarray(rgb, np.float32) - self.px[..., :3]).clip(0) * a.clip(0, 1)

    def glow(self, x, y, rx, ry):
        dx = np.abs(self.xx - x % self.w) if self.wrap else np.abs(self.xx - x)
        if self.wrap:
            dx = np.minimum(dx, self.w - dx)
        return np.exp(-((dx / rx) ** 2 + ((self.yy - y) / ry) ** 2))

    def distance(self, mask):
        pad = 200 * SS if self.wrap else 0
        m = np.pad(mask > 0.5, ((1, 1), (pad, pad)), mode="wrap") if pad else np.pad(mask > 0.5, 1)
        m[0], m[-1] = m[1], m[-2]  # rock goes on above and below the picture
        d = ndi.distance_transform_edt(m)[1:-1]
        return (d[:, pad:-pad] if pad else d[:, 1:-1]).astype(np.float32) / SS

    def rock(self, mask, tones, width=26, rough=1.0, outline=0):
        """Rounded stone lit from the upper left: tones from shade to light, in soft painted steps."""
        d = self.distance(mask)
        dome = np.sqrt(np.clip(1 - (1 - np.clip(d / width, 0, 1)) ** 2, 0, 1)) * width
        dome = self.blur(dome, 2.2) + (self.noise(9, 16) * 1.5 + self.noise(26, 12) * 2.0) * rough
        gy, gx = np.gradient(self.blur(dome, 1.2), 1 / SS)
        lit = np.clip(0.42 + gx * 0.34 + gy * 0.42, 0, 1)
        n = len(tones) - 1
        t = lit * n
        f = t - np.floor(t)
        t = np.floor(t) + np.clip((f - 0.5) * 2.6 + 0.5, 0, 1)
        col = np.stack([np.interp(t, range(n + 1), [c[i] for c in tones]) for i in range(3)], -1)
        if outline:
            self.over(INK, self.grow(mask, outline))
        self.over(col, mask)
        return d

    def grow(self, mask, px):
        d = ndi.distance_transform_edt(mask < 0.5).astype(np.float32)
        return np.clip(px * SS - d + 0.5, 0, 1)

    def image(self):
        a = self.px[..., 3:]
        rgb = np.divide(self.px[..., :3], a, out=np.zeros_like(self.px[..., :3]), where=a > 0)
        im = Image.fromarray(np.concatenate([rgb, a * 255], -1).round().clip(0, 255).astype("uint8"), "RGBA")
        return im.resize((self.w, self.h), Image.LANCZOS)


def tones(*hexes):
    return [tuple(int(h[i : i + 2], 16) for i in (0, 2, 4)) for h in hexes]


def wave(w, parts):
    """A gently rolling line that meets itself at the picture's edges."""
    xs = np.arange(0, w + 1, 4.0)
    ys = sum(a * np.sin(2 * np.pi * k * xs / w + rng.uniform(0, 6.28)) for k, a in parts)
    return xs, ys


def spire(x, foot, height, width, up=True, lean=0.0):
    """Outline of a stalagmite (or, hanging, a stalactite): flared foot, rippled sides, round tip."""
    s = -1 if up else 1
    left, right = [], []
    phase = rng.uniform(0, 6.28, 2)
    for t in np.linspace(0, 1, 40):
        half = width / 2 * ((1 - t) ** 1.25 * 0.9 + 0.35 * (1 - t) ** 6 + 0.045 * (1 - t**8))
        ripple = 1 + 0.05 * np.sin(t * 17 + phase[0]) + 0.03 * np.sin(t * 31 + phase[1])
        cx = x + lean * height * t * t
        left.append((cx - half * ripple, foot + s * height * t))
        right.append((cx + half * ripple, foot + s * height * t))
    return left + right[::-1]


def pillar(x, top, bottom, width):
    """A column where stalactite and stalagmite have met: wide at both ends, narrow in the middle."""
    left, right = [], []
    p = rng.uniform(0, 6.28)
    for t in np.linspace(0, 1, 50):
        half = width / 2 * (0.42 + 1.5 * abs(t - 0.45) ** 2.2 * 2.2) * (1 + 0.05 * np.sin(t * 24 + p))
        y = top + (bottom - top) * t
        left.append((x - half, y))
        right.append((x + half, y))
    return left + right[::-1]


def crystal(pic, x, y, length, width, angle, hues, outline=2.0):
    """One six-sided crystal standing at (x, y): a lit face, a middle face and one in shade."""
    a = np.radians(angle)
    ux, uy, vx, vy = np.sin(a), -np.cos(a), np.cos(a), np.sin(a)

    def at(u, v):
        return x + ux * u + vx * v, y + uy * u + vy * v

    h, L = width / 2, length
    sh = L - width * 0.95
    body = [at(-4, -h * 0.8), at(sh, -h), at(L, -h * 0.1), at(sh, h), at(-4, h * 0.8)]
    whole = pic.mask(body)
    pic.over(hues[3], pic.grow(whole, outline) * 0.9)
    pic.over(hues[1], whole)
    pic.over(hues[2], pic.mask([at(-4, h * 0.25), at(sh * 0.97, h * 0.3), at(L, -h * 0.1), at(sh, h), at(-4, h * 0.8)]))
    pic.over(hues[0], pic.mask([at(L * 0.1, -h * 0.72), at(sh, -h * 0.86), at(L * 0.96, -h * 0.12), at(sh * 0.94, -h * 0.35), at(L * 0.14, -h * 0.42)]) * 0.75)
    # Deeper colour towards the foot, so it seems to grow out of the rock.
    along = (pic.xx - x) * ux + (pic.yy - y) * uy
    pic.over(hues[3], whole * np.clip(0.55 - along / L, 0, 0.55))


def cluster(pic, x, y, size, hues):
    glow = pic.glow(x, y - size * 0.4, size * 1.5, size * 1.15)
    pic.light(hues[1], glow * 0.5)
    pic.over(hues[1], glow * 0.2)
    for ang, ln, wd, dx in ((-38, 0.55, 0.2, -0.2), (36, 0.6, 0.21, 0.2), (-17, 0.82, 0.24, -0.1), (17, 0.74, 0.22, 0.14), (1, 1.0, 0.27, 0.02)):
        j = rng.uniform(0.9, 1.1)
        crystal(pic, x + dx * size, y, ln * size * j, wd * size, ang + rng.uniform(-5, 5), hues)


def mushroom(pic, x, y, s):
    pic.light((255, 200, 120), pic.glow(x, y - s, s * 2, s * 1.6) * 0.45)
    pic.over((255, 206, 130), pic.glow(x, y - s, s * 1.8, s * 1.4) * 0.16)
    pic.over((228, 212, 220), pic.mask([(x - s * 0.13, y), (x - s * 0.1, y - s), (x + s * 0.1, y - s), (x + s * 0.13, y)]))
    cap = [(x + np.cos(t) * s * 0.55, y - s * 0.85 - np.sin(t) * s * 0.5) for t in np.linspace(0, np.pi, 20)]
    m = pic.mask(cap)
    pic.over((110, 52, 60), pic.grow(m, 1.5))
    pic.over((240, 140, 86), m)
    pic.over((255, 214, 150), m * pic.glow(x - s * 0.15, y - s * 1.15, s * 0.3, s * 0.2))


def sky():
    """The cavern behind: misty light, and ranks of columns fading into it."""
    p = Picture(TILE_W, 534)
    stops = [(0, (38, 34, 84)), (0.4, (60, 66, 134)), (0.75, (96, 126, 184)), (1, (112, 152, 196))]
    col = np.stack([np.interp(p.yy / 534, [s[0] for s in stops], [s[1][c] for s in stops]) for c in range(3)], -1)
    p.over(col, np.ones_like(p.yy))
    for x, y, rx, ry, c, a in ((1180, 330, 330, 210, (176, 232, 236), 0.75), (330, 360, 300, 170, (186, 160, 236), 0.5), (1700, 400, 200, 130, (150, 220, 226), 0.35)):
        p.light(c, p.glow(x, y, rx, ry) * a)
    p.light((210, 226, 250), np.clip(p.noise(90, 22), 0, 2) * 0.05)
    ranks = [
        (tones("5f78ae", "6c88ba", "7b9ac6", "8cacd0"), 9, 70, 0.35),
        (tones("46558f", "50639d", "5d74ab", "7089ba"), 6, 118, 0.22),
    ]
    for r, (tn, count, wide, haze) in enumerate(ranks):
        m = np.zeros_like(p.yy)
        xs, ys = wave(TILE_W, [(2, 12), (5, 9), (11, 5)])
        m = np.maximum(m, p.mask([(0, 540)] + list(zip(xs, 440 + r * 26 + ys)) + [(TILE_W, 540)]))
        xs, ys = wave(TILE_W, [(3, 14), (7, 9)])
        m = np.maximum(m, p.mask([(0, -5)] + list(zip(xs, 46 - r * 8 + ys)) + [(TILE_W, -5)]))
        for i in range(count):
            x = (i + 0.5 + rng.uniform(-0.28, 0.28)) * TILE_W / count + r * 60
            w = wide * rng.uniform(0.7, 1.3)
            if i % 3 == 0:
                m = np.maximum(m, p.mask(pillar(x, 20, 480, w)))
            else:
                m = np.maximum(m, p.mask(spire(x, 480, rng.uniform(90, 210), w)))
                m = np.maximum(m, p.mask(spire(x + rng.uniform(-50, 50), 30, rng.uniform(70, 170), w * 0.8, up=False)))
        p.rock(m, tn, 20, 0.5)
        mist = np.interp(p.yy, [300, 480, 534], [0, 1, 1]) * (0.8 + 0.12 * p.noise(120, 20))
        p.over((132, 172, 208), mist * haze)
    return p


def land():
    """Stalagmites, boulders, crystals and mushrooms just behind the path."""
    p = Picture(TILE_W, 534)
    back = np.zeros_like(p.yy)
    for i in range(11):
        x = (i + 0.5 + rng.uniform(-0.3, 0.3)) * TILE_W / 11
        back = np.maximum(back, p.mask(spire(x, 520, rng.uniform(90, 215), rng.uniform(70, 110), lean=rng.uniform(-0.05, 0.05))))
    p.rock(back, tones("2e2f66", "3c4180", "4d5796", "6b7cb4"), 22, 0.8)
    p.over((92, 120, 176), back * np.interp(p.yy, [380, 520], [0, 0.4]))
    xs, ys = wave(TILE_W, [(3, 9), (8, 7), (17, 4)])
    front = p.mask([(0, 540)] + list(zip(xs, 480 + ys)) + [(TILE_W, 540)])
    for i in range(9):
        x = (i + 0.5 + rng.uniform(-0.35, 0.35)) * TILE_W / 9
        front = np.maximum(front, p.mask(spire(x, 525, rng.uniform(60, 130), rng.uniform(60, 90))))
        bx, r = x + rng.uniform(60, 110), rng.uniform(22, 38)
        front = np.maximum(front, p.mask([(bx + np.cos(t) * r * 1.5, 486 + np.sin(t) * r) for t in np.linspace(0, 6.28, 30)]))
    p.rock(front, tones("2a2450", "3a3268", "51478a", "7467ac", "9c92cc"), 20, 0.9)
    hues = [TEAL, TEAL, VIOLET, TEAL, VIOLET, TEAL, VIOLET, TEAL, TEAL, VIOLET]
    for i, h in enumerate(hues):
        x = (i + 0.5 + rng.uniform(-0.22, 0.22)) * TILE_W / len(hues)
        cluster(p, x, 488 + rng.uniform(-6, 4), rng.uniform(42, 78), h)
    for x in (250, 276, 905, 1340, 1364, 1382, 1750):
        mushroom(p, x, 492, rng.uniform(16, 26))
    return p


def ground():
    """The path: a pale worn top where the hero runs, and layered rock below it."""
    h = TILE_H - GROUND_TOP
    p = Picture(TILE_W, h)
    full = np.ones_like(p.yy)
    p.over((62, 52, 104), full)
    # Stones set in the rock below the path, big ones first.
    for size, count in ((58, 26), (34, 44)):
        m = np.zeros_like(p.yy)
        for i in range(count):
            x, y = (i + rng.uniform(0, 1)) * TILE_W / count, rng.uniform(66, h + 10)
            r = size * rng.uniform(0.6, 1)
            ph = rng.uniform(0, 6.28, 2)
            m = np.maximum(m, p.mask([(x + np.cos(t) * r * 1.35 * (1 + 0.08 * np.sin(3 * t + ph[0])), y + np.sin(t) * r * 0.62 * (1 + 0.08 * np.sin(2 * t + ph[1]))) for t in np.linspace(0, 6.28, 36)]))
        p.over((44, 34, 80), p.grow(m, 3) * 0.7)
        p.rock(m, tones("40346e", "4f4282", "615497", "786bae"), 14, 0.6)
    p.over((30, 22, 60), np.interp(p.yy, [60, h], [0, 0.55]))
    # The path itself, its front edge rolling a little, with a shadow under the lip.
    xs, ys = wave(TILE_W, [(4, 2.5), (9, 2), (23, 1.5)])
    lip = p.mask([(0, -4)] + list(zip(xs, 50 + ys)) + [(TILE_W, -4)])
    p.over((34, 24, 66), p.blur(np.roll(lip, 9 * SS, 0), 3) * 0.75)
    top = np.interp(p.yy, [0, 18, 44, 54], [0.25, 0.75, 1, 0.55]) + p.noise(60, 2.5) * 0.09
    ts = tones("6a5f9c", "8277b2", "9d92c8", "b9afdc")
    p.over(np.stack([np.interp(top * 3, range(4), [t[c] for t in ts]) for c in range(3)], -1), lip)
    p.over((216, 210, 242), lip * np.clip(1 - np.abs(p.yy - 45 - np.interp(p.xx, xs, ys)) / 2, 0, 1) * 0.7)
    # Cracks and pebbles on it.
    for _ in range(26):
        x, y = rng.uniform(0, TILE_W), rng.uniform(14, 40)
        ln = rng.uniform(16, 46)
        pts = [(x + ln * t, y + 3 * np.sin(t * 7 + x)) for t in np.linspace(0, 1, 8)]
        p.over((92, 80, 142), p.mask(pts + [(a, b + 1.8) for a, b in pts[::-1]]) * 0.8)
    for _ in range(46):
        x, y, r = rng.uniform(0, TILE_W), rng.uniform(16, 42), rng.uniform(2.5, 6)
        dot = [(np.cos(t), np.sin(t)) for t in np.linspace(0, 6.28, 14)]
        p.over((78, 66, 126), p.mask([(x + 2 + a * r * 1.5, y + 2 + b * r * 0.7) for a, b in dot]) * 0.7)
        p.over((176, 168, 214), p.mask([(x + a * r * 1.3, y + b * r * 0.7) for a, b in dot]))
    for x, y, s, hue in ((190, 150, 26, TEAL), (770, 178, 30, VIOLET), (1220, 142, 24, TEAL), (1610, 182, 28, GOLD)):
        cluster(p, x, y, s, hue)
    p.px *= np.clip(p.yy / 13, 0, 1)[..., None]  # fades in over the land
    return p


def ceiling():
    p = Picture(TILE_W, CEILING_H)
    for r, (drop, tn) in enumerate(((46, tones("2e2f66", "3c4180", "4d5796", "6373ac")), (30, tones("221c46", "30285c", "453b78", "6357a0")))):
        xs, ys = wave(TILE_W, [(3, 8), (7, 6), (15, 4)])
        m = p.mask([(0, -5)] + list(zip(xs, drop + ys)) + [(TILE_W, -5)])
        n = 13 + r * 3
        for i in range(n):
            x = (i + 0.5 + rng.uniform(-0.4, 0.4)) * TILE_W / n
            long = rng.uniform(40, 175 if i % 3 == 0 else 95) * (1 if r else 1.1)
            m = np.maximum(m, p.mask(spire(x, drop - 8, long, 26 + long * 0.32, up=False)))
        p.rock(m, tn, 16, 0.8)
    return p


def boulder():
    """A round boulder to slash, warm against the cool cave and outlined like the hero."""
    p = Picture(150, 130, wrap=False)
    p.over((20, 12, 40), p.glow(75, 121, 34, 4) * 0.7)
    pts = [(-38, 0), (-57, -14), (-60, -44), (-44, -72), (-20, -92), (14, -95), (42, -78), (60, -48), (56, -16), (40, 0)]
    t = np.linspace(0, 1, len(pts))
    s = np.linspace(0, 1, 90)
    curve = make_interp_spline(t, np.array(pts, float), k=3)(s)
    m = p.mask([(75 + x, 121 + min(y, 0)) for x, y in curve])
    p.rock(m, tones("54404a", "7a5f5c", "a58672", "c9ab8c", "e8d2ae"), 40, 1.3, outline=3)
    for line in ([(62, 40), (70, 58), (64, 74), (76, 92)], [(70, 58), (88, 64), (98, 80)], [(38, 82), (48, 92), (46, 106)]):
        im = Image.new("L", (p.w * SS, p.h * SS), 0)
        ImageDraw.Draw(im).line([(x * SS, y * SS) for x, y in line], fill=255, width=3 * SS, joint="curve")
        crack = np.asarray(im, np.float32) / 255
        p.over((240, 220, 190), np.roll(crack, (SS, SS), (0, 1)) * m * 0.5)
        p.over((66, 44, 50), crack * m)
    moss = m * np.clip((p.noise(7, 4) - (p.yy - 34) / 9) * 3, 0, 1)
    p.over((104, 150, 96), moss * 0.9)
    p.over((160, 196, 122), moss * np.clip(p.noise(3, 3), 0, 1) * 0.5)
    return p


def spikes():
    """A row of sharp spikes to jump, warm stone like the boulder so they stand out from the cave."""
    p = Picture(260, 160, wrap=False)
    p.over((20, 12, 40), p.glow(130, 151, 70, 4) * 0.7)
    for x, w, h in ((-86, 40, 66), (86, 38, 62), (-45, 46, 106), (47, 44, 100), (1, 54, 136)):
        cx, tip = 130 + x, 130 + x + w * 0.08
        m = p.mask([(cx - w / 2, 150), (cx - w * 0.2, 150 - h * 0.55), (tip, 150 - h), (cx + w * 0.24, 150 - h * 0.5), (cx + w / 2, 150)])
        p.over(INK, p.grow(m, 3))
        p.over((226, 196, 160), m)
        dark = p.mask([(cx + w * 0.04, 150), (cx + w * 0.02, 150 - h * 0.5), (tip, 150 - h), (cx + w * 0.24, 150 - h * 0.5), (cx + w / 2, 150)])
        p.over((158, 112, 96), dark)
        p.over((255, 248, 228), m * p.glow(tip - 2, 150 - h, w * 0.3, h * 0.3) * 0.95)
        p.over((255, 240, 214), p.mask([(cx - w * 0.34, 144), (cx - w * 0.14, 150 - h * 0.55), (tip - 1, 158 - h), (cx - w * 0.08, 150 - h * 0.5), (cx - w * 0.2, 144)]) * 0.6)
        p.over((104, 62, 66), m * np.interp(p.yy, [150 - h * 0.5, 152], [0, 0.65]))
    m = np.zeros_like(p.yy)
    for x, r in ((-100, 15), (-66, 19), (-22, 17), (24, 20), (66, 17), (101, 14)):
        m = np.maximum(m, p.mask([(130 + x + np.cos(t) * r * 1.3, 147 + np.sin(t) * r * 0.62) for t in np.linspace(0, 6.28, 24)]))
    m *= p.yy < 153
    p.rock(m, tones("54404a", "7a5f5c", "a58672", "c9ab8c"), 10, 0.7, outline=2.5)
    return p


def pit(width=250):
    """A hole through the path to the foot of the screen: its walls fall away into the dark."""
    h = TILE_H - GROUND_TOP
    p = Picture(width + 40, h, wrap=False)
    ys = np.linspace(0, h + 4, 40)

    def side(base, sign, seed):
        jag = np.interp(ys, np.linspace(0, h + 4, 11), np.random.default_rng(seed).uniform(-7, 7, 11))
        return [(base + sign * (jag[i] + min(ys[i], 60) * 0.12), y) for i, y in enumerate(ys)]

    hole = p.mask(side(20, 1, 1) + side(width + 20, -1, 4)[::-1])
    stops = [(0, (58, 48, 100)), (22, (46, 37, 84)), (80, (22, 15, 44)), (170, (8, 5, 18)), (h, (4, 2, 10))]
    p.over(np.stack([np.interp(p.yy, [s[0] for s in stops], [s[1][c] for s in stops]) for c in range(3)], -1), hole)
    back = hole * np.clip(1 - p.yy / 90, 0, 1)
    p.over((92, 82, 140), back * np.clip(p.noise(10, 18), 0, 1) * 0.35)
    # The walls at either side catch the light near the top, and the broken edge shines.
    near = ndi.distance_transform_edt(hole > 0.5).astype(np.float32) / SS
    edge = hole * np.clip(1 - near / 15, 0, 1) * np.interp(p.yy, [10, 200], [1, 0.15]) * (p.yy > 4)
    p.over((112, 100, 164), edge)
    rim = np.clip(1 - np.abs(near - 1.5) / 1.5, 0, 1) * hole * np.interp(p.yy, [40, 120], [1, 0])
    p.over((206, 198, 236), rim)
    p.px *= np.clip(p.yy / 6, 0, 1)[..., None]
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    args = ap.parse_args()
    CAVE.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, fn, folder in (("sky", sky, SCENES), ("land", land, SCENES), ("ground", ground, SCENES), ("ceiling", ceiling, CAVE), ("boulder", boulder, CAVE), ("spikes", spikes, CAVE), ("pit", pit, CAVE)):
        im = fn().image()
        out[name] = im
        path = folder / (f"cave-{name}.webp" if folder == SCENES else f"{name}.webp")
        if name == "sky":  # soft and far away: half size, like the passages' skies
            im = im.convert("RGB").resize((TILE_W // 2, 267), Image.LANCZOS)
        im.save(path, quality=86, method=6)
        print(path.relative_to(ROOT), im.size, f"{path.stat().st_size // 1024} KB")
    if args.preview:
        sheet = Image.new("RGBA", (TILE_W, TILE_H))
        for name, at in (("sky", (0, 0)), ("land", (0, 0)), ("ground", (0, GROUND_TOP)), ("ceiling", (0, 0)), ("boulder", (560, GROUND_Y - 121)), ("spikes", (900, GROUND_Y - 150)), ("pit", (1300, GROUND_TOP))):
            sheet.alpha_composite(out[name], at)
        sheet.convert("RGB").save(ROOT / "art" / "cave-preview.jpg", quality=88)


if __name__ == "__main__":
    main()
