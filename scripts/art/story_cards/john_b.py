"""Pieces that come back on the cards of John 10 to 17 (jhn-052 to jhn-084). (x, y) is the middle of
the foot unless said otherwise, and `s` the size. Jesus is never drawn: these are things, places
and other people's poses."""

from __future__ import annotations

import numpy as np

from .glass import At, Win, X, Y, blob, bricks, ell, line_for, poly, rays, shards, stroke, under
from .people import CAST, arm, figure
from .props import flame

ROCK = ['8a8498', '7a7488', '9a94a8', '6e687c']
NIGHT = ('1f2468', '2b2f86', '3a2f86', '24409a')
BEAM = ('fffdf0', 'ffe98a', 'fff3c0')
LINEN = ['fffaf0', 'ece4d4', 'f8f0e0']


def box(x0: float, y0: float, x1: float, y1: float) -> np.ndarray:
    return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def tears(w: Win, *pts, s: float = 1) -> None:
    for x, y in pts:
        w.dot(ell(x, y, 1.2 * s, 2 * s), '4aa8e0')
        w.dot(ell(x - 0.3 * s, y - 0.5 * s, 0.4 * s, 0.6 * s), 'e8f8ff')


def slant(w: Win, x0: float, y0: float, x1: float, y1: float, top: float = 7, wide: float = 30, cols=BEAM) -> None:
    """A beam that falls slantwise from (x0, y0) to (x1, y1)."""
    w.add(poly([(x0 - top, y0), (x0 + top, y0), (x1 + wide / 2, y1), (x1 - wide / 2, y1)]), list(cols), rays(x0 - (x1 - x0) * 0.25, y0 - 34, 60), pick=lambda c: c)


def room(w: Win, cols=('6a3f4a', '5c3542', '784a54'), floor: float = 124, tiles=('8a5a3a', '7a4c30', '9a6844')) -> None:
    """The upper room: a plastered wall and a floor of boards."""
    w.add(np.ones_like(X, bool), list(cols), bricks(17, 30))
    w.add(under((-4, floor), (108, floor)), list(tiles), rays(52, floor - 60, 34))


def window(w: Win, x: float, y: float, rx: float = 11, ry: float = 15, cols=NIGHT, stars: bool = True) -> None:
    """A round-topped window in a wall; (x, y) is its middle."""
    m = blob((x - rx - 3, y + ry + 2), (x - rx - 3, y - ry * 0.4), (x, y - ry - 3), (x + rx + 3, y - ry * 0.4), (x + rx + 3, y + ry + 2))
    w.add(m, ['d8b078', 'c8a068'], rays(x, y, 10), fine=True)
    w.add(blob((x - rx, y + ry - 1), (x - rx, y - ry * 0.35), (x, y - ry), (x + rx, y - ry * 0.35), (x + rx, y + ry - 1)), list(cols), shards(150, 4), fine=True)
    if stars:
        for dx, dy, r in ((-0.4, -0.2, 1.1), (0.35, -0.45, 1.4), (0.3, 0.3, 1)):
            w.dot(ell(x + dx * rx, y + dy * ry, r, r), 'fff0a0')


def oil_lamp(w: Win, x: float, y: float, s: float = 1, face: int = 1, col: str = 'c8743c') -> None:
    t = At(x, y, s, face)
    fx, fy = t.p(17, -11)
    flame(w, fx, fy, 0.62 * s)
    w.add(t.blob((-13, -4), (-12, -11), (0, -13), (12, -14), (20, -12), (17, -7), (9, -1), (0, 0), (-8, 0)), [col, 'b8642f'], t.across(12), fine=line_for(s))
    w.add(t.stroke(3, (-11, -11), (-19, -12), (-17, -4), (-11, -4)), col, fine=1.0)


def stone(w: Win, x: float, y: float, r: float = 5, cols=('9a94a8', 'b0aabc')) -> None:
    w.add(blob((x - r, y + r * 0.2), (x - r * 0.6, y - r * 0.8), (x + r * 0.4, y - r * 0.9), (x + r, y), (x + r * 0.5, y + r * 0.8), (x - r * 0.6, y + r * 0.8)), cols[0], fine=1.0)
    w.dot(stroke(0.8, (x - r * 0.4, y - r * 0.4), (x + r * 0.2, y - r * 0.5)), 'd8d4e0')


