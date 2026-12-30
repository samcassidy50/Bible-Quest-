"""Rough movement for the story cards that the video model cannot move well by itself.

Each guide bends the finished painting, one frame at a time; animate_cards.py then has the model
repaint those frames ("guide" in art/story-cards-animated/cards.json says how freely, 0 to 1; at 0
the guide's own frames are the movement, for shapes the model would not keep, like a beating wing).
Positions are in the card's own units: 400 across and 577 down. Needs numpy, Pillow and scipy."""

from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

TAU = 2 * np.pi


class Card:
    def __init__(self, picture: np.ndarray):
        self.px = picture.astype(np.float32)
        self.h, self.w = picture.shape[:2]
        self.unit = self.w / 400
        yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        self.x, self.y = xx / self.unit, yy / self.h * 577

    def bend(self, dx: np.ndarray, dy: np.ndarray) -> np.ndarray:
        """The picture with every point moved by (dx, dy) units."""
        h, w = self.h, self.w
        sx = np.clip((self.x - dx) * self.unit, 0, w - 1.001)
        sy = np.clip((self.y - dy) / 577 * h, 0, h - 1.001)
        x0, y0 = sx.astype(int), sy.astype(int)
        fx, fy = (sx - x0)[..., None], (sy - y0)[..., None]
        p = self.px
        return ((p[y0, x0] * (1 - fx) + p[y0, x0 + 1] * fx) * (1 - fy)
                + (p[y0 + 1, x0] * (1 - fx) + p[y0 + 1, x0 + 1] * fx) * fy)


def step(a: float, b: float, v: np.ndarray) -> np.ndarray:
    """0 at a, 1 at b, smooth between."""
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tree(c: Card, t: float) -> np.ndarray:
    """gen-002: the crown sways, the flowers bend, and the water above and below rolls."""
    x, y = c.x, c.y
    crown = step(140, 105, np.hypot(x - 240, (y - 235) * 1.1)) * step(372, 250, y)
    dx = crown * (2.5 * np.sin(TAU * t) + 0.6 * np.sin(TAU * (3 * t + x / 38 + y / 51)))
    dy = crown * 0.5 * np.sin(TAU * (3 * t + x / 45 - y / 40))
    plants = step(325, 345, y) * step(425, 395, y) * (1 - crown)
    dx = dx + plants * 3.5 * np.sin(TAU * (1.5 * t - x / 170))
    arch = step(0.93, 0.72, np.hypot((x - 200) / 200, np.minimum(y - 215, 0) / 215))
    for water, way in ((step(468, 500, y), 1), (step(135, 95, y) * arch, -1)):
        turn = TAU * (way * x / 150 - 1.25 * t + y / 210)
        dx = dx + water * 9 * (np.cos(turn) - np.cos(turn + TAU * 1.25 * t))
        dy = dy + water * 5 * (np.sin(turn) - np.sin(turn + TAU * 1.25 * t))
    return c.bend(dx, dy)


STARS = ((247, 65), (102, 130), (293, 133), (47, 219), (126, 199), (278, 203), (353, 230))


def sun(c: Card, t: float) -> np.ndarray:
    """gen-003: the sun swells and glows, its rays wave like flames, the stars twinkle, the grass blows."""
    x, y = c.x, c.y
    ox, oy = x - 200, y - 385
    r = np.hypot(ox, oy) + 1e-3
    hills = step(0, 26, c.px[..., 1] - c.px[..., 0]) * step(355, 375, y)
    sky = 1 - hills
    swell = 0.07 * np.sin(np.pi * t) * step(215, 120, r) * sky
    rays = step(108, 165, r) * step(196, 178, r) * step(368, 335, y) * sky
    for sx, sy in STARS:
        rays = rays * step(16, 34, np.hypot(x - sx, y - sy))
    lean = rays * 8 * (np.sin(TAU * (2 * t - r / 90 + np.arctan2(oy, ox) * 1.5)) - np.sin(TAU * (np.arctan2(oy, ox) * 1.5 - r / 90)))
    dx = ox * swell - oy / r * lean
    dy = oy * swell + ox / r * lean
    light = 1 + 0.13 * np.sin(np.pi * t) * step(230, 90, r) * sky
    for i, (sx, sy) in enumerate(STARS):
        near = step(27, 14, np.hypot(x - sx, y - sy))
        size = 0.38 * np.sin(TAU * (1.5 * t + i * 0.37)) * min(1.0, t * 6)
        dx, dy = dx + near * (x - sx) * size, dy + near * (y - sy) * size
    wind = np.sin(TAU * (1.5 * t - x / 260 - y / 330))
    dx = dx + hills * step(375, 470, y) * 4 * wind * min(1.0, t * 6)
    light = light + hills * 0.14 * wind * min(1.0, t * 6)
    return c.bend(dx, dy) * light[..., None]


