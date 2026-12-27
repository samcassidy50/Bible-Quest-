"""
Smooth stained glass: the engine behind the story cards (docs/DESIGN.md §2.5).

A window is GW x GH units with a round-pointed top. A scene paints shapes back to front with
`Win.add(mask, colours, cut)`: `cut` splits the shape into panes, and each pane gets one of the
colours. The engine then draws the lead (thick round each shape, thin between the panes of one
shape) and the light falling through. All coordinates are window units, y down, fractions welcome.
Cuts split along whole numbers, so divide with `/` inside a cut and `//` only once, at the end, or
the line comes out as steps. Masks and cuts are worked out at PX pixels to a unit, so compare X and Y with ranges, never `==`:
draw marks with `ell` and `stroke`. Needs Pillow and numpy.
"""

from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

GW, GH = 104, 150  # the glass, in units
PX = 8  # painted pixels to a unit; the painter shrinks the result for the game
PW, PH = GW * PX, GH * PX
SPRING, RISE = 64, 62  # where the arch starts to curve, and how high it rises
RING = 6  # width of the frame round the glass
LEAD = '1b1730'
THICK, FINE, THIN = 2.1, 1.35, 0.95  # lead round shapes, round `fine` shapes, and between panes


def _grid(w: int, h: int) -> tuple[np.ndarray, np.ndarray]:
    y, x = np.mgrid[0 : h * PX, 0 : w * PX].astype(np.float32)
    return (y + 0.5) / PX - 0.5, (x + 0.5) / PX - 0.5


Y, X = _grid(GW, GH)  # a point's position is (X + 0.5, Y + 0.5)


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


def _raster(draw) -> np.ndarray:
    im = Image.new('L', (PW, PH))
    draw(ImageDraw.Draw(im))
    return np.array(im) > 127


def poly(pts) -> np.ndarray:
    return _raster(lambda d: d.polygon([(x * PX, y * PX) for x, y in pts], fill=255))


def smooth(pts, closed: bool = True, k: int = 24) -> list[tuple[float, float]]:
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


def stroke(width: float, *pts) -> np.ndarray:
    """A smooth line through the points with round ends: mouths, stalks, veins."""

    def draw(d):
        rad = width * PX / 2
        line = [(x * PX, y * PX) for x, y in smooth(list(pts), False)]
        d.line(line, fill=255, width=round(rad * 2))
        for x, y in line:
            d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=255)

    return _raster(draw)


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


def line_for(s: float) -> bool | float:
    """The lead (`fine`) that suits something drawn at size s."""
    return False if s >= 0.8 else True if s >= 0.55 else 1.0