def tomb(w: Win, x: float, y: float, s: float = 1, rolled: float | None = 27, inside=('2c2438', '382e46'), rock=ROCK, hill: bool = True) -> None:
    """A rock tomb; (x, y) is the middle of its doorstep. `rolled`: how far the round stone stands
    from the doorway (0 shuts it, None leaves it out)."""
    t = At(x, y, s)
    if hill:
        w.add(t.blob((-62, 4), (-52, -30), (-30, -58), (0, -68), (34, -60), (56, -28), (66, 4)), list(rock), shards(80, 12), fine=line_for(s))
    w.add(t.blob((-20, 0), (-20, -24), (-12, -40), (0, -44), (12, -40), (20, -24), (20, 0), (0, 1)), ['b8b0c4', 'a8a0b4'], rays(x, y - 18 * s, 11), fine=line_for(s))
    w.add(t.blob((-14, 0), (-14, -22), (-8, -34), (0, -37), (8, -34), (14, -22), (14, 0), (0, 1)), list(inside), t.down(14), fine=line_for(s))
    if rolled is not None:
        w.add(t.ell(rolled, -17, 18, 18), ['c8c0b4', 'b8b0a4', 'd4ccc0'], shards(160, 7), fine=line_for(s))


def wolf(w: Win, x: float, y: float, s: float = 1, face: int = 1, cols=('5a5a74', '6a6a86', '4a4a62')) -> None:
    t = At(x, y, s, face)
    w.add(t.blob((-20, -24), (-32, -22), (-40, -12), (-34, -11), (-22, -16)), cols[2], fine=1.0)
    for k in (-16, -10, 9, 15):
        w.add(t.poly((k - 2.4, -16), (k + 2.4, -16), (k + 2.2, 0), (k - 2.2, 0)), cols[2], fine=1.0)
    w.add(t.blob((-22, -24), (-8, -28), (8, -28), (18, -34), (24, -26), (16, -12), (-4, -14), (-18, -12)), list(cols), t.across(13), fine=line_for(s))
    for k in (18, 25):
        w.add(t.poly((k - 4, -36), (k, -47), (k + 4, -35)), cols[2], fine=1.0)
    w.add(t.blob((14, -37), (22, -40), (30, -36), (42, -29), (41, -24), (29, -23), (18, -26)), cols[1], fine=line_for(s))
    w.dot(t.ell(28, -33, 1.9, 1.6), 'ffd447')
    w.dot(t.ell(28.4, -33, 0.8, 1.4), '17121f')
    w.dot(t.ell(41.6, -28, 1.8, 1.5), '17121f')