def ripples(c: Card, t: float, where: np.ndarray, size: float) -> np.ndarray:
    """How far sideways rolling water moves; nothing at t = 0."""
    turn = c.y / 9 + c.x / 120
    return where * size * (np.sin(TAU * (turn - 1.5 * t)) - np.sin(TAU * turn))


def shine(px: np.ndarray, amount: np.ndarray, colour) -> np.ndarray:
    """Light laid over the picture: amount 0 to 1 of the way to the colour."""
    return px + (np.array(colour, np.float32) - px) * amount[..., None]


def grapes(c: Card, t: float) -> np.ndarray:
    """gen-128: the bunches swing on the vine, the cup's glow swells, and the water ripples."""
    x, y = c.x, c.y
    hang = step(135, 325, y) * step(385, 334, y)
    dx = hang * 11 * (np.sin(TAU * (1.25 * t - x / 1400)) + np.sin(TAU * x / 1400))
    leaves = step(130, 145, y) * step(212, 190, y)
    dy = leaves * 2.2 * (np.sin(TAU * (2 * t - x / 60)) + np.sin(TAU * x / 60))
    cup = step(150, 130, np.abs(x - 199)) * step(560, 575, y) + step(80, 68, np.abs(x - 199)) * step(575, 560, y)
    dx = dx + ripples(c, t, step(464, 480, y) * (1 - cup), 4)
    gold = (c.px[..., 0] - c.px[..., 2] > 100) & (np.abs(x - 199) < 72) & (y > 384) & (y < 566)
    gold = ndimage.binary_opening(ndimage.binary_fill_holes(gold), np.ones((5, 5)))
    solid = ndimage.gaussian_filter(ndimage.binary_dilation(gold, np.ones((3, 3))).astype(np.float32), 1.2)
    r = np.hypot(x - 199, (y - 455) * 0.9)
    glow = 0.6 * (1 - 0.85 * solid) * np.sin(np.pi * t) ** 2 * step(185, 40, r) * step(333, 365, y)
    return shine(c.bend(dx, dy), glow, (255, 226, 130))


def wheel(c: Card, t: float) -> np.ndarray:
    """gen-133: the light in the middle pulses outwards, the ears sway, the clouds drift, the water ripples."""
    x, y = c.x, c.y
    ox, oy = x - 198, y - 284
    r = np.hypot(ox, oy) + 1e-3
    ears = step(84, 130, r) * step(170, 138, r) * step(5, 16, np.abs(ox))
    lean = ears * 5 * (np.sin(TAU * (1.5 * t - oy / 420)) + np.sin(TAU * oy / 420)) * np.sign(ox)
    dx, dy = -oy / r * lean, ox / r * lean
    dx = dx + step(185, 215, r) * step(470, 430, y) * 9 * t
    dx = dx + ripples(c, t, step(503, 515, y) * step(395, 330, x) * step(560, 535, y), 4)
    wave = np.exp(-(((r - 175 * ((1.5 * t) % 1)) / 34) ** 2)) * step(172, 120, r) * min(1.0, t * 6)
    glow = 0.38 * wave + 0.25 * np.sin(np.pi * t) * step(120, 40, r)
    return shine(c.bend(dx, dy), np.clip(glow, 0, 1), (255, 232, 150))


