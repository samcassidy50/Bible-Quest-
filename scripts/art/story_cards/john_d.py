"""Pieces for John's last story cards (jhn-085 to jhn-102): the garden, the courtyard, Pilate's
palace, the cross, the tomb and the shore. Jesus is never drawn. (x, y) is the middle of the foot
unless said otherwise."""

from __future__ import annotations

import math

import numpy as np

from .glass import At, Win, X, Y, blob, bricks, ell, line_for, poly, rays, shards, stroke, under
from .nature import DARK_LEAVES
from .people import BLACK, BROWN, CAST, arm, head
from .props import flame

CAST.setdefault('door-girl', dict(skin='b9774a', shade='a9683f', hair=BLACK, long=True, robe=['d89a3a', 'e4aa4c'], sash='8a3a5a', hat='cloth', hatcol=['d8a8c8', 'c894b6'], band='8a3a5a'))
CAST.setdefault('mary-clopas', dict(skin='9a5f3a', shade='8a5230', hair=BLACK, long=True, robe=['6a8a4a', '7a9a5a'], sash='f0dca8', hat='cloth', hatcol=['d8e0b0', 'c4cf98'], band='4a6a34'))
CAST.setdefault('mary-sister', dict(skin='b9774a', shade='a9683f', hair=BROWN, long=True, robe=['8a6ab8', '9a7ac8'], sash='f0e4f8', hat='cloth', hatcol=['dccdf0', 'cab8e4'], band='6a4a98'))

DUSK = ('3a2f6e', '4a3a80', '5a3f86', '2f2a60')
COOL = ('2a3560', '33406e', '24304f', '3c4a7a')
ROCK = ('a89a8c', '988a7e', 'b8aa9a')


