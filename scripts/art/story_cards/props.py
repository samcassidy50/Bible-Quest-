"""Buildings, tools and food that come back on many story cards. (x, y) is the middle of the foot
unless said otherwise, and `s` the size."""

from __future__ import annotations

import math

import numpy as np

from .glass import At, Win, X, Y, bricks, ell, line_for, poly, rays, shards, smooth, stroke, under, waves

SAND = ['f0cf8a', 'e6c076', 'f7dc9e']
STONE = ['b8ac98', 'a89c88', 'c8bca8']
WATER = ['1d6fae', '2486c2', '185a96', '3aa0cf']
GOLD = 'f7c04a'


def light(w: Win, x: float, y: float, foot: float, wide: float, top: float = 5, cols=('fffdf0', 'ffe98a', 'fff3c0')) -> None:
    """God's light: a beam from (x, y) down to `foot`, `wide` across there."""
    m = poly([(x - top, y), (x + top, y), (x + wide / 2, foot), (x - wide / 2, foot)])
    w.add(m, list(cols), rays(x, y - 30, 60), pick=lambda c: c)


def glory(w: Win, x: float, y: float, r: float, n: int = 16) -> None:
    """God's light, round: bright in the middle with rays."""
    w.add(ell(x, y, r, r), ['ffe98a', 'fff3c0'], rays(x, y, n, (), 0.5 / n), pick=lambda c: c, fine=True)
    w.add(ell(x, y, r * 0.55, r * 0.55), 'fffdf0', fine=True)


def cloud(w: Win, x: float, y: float, s: float = 1, cols=('5a6484', '6a7494', '4a5474')) -> None:
    t = At(x, y, s)
    w.add(t.ell(0, 0, 15, 11) | t.ell(-15, 4, 12, 8) | t.ell(15, 4, 12, 8) | t.ell(-7, -5, 9, 8) | t.ell(8, -5, 10, 8), list(cols), shards(90, 8), fine=line_for(s))


def rain(w: Win, x0: float, x1: float, y0: float, y1: float, n: int = 16, slant: float = 5, col: str = 'bfe4f5', seed: int = 3) -> None:
    r = np.random.default_rng(seed)
    for k in range(n):
        x, y = x0 + (x1 - x0) * (k + r.uniform(0.2, 0.8)) / n, r.uniform(y0, y1)
        w.dot(stroke(0.9, (x, y), (x - slant * 0.5, y + 4.5), (x - slant, y + 9)), col)


def bolt(w: Win, x: float, y: float, s: float = 1, flip: int = 1) -> None:
    t = At(x, y, s, flip)
    w.add(t.poly((0, 0), (9, 0), (4, 14), (11, 14), (-5, 40), (0, 21), (-7, 21)), 'fff6a0', fine=True)


def ark(w: Win, x: float, y: float, s: float = 1, door: bool = False, turn: float = 0) -> None:
    """Noah's ark, side on; (x, y) is the middle of the keel. `door`: open, with a ramp."""
    t = At(x, y, s, 1, turn)
    wood = ['9a5a2c', 'b06c36', '8a4e26', 'c07c40']
    w.add(t.poly((-24, -62), (24, -62), (24, -34), (-24, -34)), ['c98d4a', 'b87a3c', 'd69c58'], t.across(12), fine=line_for(s))
    w.add(t.poly((-29, -60), (-20, -76), (20, -76), (29, -60)), ['b8402f', 'd0523a', 'a03428'], t.across(10) + 50 * t.down(8), fine=line_for(s))
    for k in (-14, 0, 14):
        w.add(t.poly((k - 3.5, -55), (k + 3.5, -55), (k + 3.5, -46), (k - 3.5, -46)), 'ffe27a', fine=True)
    hull = t.blob((-52, -42), (-30, -37), (0, -35), (30, -37), (52, -42), (47, -20), (34, -3), (0, 0), (-34, -3), (-47, -20))
    row = t.down(8.5)
    w.add(hull, wood, row * 50 + np.floor(t.across(1) / 21 + row * 0.43), fine=line_for(s))
    if door:
        w.add(t.poly((-10, -30), (10, -30), (10, -6), (-10, -6)), '4a2a18', fine=True)
        w.add(t.poly((-10, -8), (10, -8), (17, 9), (-17, 9)), ['c98d4a', 'b87a3c'], t.down(5), fine=True)


