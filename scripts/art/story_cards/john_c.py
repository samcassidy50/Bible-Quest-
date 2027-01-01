"""Extra people and things for John's story cards jhn-027 to jhn-051 (John 6 to 9). Jesus is never here:
He is never drawn."""

from __future__ import annotations

import math

import numpy as np

from .glass import At, Win, X, Y, blob, bricks, ell, line_for, poly, rays, shards, stroke, under
from .people import BLACK, BROWN, CAST, GREY, arm, figure, head

CAST.update({
    # The crowds of John 6 to 8: none of them has long brown hair and a beard, so none can be taken for Jesus.
    'c-young-man': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, robe=['e07a3a', 'ec8c4c'], sash='5a3320'),
    'c-woman': dict(skin='c98757', shade='b97749', hair=BROWN, long=True, robe=['8a5ab0', '9a6ac0'], sash='f7d98a', hat='cloth', hatcol=['f0c8e0', 'e0b4d0'], band='8a5ab0'),
    'c-girl': dict(skin='b9774a', shade='a9683f', hair=BLACK, long=True, robe=['f0c040', 'f8d05a'], sash='c23a3a'),
    'c-old-man': dict(skin='b9774a', shade='a9683f', hair=GREY, beard=['dfdcd6', 'c9c4bd'], robe=['3f8a6a', '4f9a7a'], sash='f0dca8', hat='cloth', hatcol=['f0e4c8', 'e0d0ac'], band='2f6a50'),
    'c-grumbler': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, beard=BLACK, robe=['3a6a8c', '4a7a9c'], sash='e8c878', hat='cloth', hatcol=['e8c878', 'd8b460'], band='2a4a6a'),
    # John 8:34-36, someone set free.
    'freed': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, robe=['b04a2c', 'c05a38'], sash='f0dca8'),
    # John 8:1-11, the woman nobody condemned.
    'c-accused': dict(skin='c98757', shade='b97749', hair=['5a3320', '6b3f26'], long=True, robe=['4a9ab0', '5aaac0'], sash='f0dca8', hat='cloth', hatcol=['d0eaf0', 'b8dae4'], band='2f7a90'),
    # John 9, the parents of the man born blind.
    'c-father': dict(skin='9a5f3a', shade='8a5230', hair=GREY, beard=GREY, robe=['6a7a3a', '7a8a48'], sash='5a3320', hat='cloth', hatcol=['d8c890', 'c8b67c'], band='5a6a2a'),
    'c-mother': dict(skin='b9774a', shade='a9683f', hair=GREY, long=True, robe=['a84a5a', 'b85a6a'], sash='f0dca8', hat='cloth', hatcol=['f4dcc8', 'e4c8b0'], band='8a3444'),
})

TEMPLE = ('f0e6d0', 'e4d8be', 'f7efdc')


def beam(w: Win, a, b, c, d, cols=('fffdf0', 'ffe98a', 'fff3c0')) -> None:
    """Light falling slantwise: a and b are its top corners, c and d its foot (same side first)."""
    s = math.dist(a, b) / max(math.dist(c, d), 1)
    ox, oy = ((a[0] + b[0]) - s * (c[0] + d[0])) / 2 / (1 - s), ((a[1] + b[1]) - s * (c[1] + d[1])) / 2 / (1 - s)
    n = round(44 * math.dist(((c[0] + d[0]) / 2, (c[1] + d[1]) / 2), (ox, oy)) / max(math.dist(c, d), 1))
    w.add(poly([a, b, d, c]), list(cols), rays(ox, oy, max(n, 20)), pick=lambda c: c)


def loaf(w: Win, x: float, y: float, r: float = 8, cols=('e0a050', 'eab468'), mould: bool = False) -> None:
    """A round barley loaf seen from the side; (x, y) is its middle."""
    t = At(x, y, r / 10)
    w.add(t.blob((-10, 2), (-8, -4), (0, -7), (8, -4), (10, 2), (7, 5.5), (0, 6), (-7, 5.5)), list(cols), t.across(9) if r > 11 else None, fine=1.0 if r < 12 else True)
    for k in (-4, 0, 4):
        w.dot(t.stroke(1.1, (k - 1.4, 0.5), (k + 1.4, -4)), '9a5f28')
    if mould:
        for k, q, z in ((-5, 1, 2.3), (1, -3, 1.9), (5.5, 1, 2.2), (0, 3, 1.5)):
            w.dot(t.ell(k, q, z, z * 0.8), '5f8a6a')