def sky(w: Win, cols, x: float = 52, y: float = -10, n: int = 22, rings=(50, 84)) -> None:
    """Everything behind, its panes fanning out from a point above the window."""
    w.add(np.ones_like(X, bool), list(cols), rays(x, y, n, rings), pick=lambda c: c % 1000 + c // 1000)


def stars(w: Win, spots) -> None:
    for x, y, r in spots:
        w.dot(ell(x, y, r, r), 'fff0b0')


def beam(w: Win, x0: float, y0: float, x1: float, y1: float, wide: float, top: float = 5, cols=('fffdf0', 'ffe98a', 'fff3c0')) -> None:
    """A slanting beam of light from (x0, y0) to a foot `wide` across at (x1, y1)."""
    w.add(poly([(x0 - top, y0), (x0 + top, y0), (x1 + wide / 2, y1), (x1 - wide / 2, y1)]), list(cols), rays(x0, y0 - 30, 60), pick=lambda c: c)


def cross(w: Win, x: float, y: float, s: float = 1, sign: bool = False, col: str = '5a3a26') -> None:
    """An empty wooden cross, for far away. The sign is blank."""
    t = At(x, y, s)
    w.add(t.poly((-3.4, 0), (-3.4, -40), (-16, -40), (-16, -47), (-3.4, -47), (-3.4, -60), (3.4, -60), (3.4, -47), (16, -47), (16, -40), (3.4, -40), (3.4, 0)), col, fine=line_for(s) or True)
    if sign:
        w.add(t.poly((-8, -59), (8, -59), (8, -52), (-8, -52)), 'fff0cc', fine=1.0)


def lantern(w: Win, x: float, y: float, s: float = 1) -> None:
    """Hangs from (x, y)."""
    t = At(x, y, s)
    w.add(t.stroke(1.8, (0, 0), (0, 5)), '3a2a20', fine=1.0)
    w.add(t.poly((-5, 7), (5, 7), (7, 21), (-7, 21)), ['ffe27a', 'ffd14a'], t.across(7), fine=1.0)
    w.add(t.poly((-7, 8), (0, 2), (7, 8)), '8a5a2e', fine=1.0)
    w.add(t.poly((-8, 20), (8, 20), (8, 24), (-8, 24)), '8a5a2e', fine=1.0)


def spear(w: Win, x0: float, y0: float, x1: float, y1: float) -> None:
    """From the butt (x0, y0) to the point (x1, y1)."""
    w.add(stroke(2.2, (x0, y0), (x1, y1)), '8a5a34', fine=1.0)
    a = math.degrees(math.atan2(y1 - y0, x1 - x0)) + 90
    t = At(x1, y1, 1, 1, a)
    w.add(t.blob((-3.6, 0), (0, -11), (3.6, 0), (0, 3)), 'dfe4ee', fine=1.0)


def sword(w: Win, x: float, y: float, s: float = 1, turn: float = 0) -> None:
    """(x, y) is the grip; turn 0 points up, 180 down."""
    t = At(x, y, s, 1, turn)
    w.add(t.poly((-3, -5), (3, -5), (3, -34), (0, -41), (-3, -34)), ['eef2fa', 'c8d0e0'], t.across(3), fine=1.0)
    w.add(t.stroke(3.4, (-8, -5), (8, -5)), 'f7c04a', fine=1.0)
    w.add(t.stroke(3.6, (0, -3), (0, 6)), '7a4a26', fine=1.0)


def olive(w: Win, x: float, y: float, s: float = 1, cols=tuple(DARK_LEAVES), bark=('4a3430', '5a4038')) -> None:
    """A twisted olive tree."""
    t = At(x, y, s)
    w.add(t.blob((-13, 0), (-6, -12), (-8, -28), (-4, -46), (5, -46), (4, -30), (8, -14), (14, 0)), list(bark), t.down(13), fine=line_for(s))
    w.add(t.ell(0, -62, 24, 19) | t.ell(-19, -52, 15, 12) | t.ell(20, -53, 15, 12), list(cols), shards(int(95 / max(s, 0.5)), 4), fine=line_for(s))


def coals(w: Win, x: float, y: float, s: float = 1, fires=((-9, 0.6), (9, 0.6), (0, 0.85))) -> None:
    """A fire of coals."""
    t = At(x, y, s)
    for dx, q in fires:
        px, py = t.p(dx, -6)
        flame(w, px, py, q * s)
    for dx, dy, col in ((-16, -3, '5a2a2a'), (16, -3, '5a2a2a'), (-9, -5, 'e8502a'), (9, -5, 'e8502a'), (0, -5, 'ff9a3a'), (-5, 0, '6a3030'), (6, 0, 'd8442a')):
        w.add(t.ell(dx, dy, 6.4, 4.6), col, fine=1.0)


def fish(w: Win, x: float, y: float, s: float = 1, face: int = 1, turn: float = 0, cols=('9ad0e8', '6fb4d8')) -> None:
    t = At(x, y, s, face, turn)
    w.add(t.poly((-8, 0), (-17, -7), (-15, 0), (-17, 7)), cols[1], fine=1.0)
    w.add(t.blob((-10, 0), (-2, -6.5), (8, -4.5), (13, 0), (8, 4.5), (-2, 6.5)), list(cols), t.across(9), fine=1.0)
    w.dot(t.ell(8.4, -1.2, 1.2, 1.2), '1a1a2a')


def bolted(w: Win, x: float, y: float, wide: float = 34, high: float = 74, wood=('8a5a34', '7a4c2a', '9a6a3e'), bars=(0.3, 0.6)) -> None:
    """A door, shut and barred."""
    a = wide / 2
    w.add(blob((x - a - 5, y), (x - a - 5, y - high * 0.66), (x, y - high - 6), (x + a + 5, y - high * 0.66), (x + a + 5, y)) & (Y + 0.5 < y), ['8a80a0', '9a90b0'], rays(x, y - high * 0.4, 18))
    w.add(blob((x - a, y + 8), (x - a, y - high * 0.64), (x, y - high), (x + a, y - high * 0.64), (x + a, y + 8)) & (Y + 0.5 < y), list(wood), np.floor((X - x + 200) / (wide / 4)))
    for q in bars:
        w.add(poly([(x - a - 3, y - high * q - 3), (x + a + 3, y - high * q - 3), (x + a + 3, y - high * q + 3), (x - a - 3, y - high * q + 3)]), '5a5a70', fine=True)


def tomb(w: Win, x: float, y: float, s: float = 1, stone: str = 'side', cols=ROCK, hole=('2a2238', '342a44')) -> None:
    """A tomb cut in a rock. stone: 'side' (rolled away), 'shut' or 'none'. (x, y) is the foot of the door."""
    t = At(x, y, s)
    w.add(t.blob((-52, 4), (-46, -30), (-30, -52), (0, -62), (30, -52), (48, -28), (54, 4)), list(cols), shards(int(70 / max(s, 0.5)), 6), fine=line_for(s))
    if stone != 'shut':
        w.add(t.blob((-15, 2), (-15, -22), (0, -38), (15, -22), (15, 2)) & (Y + 0.5 < y), list(hole), bricks(11, 14), fine=line_for(s))
    if stone != 'none':
        roller(w, *(t.p(0, -18) if stone == 'shut' else t.p(30, -17)), 18 * s)


def roller(w: Win, x: float, y: float, r: float) -> None:
    """The round stone; (x, y) is its middle."""
    w.add(ell(x, y, r, r), ['d8ccb8', 'c8bca8', 'e4d8c4'], rays(x, y, 7, (), 0.04), fine=r < 14)
    w.add(ell(x, y, r * 0.42, r * 0.42), 'cabda6', fine=True)


def rooster(w: Win, x: float, y: float, s: float = 1, face: int = 1) -> None:
    """Crowing; (x, y) is its feet."""
    t = At(x, y, s, face)
    fine = line_for(s)
    for k in (-3, 5):
        w.add(t.stroke(2.4, (k, -12), (k, -1), (k + 4, 0)), 'e8a030', fine=1.0)
    for (ax, ay), (bx, by), (cx, cy), col in (((-14, -22), (-34, -30), (-37, -8), '1f6a5a'), ((-14, -26), (-36, -42), (-45, -20), '2b5fa8'), ((-12, -30), (-30, -54), (-46, -40), '1f7a6a')):
        w.add(t.stroke(6.5, (ax, ay), (bx, by), (cx, cy)), col, fine=1.0)
    w.add(t.blob((-18, -24), (-10, -34), (2, -33), (9, -46), (16, -52), (22, -44), (19, -24), (8, -11), (-8, -11)), ['c8482a', 'd8602e', 'b83a26'], t.across(11), fine=fine)
    w.add(t.blob((8, -36), (12, -52), (19, -56), (24, -44), (20, -30), (13, -28)), ['f0a040', 'f7b850'], t.down(9), fine=1.0)
    w.add(t.blob((-12, -25), (-2, -29), (7, -24), (1, -16), (-9, -16)), '8a2f2a', fine=1.0)
    w.add(t.ell(17, -58, 7, 7), 'f0a040', fine=1.0)
    w.add(t.blob((9, -62), (8, -71), (13, -67), (16, -74), (19, -67), (25, -70), (21, -62), (15, -61)), 'e02f2f', fine=1.0)
    w.add(t.poly((22, -62), (34, -69), (25, -58)), 'ffd447', fine=1.0)
    w.add(t.poly((23, -58), (32, -56), (22, -53)), 'ffc030', fine=1.0)
    w.add(t.ell(20, -48, 3, 4.6), 'e02f2f', fine=1.0)
    w.dot(t.ell(18.5, -59.5, 1.3, 1.5), '1a1a2a')


def thorns(w: Win, x: float, y: float, rx: float, ry: float, width: float = 4.2, seed: int = 2) -> None:
    """A crown twisted out of thorn branches, lying down; (x, y) is its middle."""
    r = np.random.default_rng(seed)
    ring = lambda a, k=1.0, d=0.0: (x + rx * k * math.cos(a), y + ry * k * math.sin(a) + d)
    n = 15
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        bx, by = ring(a)
        lean = r.uniform(-0.7, 0.7)
        ca, sa = math.cos(a + lean), math.sin(a + lean) * 0.8 - 0.35
        ln = width * 2.1
        w.add(poly([(bx - sa * width * 0.42, by + ca * width * 0.42), (bx + sa * width * 0.42, by - ca * width * 0.42), (bx + ca * ln, by + sa * ln)]), 'a8743c', fine=0.8)
    cut = ((np.arctan2((Y + 0.5 - y) / ry, (X + 0.5 - x) / rx) / math.pi + 1) * 9).astype(int)
    for ph, col, in ((0, ['7a4c2a', '8a5a34']), (math.pi, ['9a6a3a', 'aa7a46'])):
        pts = [ring(2 * math.pi * k / 48, 1 + 0.07 * math.sin(2 * math.pi * k / 48 * 6 + ph), 1.3 * math.sin(2 * math.pi * k / 48 * 6 + ph)) for k in range(49)]
        w.add(stroke(width, *pts), col, cut, fine=0.9)


def robe_cloth(w: Win, x: float, y: float, s: float = 1, cols=('7a2f9a', '8c3fae', '6a2488')) -> None:
    """A folded robe; (x, y) is the middle of its foot."""
    t = At(x, y, s)
    w.add(t.blob((-33, 0), (-35, -11), (-22, -18), (4, -20), (28, -16), (35, -8), (32, 0)), list(cols), np.floor((X - x + (Y - y) * 0.9 + 200) / (11 * s)), fine=line_for(s))
    w.add(t.stroke(2.6, (-33, -3), (-10, -5), (12, -4), (32, -3)), 'f7c04a', fine=1.0)


def kneeling(w: Win, x: float, y: float, who: str, s: float = 0.9, k: int = 1, mood: str = 'open', hands=((14, 6), (24, 14)), look: float = 3) -> None:
    """Someone on their knees, turned to the right (k = 1) or left; (x, y) is the head. Hands are
    from the head, before scaling and mirroring. The ground is 74 below the head."""
    p = CAST[who]
    t = At(x, y, s, k)
    fine = line_for(s)
    w.add(t.blob((-8, 18), (0, 17), (8, 18), (15, 25), (16, 46), (20, 62), (23, 74), (-14, 75), (-42, 74), (-42, 65), (-24, 58), (-16, 44), (-15, 25)), p['robe'], t.across(13), fine=fine)
    if isinstance(p.get('sash'), str):
        w.add(t.poly((-17, 47), (16.4, 47), (17.6, 53), (-19, 53)), p['sash'], fine=fine and 1.0)
    head(w, x, y, who, mood, s, look * k)
    for sx, hand in zip((-10, 11), hands):
        arm(w, t, p, sx, hand, 1, fine)


def marble(w: Win, x: float, top: float, base: float, wide: float = 12, cols=('f4ece0', 'e2d6c6', 'fffaf0')) -> None:
    """A plain Roman column."""
    h = wide / 2
    w.add(poly([(x - h, top + 5), (x + h, top + 5), (x + h, base - 5), (x - h, base - 5)]), list(cols), np.floor((X - x + 300) / (wide / 3)), fine=True)
    for a, b in ((top, top + 6), (base - 6, base)):
        w.add(poly([(x - h * 1.5, a), (x + h * 1.5, a), (x + h * 1.5, b), (x - h * 1.5, b)]), cols[1], fine=True)


def seat(w: Win, x: float, y: float, s: float = 1, cols=('e8dccb', 'd6c8b4'), cushion: str = '8a2a4a') -> None:
    """A Roman judge's stone seat on a step; (x, y) is the middle of its foot."""
    t = At(x, y, s)
    w.add(t.poly((-22, -8), (-22, -72), (22, -72), (22, -8)), list(cols), t.down(16), fine=line_for(s))
    w.add(t.blob((-22, -70), (-14, -82), (0, -86), (14, -82), (22, -70)), cols[0], fine=line_for(s))
    w.add(t.poly((-16, -34), (16, -34), (16, -66), (-16, -66)), cushion, fine=line_for(s))
    for k in (-1, 1):
        w.add(t.poly((k * 17, -8), (k * 28, -8), (k * 28, -38), (k * 17, -38)), cols[1], fine=line_for(s))
    w.add(t.poly((-34, 0), (34, 0), (34, -9), (-34, -9)), list(cols), t.across(17), fine=line_for(s))


def strips(w: Win, x: float, y: float, s: float = 1) -> None:
    """Strips of linen lying flat and empty; (x, y) is their middle."""
    t = At(x, y, s)
    for pts, col in ((((-28, 2), (-20, -7), (-10, -1), (0, -8), (11, -2), (20, -8), (28, -2)), 'dcd8ea'), (((-31, -2), (-24, 6), (-14, 2), (-5, 8), (6, 2), (17, 7), (27, 4)), 'fffaf0'), (((-12, -4), (-4, 3), (-9, 12), (-3, 20), (-8, 29)), 'f4f0fa')):
        w.add(t.stroke(7.4, *pts), [col, 'f4f0f8'], t.across(12), var=0.04, fine=1.0)


def roll(w: Win, x: float, y: float, s: float = 1, turn: float = 0, cols=('fff0cc', 'f0dcae'), tie: str = 'c23a3a') -> None:
    """A rolled-up scroll lying down; (x, y) is its middle."""
    t = At(x, y, s, 1, turn)
    w.add(t.poly((-13, -4.5), (13, -4.5), (13, 4.5), (-13, 4.5)), cols[0], fine=1.0)
    w.add(t.ell(13, 0, 3, 4.8), cols[1], fine=1.0)
    w.add(t.stroke(2.4, (-1, -4.4), (-1, 4.4)), tie, fine=0.8)


def pavement(w: Win, y: float, cols=('c8b8a8', 'b8a898', 'd8c8b8')) -> None:
    w.add(under((-4, y), (108, y)), list(cols), bricks(11, 26))


__all__ = [n for n, v in list(globals().items()) if callable(v) and getattr(v, '__module__', '') == __name__] + ['DUSK', 'COOL', 'ROCK']