def rainbow(w: Win, x: float, y: float, r: float, band: float = 5.5, turn: float = 0, below: bool = False) -> None:
    """r is the outer edge. `below`: a whole ring, not only the half above y."""
    d = np.hypot(X + 0.5 - x, Y + 0.5 - y)
    cols = ['e8372f', 'f58a1f', 'ffd447', '4fb04a', '2f86d8', '8a48b0']
    m = (d < r) & (d > r - band * 6) & ((Y + 0.5 < y) | below)
    a = np.floor((np.arctan2(Y + 0.5 - y, X + 0.5 - x) / math.pi + 1 + turn) * 9)
    w.add(m, cols, np.floor((r - d) / band) + 10 * a, pick=lambda c: c % 10, var=0.06)


def hills(w: Win, top: float, cols, seed: int = 9, n: int = 50, swing: float = 6, phase: float = 0) -> None:
    pts = [(x, top + swing * math.sin(x / 17 + phase)) for x in range(-6, 113, 14)]
    w.add(under(*pts), list(cols), shards(n, seed))


def sea(w: Win, top: float, cols=tuple(WATER), high: float = 8, phase: float = 0, swing: float = 2.5) -> None:
    pts = [(x, top + swing * math.sin(x / 8 + phase)) for x in range(-6, 113, 6)]
    w.add(under(*pts), list(cols), waves(high, 2, 38, 22, phase))


def tent(w: Win, x: float, y: float, s: float = 1, cols=('d8a868', 'c89454', 'e4b87c')) -> None:
    t = At(x, y, s)
    w.add(t.blob((-34, 0), (-22, -18), (-8, -36), (0, -42), (8, -36), (22, -18), (34, 0)), list(cols), rays(x, y - 44 * s, 26), fine=line_for(s))
    w.add(t.blob((-10, 0), (-4, -20), (0, -31), (4, -20), (10, 0)), '4a2e22', fine=True)
    w.add(t.stroke(1.8, (0, -41), (0, -47)), '7a4a26', fine=True)


def house(w: Win, x: float, y: float, wide: float = 24, high: float = 30, cols=('e4c48c', 'd8b478', 'ecd09c'), window: str | None = '5a3a2c', door: bool = False) -> None:
    """A flat-roofed clay house."""
    w.add(poly([(x - wide / 2, y - high), (x + wide / 2, y - high), (x + wide / 2, y), (x - wide / 2, y)]), list(cols), bricks(9, 13), fine=True)
    w.add(poly([(x - wide / 2 - 1.5, y - high - 3), (x + wide / 2 + 1.5, y - high - 3), (x + wide / 2 + 1.5, y - high + 1), (x - wide / 2 - 1.5, y - high + 1)]), cols[1], fine=True)
    if window:
        for k in (-1, 1) if wide > 18 else (0,):
            wx = x + k * wide / 4
            w.add(poly([(wx - 2.5, y - high + 6), (wx + 2.5, y - high + 6), (wx + 2.5, y - high + 13), (wx - 2.5, y - high + 13)]), window, fine=True)
    if door:
        w.add(poly([(x - 4, y - 13), (x + 4, y - 13), (x + 4, y), (x - 4, y)]), '6a4028', fine=True)


def pyramid(w: Win, x: float, y: float, r: float, cols=('f0c878', 'e4b864'), dark=('c89048', 'b88040')) -> None:
    w.add(poly([(x - r, y), (x, y - r * 1.15), (x + r * 0.35, y)]), list(cols), bricks(8, 16), fine=r < 20)
    w.add(poly([(x + r * 0.35, y), (x, y - r * 1.15), (x + r, y)]), list(dark), bricks(8, 16), fine=r < 20)


def palm(w: Win, x: float, y: float, s: float = 1, lean: float = 4) -> None:
    t = At(x, y, s)
    top = (lean, -50)
    w.add(t.blob((-3.4, 0), (-2.4 + lean * 0.3, -25), (lean - 2, -50), (lean + 2, -50), (2.4 + lean * 0.4, -25), (3.4, 0)), ['9a6a3a', '8a5a2e'], t.down(7), pick=lambda c: c, fine=True)
    for a, ln in ((200, 25), (-20, 25), (160, 23), (20, 23), (235, 22), (-55, 22), (270, 20)):
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        tip = (top[0] + ln * c, top[1] + ln * d * 0.8 + 6)
        mid = (top[0] + ln * 0.5 * c, top[1] + ln * 0.55 * d - 4)
        w.add(t.blob(top, (mid[0], mid[1] - 3), tip, (mid[0], mid[1] + 3.5)), '3f9b4a' if a % 40 else '2f7f3f', fine=True)