def fish(w: Win, x: float, y: float, s: float = 1, face: int = 1, cols=('7fb0c8', '9ac4d8')) -> None:
    t = At(x, y, s, face)
    w.add(t.poly((-8, 0), (-17, -6), (-15, 0), (-17, 6)), cols[0], fine=1.0)
    w.add(t.blob((-11, 0), (-3, -5.5), (6, -5), (13, 0), (6, 5), (-3, 5.5)), cols[1], fine=1.0)
    w.dot(t.stroke(0.9, (5, -3.6), (3.6, 0), (5, 3.6)), '4a7a94')
    w.dot(t.ell(8.6, -1, 1.1, 1.1), '17121f')


def throng(w: Win, spots, s: float = 1, seed: int = 5) -> None:
    """Far-off people, as little marks: (x, y) is where each one sits."""
    r = np.random.default_rng(seed)
    robes = ['c23a3a', '2b6fc2', 'e8a030', '8a5ab0', 'f0e4c8', '2fa08c', 'd8752a']
    for x, y in spots:
        c = robes[r.integers(len(robes))]
        w.dot(blob((x - 2.6 * s, y), (x - 1.6 * s, y - 4 * s), (x + 1.6 * s, y - 4 * s), (x + 2.6 * s, y)), c)
        w.dot(ell(x, y - 5.4 * s, 1.6 * s, 1.8 * s), '8a5230')


def boat(w: Win, x: float, y: float, s: float = 1, face: int = 1, mast: bool = True) -> None:
    """A fishing boat; (x, y) is the middle of its keel. Draw whoever is in it first."""
    t = At(x, y, s, face)
    w.add(t.blob((-40, -20), (-28, -15), (0, -12), (28, -15), (42, -24), (36, -6), (22, 3), (-20, 3), (-34, -5)), ['9a5a2c', 'b06c36', '8a4e26'], t.down(6) * 50 + np.floor(t.across(1) / 20 + t.down(6) * 0.4), fine=line_for(s))


