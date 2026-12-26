"""
Pixel stained glass: the engine behind the story cards (docs/DESIGN.md §2.5).

A window is GW x GH pixels with a round-pointed top. A scene paints shapes back to front with
`Win.add(mask, colours, cut)`: `cut` splits the shape into panes, and each pane gets one of the
colours. The engine then draws the lead (2-3 px round each shape, 1 px between panes of one shape),
the light falling through, the bevels and the sparkle. All coordinates are window pixels, y down.
Needs Pillow and numpy.
"""

from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

GW, GH = 104, 150  # the glass
SPRING, RISE = 64, 62  # where the arch starts to curve, and how high it rises
RING = 6  # width of the frame round the glass
LEAD = '17121f'
Y, X = np.mgrid[0:GH, 0:GW]


def hexc(s: str) -> np.ndarray:
    return np.array([int(s[i : i + 2], 16) for i in (0, 2, 4)], float)


# ── Shapes: every one returns a mask ─────────────────────────────────────────


def arch(inset: float = 0.0, ox: int = 0, oy: int = 0, yy=Y, xx=X) -> np.ndarray:
    """The whole window, drawn in by `inset` (negative: larger)."""
    x, y = xx - ox + 0.5, yy - oy + 0.5
    r = ((GW / 2) ** 2 + RISE**2) / GW
    top = (np.hypot(x - r, y - SPRING) <= r - inset) & (np.hypot(x - (GW - r), y - SPRING) <= r - inset)
    side = (x >= inset) & (x <= GW - inset)
    return np.where(y < SPRING, top, side) & (y <= GH - inset) & (y > min(0, inset))


def _raster(draw, limit: int) -> np.ndarray:
    im = Image.new('L', (GW * 4, GH * 4))
    draw(ImageDraw.Draw(im))
    return np.array(im.resize((GW, GH), Image.BOX)) > limit


def poly(pts) -> np.ndarray:
    return _raster(lambda d: d.polygon([(x * 4, y * 4) for x, y in pts], fill=255), 127)