def column(w: Win, x: float, top: float, base: float, wide: float = 11, cols=('e8c888', 'd8b474')) -> None:
    """A painted Egyptian column with a lotus top."""
    h = wide / 2
    w.add(poly([(x - h * 0.8, top + 10), (x + h * 0.8, top + 10), (x + h, base), (x - h, base)]), list(cols), Y // 14)
    w.add(poly([(x - h * 1.5, top), (x + h * 1.5, top), (x + h * 0.7, top + 12), (x - h * 0.7, top + 12)]), ['2f8a7a', 'c23a3a', '2b5fa8'], (X - x + 60) // 4.5, fine=True)
    for y in (top + 18, base - 12):
        w.add(poly([(x - h, y), (x + h, y), (x + h, y + 4), (x - h, y + 4)]), '2b8fb8', fine=True)


def sack(w: Win, x: float, y: float, s: float = 1, cols=('c8a068', 'b89058'), full: bool = False, tie: str = '8a4a2a') -> None:
    """full: open at the top and heaped with grain; else tied shut."""
    t = At(x, y, s)
    w.add(t.blob((-11, 0), (-13, -12), (-8, -23), (8, -23), (13, -12), (11, 0)), list(cols), t.across(9), fine=line_for(s))
    if full:
        w.add(t.ell(0, -23, 9.5, 5.5), 'f7c94a', fine=True)
        for k in (-5, -1, 3, 6):
            w.dot(t.ell(k, -23 + k % 3, 0.9, 0.9), 'c98a20')
    else:
        w.add(t.blob((-5, -24), (-7, -32), (0, -30), (7, -32), (5, -24)), cols[0], fine=True)
        w.add(t.stroke(2.6, (-5.5, -24), (5.5, -24)), tie, fine=True)


def jar(w: Win, x: float, y: float, s: float = 1, col: str = 'c8643a', band: str = 'f0d0a0') -> None:
    t = At(x, y, s)
    w.add(t.blob((-5, 0), (-10, -12), (-6, -22), (-4, -26), (4, -26), (6, -22), (10, -12), (5, 0)), col, fine=True)
    w.add(t.stroke(2.4, (-8.6, -14), (0, -13), (8.6, -14)), band, fine=True)
    w.add(t.stroke(3, (-5, -27), (5, -27)), col, fine=True)


def cup(w: Win, x: float, y: float, s: float = 1, cols=('e4e8f0', 'b8c0d0', 'f8faff'), wine: str | None = None) -> None:
    """A wide drinking cup on a foot: silver unless told otherwise."""
    t = At(x, y, s)
    w.add(t.poly((-7, 0), (7, 0), (3, -4), (2, -12), (-2, -12), (-3, -4)), cols[1], fine=line_for(s))
    w.add(t.blob((-13, -31), (-11, -18), (-3, -11), (3, -11), (11, -18), (13, -31)), list(cols), t.across(8), fine=line_for(s))
    w.add(t.ell(0, -31, 13, 3.6), wine or cols[1], fine=True)


def ear(w: Win, x: float, y: float, s: float = 1, lean: float = 0, cols=('f7c04a', 'ffd86a'), stalk: str = 'b9962e', rows: int = 5, long: float = 30) -> None:
    """An ear of grain on its stalk, growing from (x, y)."""
    t = At(x, y, s, 1, lean)
    w.add(t.stroke(2.8, (0, 0), (0, -long)), stalk, fine=1.0)
    for k in range(rows):
        q = -long - 4 - k * 6
        for side in (-1, 1):
            w.add(t.blob((0, q + 4), (side * 5, q - 1), (side * 4.5, q - 7), (0, q - 3)), cols[k % 2], fine=1.0)
    w.add(t.blob((0, -long - rows * 6 + 2), (3, -long - rows * 6 - 3), (0, -long - rows * 6 - 9), (-3, -long - rows * 6 - 3)), cols[0], fine=1.0)


def sheaf(w: Win, x: float, y: float, s: float = 1, lean: float = 0) -> None:
    t = At(x, y, s, 1, lean)
    w.add(t.blob((-3, -13), (-9, -26), (-8, -35), (0, -38), (8, -35), (9, -26), (3, -13)), ['ffd447', 'f7b733', 'ffe27a'], t.across(4), fine=1.0)
    w.add(t.poly((-4, -14), (4, -14), (8, 0), (-8, 0)), ['e8a52c', 'f7b733'], t.across(5), fine=1.0)
    w.add(t.stroke(3.6, (-4.5, -14), (4.5, -14)), 'c8322e', fine=1.0)


def basket(w: Win, x: float, y: float, s: float = 1, bread: bool = True, cols=('b9803c', 'a8702e')) -> None:
    t = At(x, y, s)
    if bread:
        for k in (-7, 0, 7):
            w.add(t.ell(k, -14, 5.4, 4.6), 'e8b060', fine=1.0)
    w.add(t.poly((-14, -12), (14, -12), (10, 0), (-10, 0)), list(cols), t.across(5) + 40 * t.down(4.2), fine=1.0)


def flame(w: Win, x: float, y: float, s: float = 1) -> None:
    t = At(x, y, s)
    w.add(t.blob((0, 0), (-9, -5), (-10, -15), (-4, -21), (-3, -31), (4, -23), (9, -15), (8, -5)), 'f2701f', fine=1.0)
    w.add(t.blob((0, -1), (-5, -5), (-4, -12), (0, -18), (4, -11), (5, -5)), 'ffd447', fine=1.0)


def altar(w: Win, x: float, y: float, s: float = 1, smoke: bool = True) -> None:
    t = At(x, y, s)
    if smoke:
        w.add(t.blob((-3, -44), (-9, -62), (0, -78), (-6, -98), (4, -102), (8, -80), (1, -62), (5, -44)), ['f0ece8', 'e0dce4'], t.down(16), fine=1.0)
    flame(w, x, y - 20 * s, s * 0.85)
    w.add(t.poly((-19, -22), (19, -22), (21, 0), (-21, 0)), STONE, bricks(7.5 * s, 11 * s), fine=1.0)


def bars(w: Win, x0: float, x1: float, top: float, base: float, n: int = 4, col: str = '3a3644') -> None:
    """Prison bars, painted on top of what is behind them."""
    for k in range(n):
        x = x0 + (x1 - x0) * k / (n - 1)
        w.add(poly([(x - 1.6, top), (x + 1.6, top), (x + 1.6, base), (x - 1.6, base)]), col, fine=1.0)


def cart(w: Win, x: float, y: float, s: float = 1, load=None) -> None:
    t = At(x, y, s)
    if load:
        w.add(t.blob((-22, -20), (-18, -34), (-4, -38), (12, -36), (22, -20)), list(load), t.across(11), fine=1.0)
    w.add(t.poly((-27, -22), (27, -22), (24, -10), (-24, -10)), ['b06c36', 'c07c40'], t.across(11), fine=1.0)
    w.add(t.stroke(2.4, (26, -14), (42, -16)), '7a4a26', fine=1.0)
    for k in (-14, 14):
        cx, cy = t.p(k, -8)
        w.add(t.ell(k, -8, 8.5, 8.5), ['d69c58', 'c98d4a'], rays(cx, cy, 8), fine=1.0)
        w.add(t.ell(k, -8, 2.4, 2.4), '7a4a26', fine=1.0)


def wall(w: Win, cols=('c8a878', 'b89868', 'd4b488'), high: float = 13, wide: float = 24) -> None:
    """A room's back wall, filling the window."""
    w.add(np.ones_like(X, bool), list(cols), bricks(high, wide))


def band(w: Win, y0: float, y1: float, cols, wide: float = 9) -> None:
    """A level strip of coloured blocks across the window: an Egyptian border."""
    w.add((Y + 0.5 >= y0) & (Y + 0.5 < y1), list(cols), (X + 200) // wide, pick=lambda c: c, var=0.05)


def bag(w: Win, x: float, y: float, s: float = 1, col: str = '8a4a5a') -> None:
    """A small purse of silver."""
    t = At(x, y, s)
    w.add(t.blob((-8, 0), (-9, -8), (-4, -14), (4, -14), (9, -8), (8, 0)), col, fine=1.0)
    w.add(t.blob((-4, -14), (-6, -19), (6, -19), (4, -14)), col, fine=1.0)
    w.add(t.stroke(2, (-4.5, -14), (4.5, -14)), GOLD, fine=1.0)


def coin(w: Win, x: float, y: float, r: float = 3.4, col: str = 'dfe4ee') -> None:
    w.add(ell(x, y, r, r), col, fine=1.0)
    w.dot(ell(x - r * 0.3, y - r * 0.3, r * 0.3, r * 0.3), 'ffffff')


def rope(pts, width: float = 2.4):
    return stroke(width, *smooth(pts, False, 4))


__all__ = [n for n, v in list(globals().items()) if callable(v) and getattr(v, '__module__', '') == __name__] + ['SAND', 'STONE', 'WATER', 'GOLD']
