"""Plants and other pieces that come back on many story cards."""

from __future__ import annotations

from .glass import Win, X, Y, blob, ell, poly, shards

LEAVES = ['3f9b4a', '2f7f3f', '5fb648', '78c24f']
DARK_LEAVES = ['1f5a3a', '184a34', '2a6e44', '235f4a']
BARK = ['7a4a26', '8f5a2e']


def trunk(w: Win, x: float, top: float, base: float, wide: float = 5, cols=BARK) -> None:
    w.add(blob((x - wide * 1.7, base), (x - wide, base - 9), (x - wide * 0.8, top), (x + wide * 0.8, top), (x + wide, base - 9), (x + wide * 1.7, base)), cols, Y // 11)


def crown(w: Win, x: float, y: float, r: float, cols=LEAVES, seed: int = 3, fruit: str | None = None, panes: int = 95) -> None:
    """Round leafy top, 2.8r wide, with a few fruits."""
    m = ell(x, y, r, r * 0.8) | ell(x - r * 0.72, y + r * 0.3, r * 0.62, r * 0.5) | ell(x + r * 0.72, y + r * 0.3, r * 0.62, r * 0.5)
    w.add(m, cols, shards(panes, seed))
    if fruit:
        for dx, dy in ((-0.6, 0.35), (0.05, -0.35), (0.7, 0.3), (0.05, 0.4)):
            berry(w, x + dx * r, y + dy * r, fruit)


def berry(w: Win, x: float, y: float, col: str, r: float = 3.6) -> None:
    w.add(ell(x, y, r, r), col, fine=True)
    w.dot(ell(x - 1, y - 1, 1, 1), 'fff0d8')


def flower(w: Win, x: float, y: float, col: str) -> None:
    w.add(ell(x, y, 4, 4), col, fine=True)
    w.dot(ell(x, y, 1.2, 1.2), 'fff8d8')


def leaf(w: Win, x: float, y: float, dx: float, dy: float, col: str = '5fb648') -> None:
    """A single leaf from (x, y) to (x + dx, y + dy)."""
    mx, my = x + dx * 0.45, y + dy * 0.45
    w.add(blob((x, y), (mx - dy * 0.32, my + dx * 0.32), (x + dx, y + dy), (mx + dy * 0.32, my - dx * 0.32)), col)