def smooth(pts, closed: bool = True, k: int = 8) -> list[tuple[float, float]]:
    """A curve through the points."""
    n, out = len(pts), []
    at = lambda j: np.array(pts[j % n] if closed else pts[min(max(j, 0), n - 1)], float)
    for i in range(n if closed else n - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for s in range(k):
            t = s / k
            p = 2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3
            out.append(tuple(0.5 * p))
    return out if closed else out + [tuple(pts[-1])]


def blob(*pts) -> np.ndarray:
    """A smooth closed shape through the points."""
    return poly(smooth(list(pts)))


def under(*pts) -> np.ndarray:
    """Everything below a smooth line: hills, sea, ground."""
    return poly(smooth(list(pts), False) + [(GW + 5, GH + 5), (-5, GH + 5)])


def ell(cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    return ((X + 0.5 - cx) / rx) ** 2 + ((Y + 0.5 - cy) / ry) ** 2 <= 1


def star(cx: float, cy: float, r: float, points: int = 4, inner: float = 0.42) -> np.ndarray:
    n = points * 2
    ln = lambda i: r if i % 2 == 0 else r * inner
    a = lambda i: i * 2 * math.pi / n - math.pi / 2
    return poly([(cx + ln(i) * math.cos(a(i)), cy + ln(i) * math.sin(a(i))) for i in range(n)])


# ── Cuts: how a shape is split into panes (a whole number per pixel) ─────────


def shards(n: int, seed: int) -> np.ndarray:
    """About n crazy-paving panes over the whole window."""
    p = np.random.default_rng(seed).uniform((-4, -4), (GW + 4, GH + 4), (n, 2))
    return np.argmin([(X - a) ** 2 + (Y - b) ** 2 for a, b in p], 0)


def rays(cx: float, cy: float, n: int, rings=(), off: float = 0.0) -> np.ndarray:
    """n rays out of a point, also cut at the ring radii. Cell = ray + 1000 * ring."""
    a = ((np.arctan2(Y + 0.5 - cy, X + 0.5 - cx) / (2 * math.pi) + off) % 1 * n).astype(int)
    return a + 1000 * np.digitize(np.hypot(X + 0.5 - cx, Y + 0.5 - cy), rings)


def waves(h: float, amp: float, per: float, cut: float, ph: float = 0.0) -> np.ndarray:
    """Wavy courses `h` high in panes `cut` wide: water, sky. Cell = 100 * course + pane."""
    b = np.floor((Y + amp * np.sin(X / per * 2 * math.pi + ph)) / h).astype(int)
    return b * 100 + ((X + b * cut * 0.45) // cut).astype(int)


def bricks(h: float, w: float, tilt: float = 0.0) -> np.ndarray:
    """Straight courses with staggered joints: planks, tiles, walls."""
    b = np.floor((Y + tilt * X) / h).astype(int)
    return b * 50 + np.floor((X + b * w * 0.43) / w).astype(int)


# ── The window ───────────────────────────────────────────────────────────────


class Win:
    def __init__(self, light: tuple[float, float, float]):
        """`light` is (x, y, reach): where the light comes through strongest."""
        self.light = light
        self.id = np.zeros((GH, GW), int)
        self.grp = np.zeros((GH, GW), int)
        self.rgb = np.zeros((GH, GW, 3))
        self.fine = np.zeros((GH, GW), bool)
        self.ink: list[tuple[np.ndarray, np.ndarray]] = []
        self.n = self.g = 1
        self.rng = np.random.default_rng(7)

    def add(self, m, cols, cut=None, var: float = 0.10, fine: bool = False, pick=None) -> None:
        """
        Paints a shape. `cols` is one colour or several, dealt out to the panes at random, or by
        `pick(cell)`. `var` is how much panes of one colour differ. `fine` gives a small shape a
        1 px lead line, so the lead does not swallow it.
        """
        cols = [cols] if isinstance(cols, str) else cols
        cut = np.zeros((GH, GW), int) if cut is None else cut
        for c in np.unique(cut[m]):
            mm = m & (cut == c)
            i = pick(int(c)) % len(cols) if pick else self.rng.integers(len(cols))
            self.rgb[mm] = hexc(cols[i]) * (1 + self.rng.uniform(-var, var))
            self.id[mm] = self.n
            self.n += 1
        self.grp[m] = self.g
        self.g += 1
        self.fine[m] = fine

    def dot(self, m, col: str) -> None:
        """Paint on top of the glass and the lead: eyes, mouths, a beak."""
        self.ink.append((m, hexc(col)))

    def _lead(self) -> np.ndarray:
        def edge(a):
            e = np.zeros((GH, GW), bool)
            e[:, :-1] |= a[:, :-1] != a[:, 1:]
            e[:-1] |= a[:-1] != a[1:]
            return e

        big = edge(self.grp) & ~self.fine
        thick = big.copy()
        thick[:, 1:] |= big[:, :-1]
        thick[1:] |= big[:-1]
        return edge(self.id) | (thick & ~self.fine)

    def problems(self) -> list[str]:
        """Shapes the lead has swallowed, and glass left unpainted."""
        lead, inside, out = self._lead(), arch(1), []
        if (inside & (self.id == 0)).any():
            out.append('part of the window has no glass')
        lost = 0
        for i in range(1, self.g):
            shape = (self.grp == i) & inside
            size, seen = shape.sum(), (shape & ~lead).sum()
            if size >= 10 and seen < size * 0.2:
                lost += 1
        if lost:
            out.append(f'{lost} shape(s) hidden by the lead: make them bigger, rounder or `fine`')
        return out

    def render(self) -> np.ndarray:
        lead, img = self._lead(), self.rgb.copy()
        lx, ly, reach = self.light
        g = np.clip(1.22 - np.hypot(X - lx, Y - ly) / reach * 0.62, 0.62, 1.25)
        g = np.round((g + (((X + Y) % 2) - 0.5) * 0.05) * 14) / 14  # dithered bands of light
        img *= g[..., None]
        near = lambda d, ax: np.roll(lead, d, ax)
        hi = (near(1, 0) | near(1, 1)) & ~lead
        lo = (near(-1, 0) | near(-1, 1)) & ~lead & ~hi
        img[hi] = img[hi] * 0.8 + 255 * 0.2
        img[lo] *= 0.82
        speck = self.rng.random((GH, GW)) < 0.035
        img[speck] = img[speck] * 0.86 + 255 * 0.14
        img[lead] = hexc(LEAD)
        img[lead & ~near(1, 0) & (g > 1)] = hexc('2c2436')
        for m, c in self.ink:
            img[m] = c
        return np.clip(img, 0, 255)

    def image(self) -> Image.Image:
        """The lit glass, transparent outside the arch."""
        a = np.where(arch(), 255, 0)
        rgb = np.where(arch(1)[..., None], self.render(), hexc(LEAD))
        return Image.fromarray(np.dstack([rgb, a]).astype('uint8'), 'RGBA')


# ── The pieces every card shares ─────────────────────────────────────────────


def frame(gold: bool) -> Image.Image:
    """The moulding round the glass (RING wider on every side), with an empty middle."""
    h, w = GH + 2 * RING, GW + 2 * RING
    yy, xx = np.mgrid[0:h, 0:w]
    a = lambda k: arch(-k, RING, RING, yy, xx)
    c = np.zeros((h, w, 4))
    trim = ['3a2a18', 'f6d365', 'c98f2b', '8a5a1c'] if gold else ['2b2836', 'b9b5c6', '918da2', '5d5970']
    for k, col in zip((6, 5, 3.6, 2), trim):
        c[a(k)] = [*hexc(col), 255]
    c[a(1)] = [*hexc(LEAD), 255]
    c[a(0)] = 0
    if gold:  # studs at the point, the shoulders and the foot
        for x, y in ((w // 2, 5), (3, RING + SPRING), (w - 4, RING + SPRING), (5, h - 6), (w - 6, h - 6)):
            d = abs(xx - x) + abs(yy - y)
            for r, col in ((5, '3a2a18'), (4, 'c98f2b'), (2, 'fff0a8')):
                c[d <= r] = [*hexc(col), 255]
    return Image.fromarray(c.astype('uint8'), 'RGBA')


def wall() -> Image.Image:
    """A tile of the stone wall the windows sit in; it repeats both ways."""
    w, h = 160, 96
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.random.default_rng(5)
    row = yy // 12
    shifted = (xx + (row % 2) * 10) % w
    tone = r.uniform(0.86, 1.05, (h // 12, w // 20))
    c = hexc('565366') * tone[row, shifted // 20][..., None]
    joint = (yy % 12 == 0) | (shifted % 20 == 0)
    c[joint] *= 0.64
    c[(yy % 12 == 1) & ~joint] *= 1.13
    c *= 1 + (r.random((h, w, 1)) - 0.5) * 0.09
    return Image.fromarray(np.clip(c, 0, 255).astype('uint8'), 'RGB')


def plain() -> Win:
    """The patterned window of a passage whose scene is not painted yet."""
    w = Win((52, 40, 110))
    a, b = (X + Y + 1) // 17, (X - Y + 170) // 17
    cols = ['a9c7d8', 'c9d9c0', 'e6d9a6', 'b7b8dc']
    w.add(arch(), cols, a * 100 + b, var=0.06, pick=lambda c: c // 100 + c % 100 * 3)
    border = arch() & ~arch(11)
    w.add(border, ['a3303a', '2b5fa8', '2f8a4a'], bricks(15, 200) + 7 * (X > 52), var=0.06, pick=lambda c: c // 50 + c)
    w.add(ell(52, 62, 21, 21), ['f7b733', 'ffd447'], rays(52, 62, 8, (12,)), pick=lambda c: c % 1000 + c // 1000)
    w.add(ell(52, 62, 7, 7), 'fff6c8')
    return w