def staff(w: Win, x: float, y: float, s: float = 1, col: str = 'b87a3c') -> None:
    """A shepherd's crook standing by itself."""
    w.add(At(x, y, s).stroke(4.4, (0, 0), (0, -40), (0, -72), (3, -84), (13, -86), (17, -76), (11, -71)), [col, 'a86c32'], Y // 17, fine=True)


def basin(w: Win, x: float, y: float, s: float = 1, cols=('c8864a', 'b8763c', 'd8965a')) -> None:
    t = At(x, y, s)
    w.add(t.blob((-26, -16), (-22, -4), (-12, 0), (12, 0), (22, -4), (26, -16), (0, -14)), list(cols), t.across(13), fine=line_for(s))
    w.add(t.ell(0, -16, 27, 7), cols[2], fine=line_for(s))
    w.add(t.ell(0, -16, 22.5, 4.8), ['5ab8e0', '8ad4f0', '3aa0cf'], t.across(12), fine=1.0)


def jug(w: Win, x: float, y: float, s: float = 1, face: int = 1, col=('c8643a', 'b85830')) -> None:
    t = At(x, y, s, face)
    w.add(t.stroke(3.4, (-8, -35), (-19, -33), (-18, -20), (-11, -15)), col[0], fine=True)
    w.add(t.blob((-8, 0), (-14, -14), (-9, -27), (-7, -38), (8, -40), (13, -38), (8, -31), (9, -27), (14, -14), (8, 0)), list(col), t.across(11), fine=line_for(s))
    w.add(t.stroke(2.6, (-12, -15), (0, -13), (12, -15)), 'f0d0a0', fine=1.0)


def towel(w: Win, x: float, y: float, s: float = 1) -> None:
    """A folded linen towel hanging from (x, y)."""
    t = At(x, y, s)
    w.add(t.blob((-13, 0), (0, -2), (13, 0), (14, 20), (12, 38), (0, 40), (-12, 38), (-14, 20)), LINEN, t.across(7), fine=line_for(s))
    for k in (28, 32.5):
        w.add(t.stroke(2, (-12.5, k), (0, k + 1.4), (12.5, k)), '5a8ac8', fine=1.0)


def sitting(w: Win, x: float, y: float, who: str, s: float = 0.7, mood: str = 'smile', arms=((-5, 46), (5, 46)), look: float = 0, shut: bool = False) -> None:
    """Someone on a low seat, seen from the front; (x, y) is the head's centre, the feet 97 below."""
    p = CAST[who]
    t = At(x, y, s)
    fine = line_for(s)
    for k in (-1, 1):
        w.add(t.stroke(7, (k * 8, 70), (k * 8, 94)), p['skin'], var=0.02, fine=fine)
        w.add(t.ell(k * 9, 97, 7, 4.4), p['skin'], var=0.02, fine=fine)
    figure(w, x, y, who, s, mood, 62, (None, None), look, shut)
    w.add(t.blob((-17, 52), (0, 50), (17, 52), (23, 62), (21, 80), (0, 84), (-21, 80), (-23, 62)), p['robe'], t.across(15), fine=fine)
    for k, hand in zip((-1, 1), arms):
        if hand:
            arm(w, t, p, k * 12.5, hand, k, fine)


def kneeling(w: Win, x: float, y: float, who: str, s: float = 0.7, face: int = 1, mood: str = 'smile', arms=(None, None), look: float = 3, shut: bool = False) -> None:
    """Someone kneeling, turned to one side; (x, y) is the head's centre, the ground 66 below.
    `arms` are the far and the near hand, measured towards `face`."""
    p = CAST[who]
    t = At(x, y, s, face)
    fine = line_for(s)
    w.add(t.blob((-10, 40), (-22, 50), (-40, 56), (-42, 65), (-10, 66), (16, 65), (16, 46)), p['robe'], t.across(14), fine=fine)
    figure(w, x, y, who, s, mood, 62, (None, None), look * face, shut)
    for k, hand in zip((-1, 1), arms):
        if hand:
            arm(w, t, p, k * 9, hand, k, fine)


def rooster(w: Win, x: float, y: float, s: float = 1, face: int = 1) -> None:
    """A standing rooster; (x, y) is the ground under its feet."""
    t = At(x, y, s, face)
    fine = line_for(s)
    for i, (a, b) in enumerate((((-34, -40), (-40, -22)), ((-30, -56), (-44, -44)), ((-20, -64), (-36, -64)))):
        w.add(t.blob((-10, -24), a, b, (-22, -18)), ('1f5a6a', '2f7a5a', '2a4a8a')[i], fine=fine)
    w.add(t.blob((-20, -26), (-8, -32), (4, -36), (8, -52), (17, -56), (22, -46), (21, -28), (12, -8), (-4, -4), (-15, -12)), ['c8502a', 'e07a34'], t.across(11), fine=fine)
    w.add(t.blob((6, -52), (17, -58), (23, -46), (24, -32), (14, -25), (4, -33)), 'f7b733', fine=fine)
    w.add(t.ell(8, -68, 3.6, 4) | t.ell(13, -71, 3.8, 4.4) | t.ell(19, -69, 3.4, 4), 'e02a2a', fine=1.0)
    w.add(t.ell(15, -60, 8, 8), 'f7b733', fine=fine)
    w.add(t.poly((22, -64), (33, -60), (22, -56)), 'f58a1f', fine=1.0)
    w.dot(t.ell(17, -62, 1.6, 1.8), '17121f')


def olive(w: Win, x: float, y: float, s: float = 1, cols=('4a6a58', '3a5a4a', '5a7a64')) -> None:
    t = At(x, y, s)
    w.add(t.blob((-10, 0), (-5, -14), (-8, -30), (-3, -46), (5, -46), (6, -30), (4, -14), (11, 0)), ['5a4a44', '6a5850'], t.down(13), fine=line_for(s))
    w.add(t.ell(0, -62, 24, 17) | t.ell(-18, -50, 15, 11) | t.ell(18, -50, 15, 11), list(cols), shards(130, 8), fine=line_for(s))


def frond(w: Win, x: float, y: float, s: float = 1, lean: float = 0, cols=('4fb04a', '3f9b4a')) -> None:
    """A palm branch held at (x, y): leaflets down both sides of a rib."""
    t = At(x, y, s, 1, lean)
    side = lambda q: [p for k in range(6) for p in ((q * (3 + 1.4 * min(k, 3)), -7 - k * 7), (q * (13 - 1.1 * abs(k - 2)), -16 - k * 7))]
    w.dot(t.stroke(2.4, (0, 4), (0, -6)), '8a7a3a')
    w.add(t.poly((0, -2), *side(-1), (0, -62), *side(1)[::-1]), list(cols), t.across(13), fine=1.0)
    w.dot(t.stroke(1.3, (0, -2), (0, -54)), 'd8ecaa')
    for k in range(6):
        for q in (-1, 1):
            w.dot(t.stroke(0.8, (0, -6 - k * 7), (q * 9, -13 - k * 7)), '1f5a2a')


def bust(w: Win, x: float, y: float, who: str, s: float = 1.3, mood: str = 'smile', arms=((-5, 43), (5, 43)), look: float = 0, shut: bool = False) -> None:
    """A large figure whose robe closes at the neck in front of long hair."""
    p = CAST[who]
    t = At(x, y, s)
    figure(w, x, y, who, s, mood, 88, (None, None), look, shut)
    if p.get('long'):
        w.add(t.blob((-9, 24), (0, 21), (9, 24), (14, 36), (0, 39), (-14, 36)), p['robe'][0], fine=line_for(s))
    for k, hand in zip((-1, 1), arms):
        if hand:
            arm(w, t, p, k * 12.5, hand, k, line_for(s))


def dusk(who: str) -> str:
    """The same person in grey evening colours, for a crowd that stays in the dark. Returns their name."""
    dim = lambda c: ''.join(f'{round(0.3 * sum(int(c[i : i + 2], 16) for i in (0, 2, 4)) / 3 + b):02x}' for b in (44, 46, 74))
    CAST[who + '-dusk'] = {k: dim(v) if isinstance(v, str) and len(v) == 6 and k != 'hat' else [dim(c) for c in v] if isinstance(v, list) else v for k, v in CAST[who].items()}
    return who + '-dusk'


def city(w: Win, y: float, cols=('e8cc94', 'dcbc80', 'f0d8a4'), gate: float | None = 52, dark: str = '6a4a3a', towers=((8, 30, 9), (30, 24, 8), (74, 26, 8), (96, 32, 9))) -> None:
    """The walls of Jerusalem across the window, standing on y."""
    for x, h, r in towers:
        w.add(box(x - r, y - h, x + r, y), list(cols), bricks(9, 11), fine=True)
        w.add(box(x - r - 1.5, y - h - 3.5, x + r + 1.5, y - h), cols[2], fine=1.0)
    w.add(box(-4, y - 17, 108, y + 2), list(cols), bricks(8.5, 15), fine=True)
    if gate is not None:
        w.add(box(gate - 15, y - 31, gate + 15, y + 2), list(cols), bricks(8.5, 12), fine=True)
        w.add(blob((gate - 9, y + 3), (gate - 9, y - 13), (gate, y - 23), (gate + 9, y - 13), (gate + 9, y + 3)), dark, fine=True)


__all__ = [n for n, v in list(globals().items()) if callable(v) and getattr(v, '__module__', '') == __name__] + ['ROCK', 'NIGHT', 'BEAM', 'LINEN', 'np']
