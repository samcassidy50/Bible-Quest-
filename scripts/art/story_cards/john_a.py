"""Shapes that come back on the cards of John 1 to 5. (x, y) is the middle of the foot unless said
otherwise, and `s` the size."""

from __future__ import annotations

import numpy as np

from .glass import At, Win, X, Y, bricks, ell, line_for, poly, rays, shards, stroke

MARBLE = ['f7ecd2', 'ecdcb8', 'fff8e6']
CLAY = ['e4c48c', 'd8b478', 'ecd09c']


def box(x0: float, y0: float, x1: float, y1: float) -> np.ndarray:
    return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def ground(w: Win, top: float, cols, high: float = 9, wide: float = 26) -> None:
    """A level paved floor."""
    w.add(box(-4, top, 108, 154), list(cols), bricks(high, wide))


def temple(w: Win, x: float, y: float, s: float = 1, cols=MARBLE, trim: str = 'f7c04a', door: str = '8a5a2c', cut=None) -> None:
    """The front of the temple in Jerusalem, about 62 wide and 62 high. `cut` limits what shows."""
    t = At(x, y, s)
    k = np.ones_like(X, bool) if cut is None else cut
    fine = line_for(s)
    w.add(t.poly((-31, -4), (31, -4), (34, 0), (-34, 0)) & k, cols[1], fine=True)
    w.add(t.poly((-28, -8), (28, -8), (31, -4), (-31, -4)) & k, cols[2], fine=True)
    w.add(t.poly((-26, -56), (26, -56), (26, -8), (-26, -8)) & k, list(cols), t.across(13) + 50 * t.down(12), fine=fine)
    w.add(t.poly((-9, -38), (9, -38), (9, -8), (-9, -8)) & k, door, t.across(9), fine=True)
    for c in (-20, -12.5, 12.5, 20):
        w.add(t.poly((c - 2.6, -44), (c + 2.6, -44), (c + 2.6, -8), (c - 2.6, -8)) & k, cols[2], fine=1.0)
    w.add(t.poly((-28, -50), (28, -50), (28, -44), (-28, -44)) & k, trim, t.across(8), fine=1.0)
    w.add(t.poly((-29, -62), (29, -62), (29, -56), (-29, -56)) & k, trim, t.across(8), fine=True)


def well(w: Win, x: float, y: float, s: float = 1, cols=('b8ac98', 'a89c88', 'c8bca8'), water: str = '1d4f86') -> None:
    """A round stone well, 60 wide and 32 high, seen a little from above."""
    t = At(x, y, s)
    w.add(t.blob((-28, -26), (0, -20), (28, -26), (27, -4), (0, 3), (-27, -4)), list(cols), t.down(8) * 50 + t.across(13), fine=line_for(s))
    w.add(t.ell(0, -26, 30, 8.5), cols[2], rays(x, y - 26 * s, 12), fine=True)
    w.add(t.ell(0, -26, 20, 4.6), water, fine=True)


def fish(w: Win, x: float, y: float, s: float = 1, face: int = 1, col: str = '9ab8d8', turn: float = 0) -> None:
    t = At(x, y, s, face, turn)
    w.add(t.blob((13, 0), (6, -6), (-6, -4.5), (-12, 0), (-6, 4.5), (6, 6)) | t.poly((-9, 0), (-19, -7), (-16, 0), (-19, 7)), col, fine=1.0)
    w.dot(t.ell(7.5, -1.4, 1.3, 1.3), '17121f')
    w.dot(t.stroke(0.9, (3.5, -4), (2, 0), (3.5, 4)), '4a6484')


def lamp(w: Win, x: float, y: float, s: float = 1, cols=('c8643a', 'b8562e', 'd87a4c')) -> None:
    """A lit clay oil lamp, about 46 wide, its flame at the right-hand spout."""
    t = At(x, y, s)
    w.add(t.blob((23, -15), (17, -23), (19, -33), (23, -44), (28, -33), (29, -23)), 'f58a1f', fine=True)
    w.add(t.blob((23, -16), (20, -22), (21, -28), (23, -34), (26, -28), (26, -22)), 'fff0a0', fine=1.0)
    w.add(t.stroke(4, (-16, -12), (-27, -17), (-25, -6), (-14, -5)), cols[1], fine=True)
    w.add(t.blob((-18, -12), (-8, -18), (8, -18), (18, -15), (27, -17), (27, -11), (16, -4), (9, 0), (-9, 0), (-17, -5)), list(cols), t.across(12), fine=line_for(s))
    w.add(t.ell(-1, -17, 8, 2.8), '5a2c1c', fine=1.0)


def heart(x: float, y: float, r: float) -> np.ndarray:
    """A heart as a mask; (x, y) is its middle and r about half its width."""
    a = np.linspace(0, 2 * np.pi, 120)
    return poly([(x + r * np.sin(t) ** 3, y - r / 16 * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))) for t in a])


def doorway(w: Win, x: float, y: float, wide: float, high: float, col='fff3c0', rim='c8a878') -> None:
    """An arched opening."""

    def m(k: float) -> np.ndarray:
        h = wide / 2 + k
        return box(x - h, y - high + wide / 2, x + h, y) | ell(x, y - high + wide / 2, h, h)

    w.add(m(4), [rim] if isinstance(rim, str) else list(rim), rays(x, y - high * 0.6, 16), fine=True)
    w.add(m(0), [col] if isinstance(col, str) else list(col), None if isinstance(col, str) else rays(x, y - high * 0.5, 10), fine=True)


def stone(w: Win, x: float, y: float, r: float = 6, col: str = 'a8a0a8') -> None:
    w.add(At(x, y, r / 6).blob((-6, 1), (-4, -4), (1, -5), (5.5, -2), (5, 3), (-1, 4.5)), col, fine=1.0)


def town(w: Win, y: float, seed: int = 2, cols=CLAY, x0: float = 6, x1: float = 98, n: int = 6, high: float = 24, window: str = '5a3a2c') -> None:
    """A row of flat-roofed clay houses."""
    from .props import house

    r = np.random.default_rng(seed)
    for k in range(n):
        house(w, x0 + (x1 - x0) * (k + 0.5) / n, y, (x1 - x0) / n + 1, high * r.uniform(0.65, 1.2), cols, window)


__all__ = [n for n, v in list(globals().items()) if callable(v) and getattr(v, '__module__', '') == __name__] + ['MARBLE', 'CLAY']
