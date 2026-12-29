"""Rough movement for the story cards that the video model cannot move well by itself.

Each guide bends the finished painting, one frame at a time; animate_cards.py then has the model
repaint those frames ("guide" in art/story-cards-animated/cards.json says how freely, 0 to 1).
Positions are in the card's own units: 400 across and 577 down. Needs numpy."""

from __future__ import annotations

import numpy as np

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
    dx = crown * (9 * np.sin(TAU * t) + 1.6 * np.sin(TAU * (3 * t + x / 38 + y / 51)))
    dy = crown * 1.4 * np.sin(TAU * (3 * t + x / 45 - y / 40))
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


GUIDES = {'gen-002': tree, 'gen-003': sun}


def guide(card: str, picture: np.ndarray, frames: int) -> list[np.ndarray]:
    c = Card(picture)
    return [np.clip(GUIDES[card](c, i / (frames - 1)), 0, 255).astype(np.uint8) for i in range(frames)]