class At:
    """Draws in its own small space: moved to (x, y), scaled by s, mirrored when flip is -1, and
    turned by `turn` degrees. Every method returns a mask, as the plain shapes do."""

    def __init__(self, x: float, y: float, s: float = 1, flip: int = 1, turn: float = 0):
        self.x, self.y, self.s, self.flip = x, y, s, flip
        self.cos, self.sin = math.cos(math.radians(turn)), math.sin(math.radians(turn))

    def p(self, px: float, py: float) -> tuple[float, float]:
        qx, qy = px * self.cos - py * self.sin, px * self.sin + py * self.cos
        return self.x + qx * self.s * self.flip, self.y + qy * self.s

    def poly(self, *pts) -> np.ndarray:
        return poly([self.p(*q) for q in pts])

    def blob(self, *pts) -> np.ndarray:
        return blob(*[self.p(*q) for q in pts])

    def ell(self, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
        a = [k * math.pi / 24 for k in range(48)]
        return self.poly(*[(cx + rx * math.cos(t), cy + ry * math.sin(t)) for t in a])

    def stroke(self, width: float, *pts) -> np.ndarray:
        return stroke(width * self.s, *[self.p(*q) for q in pts])

    def across(self, wide: float) -> np.ndarray:
        """Cut into upright strips `wide` across."""
        return np.floor(((X + 0.5 - self.x) * self.flip / self.s + 500) / wide)

    def down(self, high: float) -> np.ndarray:
        """Cut into level bands `high` tall."""
        return np.floor(((Y + 0.5 - self.y) / self.s + 500) / high)


# ── Cuts: how a shape is split into panes (a whole number per pixel) ─────────


def shards(n: int, seed: int) -> np.ndarray:
    """About n crazy-paving panes over the whole window."""
    p = np.random.default_rng(seed).uniform((-4, -4), (GW + 4, GH + 4), (n, 2)).astype(np.float32)
    best, near = np.full((PH, PW), np.inf, np.float32), np.zeros((PH, PW), int)
    for i, (a, b) in enumerate(p):
        d = (X - a) ** 2 + (Y - b) ** 2
        m = d < best
        best[m], near[m] = d[m], i
    return near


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


def _near(edge: np.ndarray, reach: float) -> np.ndarray:
    """Distance to the nearest marked pixel, in units; past `reach` it is only known to be far."""
    n = math.ceil(reach * PX) + 2
    d = np.where(edge, 0, np.float32(1e6)).astype(np.float32)
    for ax in (0, 1):  # an exact distance, one axis at a time
        pad = np.pad(d, [(n, n) if a == ax else (0, 0) for a in (0, 1)], constant_values=1e6)
        size, best = d.shape[ax], d
        for k in range(-n, n + 1):
            best = np.minimum(best, np.take(pad, range(n + k, n + k + size), ax) + k * k)
        d = best
    return np.sqrt(d) / PX


def _cover(d: np.ndarray) -> np.ndarray:
    """How much of a pixel is filled, from how far inside the edge it is (units)."""
    return np.clip(d * PX + 0.5, 0, 1)[..., None]


class Win:
    def __init__(self, light: tuple[float, float, float]):
        """`light` is (x, y, reach): where the light comes through strongest."""
        self.light = light
        self.id = np.zeros((PH, PW), int)
        self.grp = np.zeros((PH, PW), int)
        self.rgb = np.zeros((PH, PW, 3))
        self.width = np.full((PH, PW), THICK, np.float32)  # of the lead round each shape
        self.ink: list[tuple[np.ndarray, np.ndarray]] = []
        self.n = self.g = 1
        self.rng = np.random.default_rng(7)

    def add(self, m, cols, cut=None, var: float = 0.10, fine: bool | float = False, pick=None) -> None:
        """
        Paints a shape. `cols` is one colour or several, dealt out to the panes at random, or by
        `pick(cell)`. `var` is how much panes of one colour differ. `fine` gives a small shape a
        thinner lead line, so the lead does not swallow it; a number is the line's exact width.
        """
        cols = [cols] if isinstance(cols, str) else cols
        cells = np.zeros(m.sum(), int) if cut is None else np.asarray(cut)[m].astype(int)
        panes, which = np.unique(cells, return_inverse=True)
        rgb = np.zeros((len(panes), 3))
        for k, c in enumerate(panes):
            i = pick(int(c)) % len(cols) if pick else self.rng.integers(len(cols))
            rgb[k] = hexc(cols[i]) * (1 + self.rng.uniform(-var, var))
        self.rgb[m] = rgb[which]
        self.id[m] = self.n + which
        self.n += len(panes)
        self.grp[m] = self.g
        self.g += 1
        self.width[m] = (FINE if fine is True else fine) if fine else THICK

    def dot(self, m, col: str) -> None:
        """Paint on top of the glass and the lead: eyes, mouths, a beak."""
        self.ink.append((m, hexc(col)))

    def _lead(self) -> np.ndarray:
        """How far inside the lead each point is, in units (below 0: on the glass)."""

        def edge(a):
            e = np.zeros((PH, PW), bool)
            e[:, :-1] |= a[:, :-1] != a[:, 1:]
            e[:-1] |= a[:-1] != a[1:]
            return e

        shapes, panes = edge(self.grp), edge(self.id)
        thin = self.width.copy()  # an edge takes the thinner line of the shapes it parts
        thin[:, :-1] = np.minimum(thin[:, :-1], self.width[:, 1:])
        thin[:-1] = np.minimum(thin[:-1], self.width[1:])
        small = thin < 1.2
        lead = np.maximum(THIN / 2 - _near(panes & ~small, 1), THIN * 0.37 - _near(panes & small, 1))
        for width in np.unique(thin[shapes]):
            lead = np.maximum(lead, width / 2 - _near(shapes & (thin == width), width / 2))
        # The straight sides and the foot, which run along the edge of the picture.
        side = np.minimum(np.minimum(X + 0.5, GW - X - 0.5), GH - Y - 0.5)
        return np.maximum(lead, THICK / 2 - side)

    def problems(self) -> list[str]:
        """Shapes the lead has swallowed, and glass left unpainted."""
        lead, inside, out = self._lead() > 0, arch(1), []
        if (inside & (self.id == 0)).any():
            out.append('part of the window has no glass')
        size = np.bincount(self.grp[inside], minlength=self.g)
        seen = np.bincount(self.grp[inside & ~lead], minlength=self.g)
        lost = ((size >= 14 * PX * PX) & (seen < size * 0.2))[1:].sum()
        if lost:
            out.append(f'{lost} shape(s) hidden by the lead: make them bigger, rounder or `fine`')
        return out

    def _slope(self) -> np.ndarray:
        """-1 to 1 across each pane, every pane in its own direction."""
        i = self.id.ravel()
        size = np.maximum(np.bincount(i), 1)
        mx, my = (np.bincount(i, a.ravel()) / size for a in (X, Y))
        turn = np.random.default_rng(4).uniform(0, 2 * math.pi, len(size))
        across = (X - mx[self.id]) * np.cos(turn)[self.id] + (Y - my[self.id]) * np.sin(turn)[self.id]
        return np.clip(across / np.sqrt(size)[self.id] * PX * 1.4, -1, 1)

    def render(self) -> np.ndarray:
        lx, ly, reach = self.light
        glow = np.clip(1.12 - np.hypot(X - lx, Y - ly) / reach * 0.38, 0.74, 1.12)
        img = np.clip(self.rgb * 1.04, 0, 255) * glow[..., None] + self._slope()[..., None] * 9
        k = _cover(self._lead())
        img = img * (1 - k) + hexc(LEAD) * k
        for m, c in self.ink:
            soft = Image.fromarray(np.where(m, 255, 0).astype('uint8')).filter(ImageFilter.GaussianBlur(1))
            a = (np.asarray(soft) / 255)[..., None]
            img = img * (1 - a) + c * a
        return np.clip(img, 0, 255)

    def image(self) -> Image.Image:
        """The lit glass, PX pixels to a unit, transparent outside the arch."""
        outside = ~arch()
        self.id[outside] = self.grp[outside] = 0
        rgb = np.where(arch()[..., None], self.render(), hexc(LEAD))
        # A little lead past the arch, so no gap shows under the frame.
        a = np.where(arch(-0.7), 255, 0)
        return Image.fromarray(np.dstack([rgb, a]).astype('uint8'), 'RGBA')


# ── The pieces every card shares ─────────────────────────────────────────────


def frame(gold: bool) -> Image.Image:
    """The moulding round the glass (RING wider on every side), with an empty middle."""
    w, h = GW + 2 * RING, GH + 2 * RING
    yy, xx = _grid(w, h)
    d = _near(arch(0, RING, RING, yy, xx), RING)
    d = np.where(d > 0, d, -_near(~arch(0, RING, RING, yy, xx), 1))  # below 0: over the glass
    # Colour bands from the glass outwards, each up to this distance.
    trim = ((1.2, LEAD), (3.6, 'c98f2b'), (5.2, 'f6d365'), (RING, '8a5a1c')) if gold else ((1.2, LEAD), (3.6, '8f8ba6'), (RING, 'c3c0d4'))
    rgb = np.zeros((h * PX, w * PX, 3)) + hexc(trim[-1][1])
    for far, col in reversed(trim[:-1]):
        k = _cover(far - d)
        rgb = rgb * (1 - k) + hexc(col) * k
    a = _cover(RING - 0.1 - d) * _cover(d + 0.4)
    if gold:  # studs at the point, the shoulders and the foot
        for x, y in ((w / 2, 4), (3.6, RING + SPRING), (w - 3.6, RING + SPRING), (4.6, h - 4.6), (w - 4.6, h - 4.6)):
            for size, col, up in ((3.5, '3a2a18', 0), (2.8, 'e0a93a', 0), (1.3, 'fff0a8', 0.6)):
                k = _cover(size - np.hypot(xx + 0.5 - x + up, yy + 0.5 - y + up))
                rgb = rgb * (1 - k) + hexc(col) * k
                a = np.maximum(a, k)
    return Image.fromarray(np.dstack([rgb, a * 255]).astype('uint8'), 'RGBA')


def wall() -> Image.Image:
    """A tile of the stone wall the windows sit in; it repeats both ways. Pixel art, like the rest of the game."""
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
    a, b = (X + Y + 2) // 17, (X - Y + 170) // 17
    cols = ['a9c7d8', 'c9d9c0', 'e6d9a6', 'b7b8dc']
    w.add(arch(), cols, a * 100 + b, var=0.06, pick=lambda c: c // 100 + c % 100 * 3)
    border = arch() & ~arch(11)
    w.add(border, ['a3303a', '2b5fa8', '2f8a4a'], bricks(15, 200) + 7 * (X > 52), var=0.06, pick=lambda c: c // 50 + c)
    w.add(ell(52, 62, 21, 21), ['f7b733', 'ffd447'], rays(52, 62, 8, (12,)), pick=lambda c: c % 1000 + c // 1000)
    w.add(ell(52, 62, 7, 7), 'fff6c8')
    return w