def sheaves(c: Card, t: float) -> np.ndarray:
    """gen-158: the great light swells, the tall sheaf stirs, and the four small sheaves bow to it."""
    x, y = c.x, c.y
    r = np.hypot(x - 199, y - 178)
    tall = step(215, 75, y) * step(119, 108, r)
    dx = tall * 5 * np.sin(TAU * 1.5 * t)
    red = step(60, 110, c.px[..., 0] - c.px[..., 1]) * step(212, 226, y) * step(285, 268, y) * step(48, 32, np.abs(x - 199))
    ribbon = ndimage.gaussian_filter(red, 5) * step(222, 262, y)
    dx = dx + ribbon * 3 * (np.sin(TAU * (2 * t - y / 60)) + np.sin(TAU * y / 60))
    bow = np.sin(np.pi * t) ** 2
    path = 350 + 0.44 * np.maximum(np.abs(x - 199) - 109, 0)  # the edge of the path, which stays put
    small = step(488, 385, y) * step(3, 24, y - path)
    dx = dx + small * 17 * bow * np.clip((199 - x) / 60, -1, 1)
    dy = small * 10 * bow
    dx = dx + ripples(c, t, step(285, 292, y) * step(322, 316, y) * step(108, 122, np.abs(x - 199)), 3)
    glow = 0.65 * bow * step(195, 118, r) * step(108, 124, r) * step(300, 270, y)
    return shine(c.bend(dx, dy), glow, (255, 246, 190))


def silver_cup(c: Card, t: float) -> np.ndarray:
    """gen-145: a gleam slides across the silver cup, the grain glows under it, and the clouds drift."""
    x, y = c.x, c.y
    red, blue = c.px[..., 0], c.px[..., 2]
    cup = (blue - red < 25) & (red > 70) & (np.abs(x - 199) < 82) & (y > 124) & (y < 345)
    cup &= np.abs(x - 199) < np.where(y < 215, 82, np.where(y < 272, 82 - (y - 215) * 1.2, 32))
    cup = ndimage.binary_opening(ndimage.binary_fill_holes(cup), np.ones((9, 9)))
    cup = ndimage.gaussian_filter(cup.astype(np.float32), 1.5)
    bowl = cup * step(266, 256, y) * step(79, 75, np.abs(x - 199))
    ease = min(1.0, t * 6, (1 - t) * 6)
    dx = step(262, 215, y) * step(26, 75, ndimage.distance_transform_edt(cup < 0.02) / c.unit) * 10 * t
    sack = step(172, 160, np.abs(x - 199))
    dx = dx + ripples(c, t, step(307, 318, y) * step(400, 380, y) * step(20, 45, blue - red) * (1 - sack), 3)
    gleam = bowl * np.exp(-(((x + 0.35 * (y - 200) - (80 + 240 * t)) / 15) ** 2)) * 0.75
    r = np.hypot((x - 199) * 0.8, y - 335)
    glow = 0.5 * np.sin(np.pi * t) ** 2 * step(125, 20, r) * step(385, 350, y) * (1 - 0.8 * cup)
    out = shine(c.bend(dx, np.zeros_like(dx)), glow, (255, 216, 110))
    return shine(out, gleam * ease, (255, 255, 250))


# gen-004 is a puppet: cut-out pieces of the painting, so the wings and the tail keep their shape.
# Its positions are in pixels of the 704 x 1024 picture.
NEAR_WING = ((386, 122), (375, 108), (369, 98), (361, 83), (353, 71), (341, 63), (322, 52), (300, 38), (275, 18),
             (256, 2), (246, 3), (238, 20), (241, 52), (250, 74), (262, 96), (274, 112), (282, 126), (292, 135),
             (303, 139), (320, 141), (346, 134))
FAR_WING = ((384, 105), (390, 98), (393, 85), (392, 70), (389, 55), (377, 30), (365, -10), (328, -10), (320, 25),
            (316, 45), (322, 54), (341, 64), (353, 72), (361, 84), (369, 98), (373, 105))