def temple(w: Win, floor: float = 118, cols=TEMPLE, xs=(8, 96), tiles=('c8b088', 'b89c74', 'd8c49c'), wide: float = 12) -> None:
    """A court with pale stone columns."""
    w.add(under((-4, floor), (108, floor)), list(tiles), rays(52, floor - 40, 30, (54, 66)))
    for x in xs:
        h = wide / 2
        w.add(poly([(x - h, 30), (x + h, 30), (x + h, floor), (x - h, floor)]), list(cols), Y // 17)
        for a, b in ((24, 32), (floor - 4, floor + 4)):
            w.add(poly([(x - h - 3, a), (x + h + 3, a), (x + h + 3, b), (x - h - 3, b)]), cols[1], fine=True)


def rock(w: Win, x: float, y: float, r: float = 6, cols=('8e8a9a', 'a4a0b0', '7c788a')) -> None:
    """A stone lying on the ground; (x, y) is its foot."""
    t = At(x, y, r / 10)
    w.add(t.blob((-10, 0), (-10, -7), (-4, -13), (4, -12), (10, -7), (9, 0)), list(cols), shards(210, 5) if r > 8 else None, fine=1.0 if r < 9 else True)


def kneel(w: Win, x: float, y: float, who: str, s: float = 0.7, mood: str = 'smile', arms=((-5, 46), (5, 46)), look: float = 0, shut: bool = False, hat: bool = True) -> None:
    """Someone on their knees, seen from in front: (x, y) is the head's middle; the knees are 76 below."""
    p, t, fine = CAST[who], At(x, y, s), line_for(s)
    w.add(t.blob((-16, 52), (16, 52), (29, 66), (30, 77), (0, 79), (-30, 77), (-29, 66)), p['robe'], t.across(20), fine=fine)
    figure(w, x, y, who, s, mood, 62, arms=arms, look=look, shut=shut, hat=hat)


def walker(w: Win, x: float, y: float, who: str, s: float = 0.6, tall: float = 84) -> None:
    """Someone walking away, seen from behind, with arms and feet; (x, y) is the head's middle."""
    p, t, fine = CAST[who], At(x, y, s), line_for(s)
    for k in (-8, 8):
        w.add(t.ell(k, tall + 3, 6, 4), p['skin'], fine=1.0)
    cols = p.get('cloak') or p['robe']
    w.add(t.blob((-7, 14), (0, 13), (7, 14), (16, 24), (18, 45), (19, tall), (-19, tall), (-18, 45), (-16, 24)), cols, t.across(13), fine=fine)
    if p.get('sash'):
        w.add(t.stroke(5, (-17, 49), (17, 49)), p['sash'], fine=1.0)
    for k in (-1, 1):
        w.add(t.ell(k * 20, 53, 4, 4), p['skin'], fine=1.0)
        w.add(t.stroke(8.5, (k * 13, 26), (k * 19, 38), (k * 20, 48)), cols[-1], fine=fine)
    if p.get('hatcol') or p.get('long'):
        w.add(t.blob((-14, -4), (-9, -17), (0, -20), (9, -17), (14, -4), (16, 24), (0, 27), (-16, 24)), p.get('hatcol') or p['hair'], t.across(10), fine=fine)
    else:
        w.add(t.blob((-13, -4), (-9, -17), (0, -20), (9, -17), (13, -4), (10, 11), (0, 14), (-10, 11)), p['hair'], t.across(10), fine=fine)


def hand_in(w: Win, x0: float, y0: float, x1: float, y1: float, skin: str, sleeve, wide: float = 13) -> None:
    """A big arm from the edge of the window at (x0, y0), reaching with an open hand to (x1, y1)."""
    d = math.hypot(x1 - x0, y1 - y0)
    t = At(x1, y1, wide / 13, 1, math.degrees(math.atan2(y1 - y0, x1 - x0)))
    k = d * 13 / wide
    flip = -1 if x1 < x0 else 1
    for q, ln in ((-5.5, -1), (-1.8, 1.5), (1.9, 1), (5.4, -2)):
        w.add(t.stroke(3.9, (-9, q * 0.8), (ln, q)), skin, var=0.02, fine=1.0)
    w.add(t.stroke(4, (-13, -flip * 4), (-7, -flip * 10)), skin, var=0.02, fine=1.0)
    w.add(t.blob((-26, -4.5), (-14, -6), (-7, -7), (-5, 0), (-7, 7), (-14, 6), (-26, 4.5)), skin, var=0.02, fine=1.0)
    w.add(t.poly((-k, -11), (-20, -8.5), (-20, 8.5), (-k, 11)), list(sleeve), t.across(15))


def chain(w: Win, pts, k: int = 1, col: str = '7c8296') -> None:
    """Iron links lying at the points, every other one turned."""
    for i, (x, y) in enumerate(pts):
        q = pts[i + 1] if i + 1 < len(pts) else pts[i]
        o = pts[i - 1] if i else pts[i]
        t = At(x, y, 1, 1, math.degrees(math.atan2(q[1] - o[1], q[0] - o[0])))
        w.add(t.ell(0, 0, 5.4, 3.6), col, fine=1.0)
        w.dot(t.ell(0, 0, 2.6, 1.2), '1b1730')


def bust(w: Win, x: float, y: float, who: str, s: float = 1.5, mood: str = 'smile', look: float = 0, shut: bool = False, hat: bool = True) -> None:
    """Head and shoulders, close to."""
    w.add(At(x, y, s).blob((-7, 15), (7, 15), (20, 20), (28, 32), (31, 80), (-31, 80), (-28, 32), (-20, 20)), CAST[who]['robe'], At(x, y, s).across(14))
    head(w, x, y, who, mood, s, look, shut, hat)


def wide_eyes(w: Win, x: float, y: float, s: float = 1, gap: float = 4.8, look: float = 0) -> None:
    """Big bright eyes, painted over a head's own: (x, y) is the head's middle."""
    for k in (-1, 1):
        t = At(x + k * gap * s, y - 1.6 * s, s)
        w.dot(t.ell(0, 0, 3.15, 3.25), '2a1a16')
        w.dot(t.ell(0, 0, 2.55, 2.65), 'fffdf6')
        w.dot(t.ell(look, -0.1, 1.9, 2.1), '5a3418')
        w.dot(t.ell(look, -0.2, 1.05, 1.2), '17121f')
        w.dot(t.ell(look - 0.7, -1.1, 0.75, 0.75), 'ffffff')


def patches(w: Win, x: float, y: float, s: float, spots=((9, 68), (-9, 77), (-8, 34))) -> None:
    """The mended robe of the man born blind, who used to beg: no one else wears patches, so nobody
    takes him for someone else. (x, y) and s are the figure's."""
    t = At(x, y, s)
    for k, (a, b) in enumerate(spots):
        w.add(t.poly((a - 5, b - 5), (a + 5, b - 4.4), (a + 5.4, b + 5), (a - 4.6, b + 5.4)), ['4a7a8c', 'b8503c', 'c8963c'][k % 3], var=.03, fine=1.0)


def footprint(w: Win, x: float, y: float, s: float = 1, k: int = 1, col: str = 'a8804c') -> None:
    """A bare foot's mark, going up the window."""
    t = At(x, y, s, k)
    w.dot(t.ell(0, 0, 3.4, 5.4) & ~t.ell(-5, 1.5, 3, 2), col)
    for q in (-2.6, -0.8, 1, 2.6):
        w.dot(t.ell(q, -7.2 + abs(q) * 0.3, 0.9, 1.1), col)


__all__ = ['footprint', 'patches', 'bust', 'wide_eyes', 'chain', 'CAST', 'TEMPLE', 'beam', 'loaf', 'fish', 'throng', 'boat', 'temple', 'rock', 'kneel', 'walker', 'hand_in', 'arm', 'bricks', 'shards', 'stroke']