FAR_HIDDEN = ((326, 57), (341, 63), (353, 71), (369, 98), (373, 106), (350, 113), (338, 90))  # behind the near wing
FAR_TIP = ((348.5, 1), (348, -5), (350, -10), (353, -8), (357.5, 1))  # above the top of the picture
BACK = ((294, 142), (303, 137), (318, 128), (345, 113), (372, 102.5), (386, 101), (392, 124), (346, 140), (318, 147))
TAIL = ((537, 850), (570, 848), (592, 838), (606, 822), (608, 803), (596, 797), (584, 778), (582, 758), (586, 742),
        (604, 740), (622, 744), (634, 760), (639, 778), (634, 800), (632, 822), (622, 842), (604, 858), (584, 868),
        (560, 872), (537, 862))
SS, TOP = 3, 40  # the bird is drawn 3x larger, with room above the picture


def shape(points, size, scale=1, up=0, soft=0.0) -> np.ndarray:
    im = Image.new('L', size)
    ImageDraw.Draw(im).polygon([(x * scale, (y + up) * scale) for x, y in points], fill=255)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(soft)) if soft else im, np.float32) / 255


def sample(px: np.ndarray, x: np.ndarray, y: np.ndarray, mode='constant') -> np.ndarray:
    return np.stack([ndimage.map_coordinates(px[..., i], (y, x), order=1, mode=mode, prefilter=False)
                     for i in range(px.shape[2])], -1)


def resize(px: np.ndarray, size: tuple[int, int], how) -> np.ndarray:
    bands = np.atleast_3d(px).astype(np.float32)
    out = [np.asarray(Image.fromarray(bands[..., i]).resize(size, how)) for i in range(bands.shape[2])]
    return np.stack(out, -1) if px.ndim == 3 else out[0]


class Animals:
    def __init__(self, picture: np.ndarray):
        self.h, self.w = picture.shape[:2]
        self.y, self.x = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        px = picture.astype(np.float32)
        # The sky behind the bird: a smooth surface fitted to the clear sky around it.
        bw, bh = 520, 270
        x, y = self.x[:bh, :bw] / 260 - 1, self.y[:bh, :bw] / 107 - 1
        terms = np.stack([x ** i * y ** j for i in range(4) for j in range(4 - i)], -1)
        body = px[:bh, :bw]
        zone = shape(((158, 172), (235, 0), (400, 0), (400, 80), (490, 112), (490, 126), (440, 165), (370, 196),
                      (240, 206), (163, 196)),
                     (bw, bh)) > 0
        ring = ndimage.binary_dilation(zone, np.ones((25, 25)))
        fit = np.linalg.lstsq(terms[ring & ~zone], body[ring & ~zone], rcond=None)[0]
        clear = np.clip(terms @ fit, 0, 255).astype(np.float32)
        there = step(9, 40, np.abs(body - clear).max(-1)) * zone
        inside = ndimage.gaussian_filter(ndimage.binary_dilation(zone, np.ones((5, 5))).astype(np.float32), 3)[..., None]
        self.ground = px.copy()
        self.ground[:bh, :bw] = body * (1 - inside) + clear * inside

        def big(a):
            a = np.pad(a, ((TOP, 0), (0, 0)) + ((0, 0),) * (a.ndim - 2), mode='edge')
            return resize(a, (bw * SS, (bh + TOP) * SS), Image.BICUBIC)

        size = (bw * SS, (bh + TOP) * SS)
        colour, sky, alpha = big(body), big(clear), np.clip(big(there), 0, 1)
        a = alpha[..., None]
        colour = np.where(a > 0.15, np.clip((colour - (1 - a) * sky) / np.maximum(a, 0.15), 0, 255), colour)
        paint = lambda pts, soft=2.0: shape(pts, size, SS, TOP, soft)  # noqa: E731
        below = np.zeros_like(alpha)
        below[TOP * SS:] = 1  # the picture itself, not the room above it
        near, far, back = paint(NEAR_WING), paint(FAR_WING), paint(BACK)

        def layer(cut, patch=None, tint=None, mix=None):
            rgb, al = colour, alpha * below * cut
            if patch is not None:
                rgb = colour * (1 - mix[..., None]) + tint * mix[..., None]
                al = np.maximum(al, patch)
            return np.dstack([rgb * al[..., None], al]).astype(np.float32)

        gy, gx = np.mgrid[0:size[1], 0:size[0]].astype(np.float32)
        self.bx, self.by = gx / SS, gy / SS - TOP
        hidden = np.clip(paint(FAR_HIDDEN) + paint(FAR_TIP, 0.8), 0, 1)
        self.near = layer(near)
        tip = 1 - below
        self.far = layer(far * (1 - near), hidden, np.array([36, 88, 170], np.float32), np.maximum(near, tip))
        # The bird's back under the wings: its own colours carried across, with the light along the top.
        wings = np.clip(near + far, 0, 1)
        known = (alpha > 0.95) * (ndimage.maximum_filter(wings, 15) < 0.02) * below
        spread = lambda v: ndimage.gaussian_filter(v, 24)  # noqa: E731
        blue = np.stack([spread(colour[..., i] * known) / np.maximum(spread(known), 1e-4) for i in range(3)], -1)
        light = Image.new('L', size)
        ImageDraw.Draw(light).line([(x * SS, (y + TOP) * SS) for x, y in BACK[1:6]], fill=150, width=4 * SS)
        light = np.asarray(light.filter(ImageFilter.GaussianBlur(2.5)), np.float32)[..., None] / 255
        blue = blue * (1 - light) + np.array([96, 172, 238], np.float32) * light
        self.body = layer(1 - wings, back, blue, ndimage.maximum_filter(wings, 9))
        # The lion's tail, and the grass behind it.
        cut = shape(TAIL, (self.w, self.h), soft=0.8)
        self.tail = np.dstack([px * cut[..., None], cut])
        hole = ndimage.binary_dilation(cut > 0.02, np.ones((5, 5)))
        hole[:, :556] = False  # the lion's own body stays
        at = ndimage.distance_transform_edt(hole, return_distances=False, return_indices=True)
        filled = ndimage.gaussian_filter(self.ground[at[0], at[1]], (4, 4, 0))
        copy = np.roll(self.ground, 44, axis=1)  # blades of grass from just left of the tail
        blades = (step(790, 806, self.y) * step(604, 610, self.x) * ~np.roll(hole, 44, axis=1))[..., None]
        filled = filled * (1 - blades) + copy * blades
        self.ground = np.where(hole[..., None], filled, self.ground).astype(np.float32)

    def wing(self, layer, a, b, turn, reach, down=1.0):
        """A wing beating around the line a to b: at turn 0 it is up, as painted; half way round it is down."""
        ux, uy = np.subtract(b, a) / np.hypot(*np.subtract(b, a))
        along = (self.bx - a[0]) * ux + (self.by - a[1]) * uy
        up = (self.bx - a[0]) * uy - (self.by - a[1]) * ux
        h = np.linspace(-1, reach, 1200)
        lag = 0.75 * np.clip(h / reach, 0, 1) * np.sin(turn / 2) ** 2  # the tip follows the shoulder
        lift = np.where(h > 0, h * (0.2 + 0.8 * np.cos(turn - lag)), h)
        lift = np.where(lift < 0, lift * down, lift)
        # For each height on screen, the part of the wing seen there: the one furthest out.
        rows = np.linspace(-reach, reach, 1600)
        found = np.full(rows.shape, -999.0)
        for h0, h1, l0, l1 in zip(h, h[1:], lift, lift[1:]):
            lo, hi = np.searchsorted(rows, (min(l0, l1), max(l0, l1)))
            if hi > lo:
                found[lo:hi] = h0 + (h1 - h0) * ((rows[lo:hi] - l0) / (l1 - l0) if l1 != l0 else 0)
        src = np.interp(up, rows, found)
        src = np.where(np.interp(up, rows, (found > -900).astype(float)) > 0.99, src, -900)
        sx, sy = a[0] + along * ux + src * uy, a[1] + along * uy - src * ux
        return sample(layer, sx * SS, (sy + TOP) * SS)

    def eyes(self, shut: float, part: float) -> np.ndarray:
        """The lion's blink: each eye is squeezed shut around its lower lid. part: how far into a pixel row."""
        x, y = self.x[355:425, 310:462], self.y[355:425, 310:462] + part
        m = shut * np.maximum(step(26, 17, np.abs(x - 340)), step(26, 17, np.abs(x - 432)))
        d, k, half, edge = y - 391, 1 - m, 16.0, 30.0
        far = np.sign(d) * (half + (np.abs(d) - half * k) * (edge - half) / (edge - half * k))
        d = np.where(np.abs(d) < edge, np.where(np.abs(d) < half * k, d / k, far), d)
        return sample(self.ground, x, 391 + d)

    def frame(self, t: float) -> np.ndarray:
        x, y = self.x, self.y
        ease = min(1.0, t * 6, (1 - t) * 6)
        # The mane ripples, the rabbit's ears twitch, the lizard's tail curls and the grass sways.
        r = np.hypot(x - 386, (y - 420) * 0.85)
        mane = step(105, 165, r) * step(215, 180, r) * step(215, 245, y) * step(700, 620, y)
        dx = mane * 3.5 * (np.sin(TAU * (2 * t - y / 150)) + np.sin(TAU * y / 150))
        ears = step(655, 565, y) * step(35, 55, x) * step(185, 165, x) * step(530, 555, y)
        dx = dx + ears * 7 * np.sin(TAU * 2 * t) * np.where(x < 110, 1, -1) * step(0, 14, np.abs(x - 110))
        dx = dx - step(645, 665, x) * step(890, 775, y) * step(735, 760, y) * 4 * (np.cos(TAU * t) - 1)
        red, green, blue = (self.ground[..., i] for i in range(3))
        grass = step(0, 25, green - red) * step(10, 45, green - blue) * step(770, 800, y)
        grass = ndimage.gaussian_filter(grass, 2) * step(935, 960, y)
        dx = dx + grass * 3 * ease * np.sin(TAU * (1.5 * t - x / 240))
        out = sample(self.ground, x - dx, y, 'nearest')
        shut = 0.85 * np.exp(-((t - 0.5) / 0.085) ** 4)
        if shut > 0.01:
            out[355:425, 310:462] = np.mean([self.eyes(shut, part) for part in np.linspace(-0.4, 0.4, 6)], axis=0)
        # The lion's tail swings once each way from where it leaves the body, the tuft a little behind.
        a = step(866, 742, y)
        swing = 15 * a * (np.sin(TAU * t - 0.7 * a) + np.sin(0.7 * a) * (1 - t))
        tail = sample(self.tail, x - swing, y)
        out = out * (1 - tail[..., 3:]) + tail[..., :3]
        # The bird beats its wings twice, and rises a little as they come down.
        turn = TAU * 2 * t
        bird = self.wing(self.far, (340, 116), (386, 104), turn, 140, 0.6)  # hidden by the body when down
        for part in (self.body, self.wing(self.near, (303, 139), (382, 121), turn, 170)):
            bird = bird * (1 - part[..., 3:]) + part
        bird = np.roll(bird, round(-4 * SS * np.sin(turn - 0.6) * ease), axis=0)
        bird = resize(bird, (bird.shape[1] // SS, bird.shape[0] // SS), Image.BOX)[TOP:]
        bh, bw = bird.shape[:2]
        out[:bh, :bw] = out[:bh, :bw] * (1 - bird[..., 3:]) + bird[..., :3]
        return out


GUIDES = {'gen-002': tree, 'gen-003': sun, 'gen-128': grapes, 'gen-133': wheel,
          'gen-145': silver_cup, 'gen-158': sheaves}


def guide(card: str, picture: np.ndarray, frames: int) -> list[np.ndarray]:
    if card == 'gen-004':
        draw = Animals(picture).frame
    else:
        c = Card(picture)
        draw = lambda t: GUIDES[card](c, t)  # noqa: E731
    return [np.clip(draw(i / (frames - 1)), 0, 255).astype(np.uint8) for i in range(frames)]
