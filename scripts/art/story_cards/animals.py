"""Animals that come back on many story cards. (x, y) is the ground under the animal, `s` its size
and `face` the way it looks (1 right, -1 left)."""

from __future__ import annotations

import math

from .glass import At, Win, X, Y, line_for, rays, shards

INK = '17121f'


def _eye(w: Win, t: At, x: float, y: float, r: float = 1.3) -> None:
    w.dot(t.ell(x, y, r, r * 1.15), INK)
    w.dot(t.ell(x - r * 0.3, y - r * 0.4, r * 0.4, r * 0.4), 'ffffff')


def sheep(w: Win, x: float, y: float, s: float = 0.6, face: int = 1, wool=('fff8ea', 'f0e4cf', 'ffffff'), skin: str = '5b4636') -> None:
    t = At(x, y, s, face)
    for lx in (-11, -5, 6, 12):
        w.add(t.poly((lx - 2, -12), (lx + 2, -12), (lx + 2, 0), (lx - 2, 0)), skin, fine=1.0)
    w.add(t.ell(0, -20, 17, 10.5) | t.ell(-11, -23, 7, 7) | t.ell(0, -28, 9, 6) | t.ell(11, -24, 7, 7), list(wool), shards(int(130 / max(s, 0.3)), 5), fine=line_for(s))
    w.add(t.blob((14, -34), (22, -36), (29, -29), (27, -22), (19, -21), (14, -26)), skin, fine=1.0)
    w.add(t.blob((15, -34), (9, -33), (9, -29), (15, -30)), '8a6b52', fine=1.0)
    _eye(w, t, 22, -30)


def goat(w: Win, x: float, y: float, s: float = 0.6, face: int = 1, cols=('8a5a3a', '9c6a46')) -> None:
    t = At(x, y, s, face)
    for lx in (-11, -6, 7, 12):
        w.add(t.poly((lx - 1.8, -14), (lx + 1.8, -14), (lx + 1.8, 0), (lx - 1.8, 0)), cols[0], fine=1.0)
    w.add(t.blob((-16, -26), (-8, -31), (8, -30), (16, -36), (18, -22), (13, -12), (-13, -12)), list(cols), t.across(11), fine=line_for(s))
    w.add(t.stroke(2.6, (20, -41), (17, -48), (10, -50)), 'e8dcc0', fine=1.0)
    w.add(t.blob((14, -38), (21, -43), (31, -35), (29, -30), (20, -29), (15, -30)), cols[1], fine=1.0)
    w.add(t.poly((25, -30), (29, -30), (26, -23)), 'f0e4cf', fine=1.0)
    _eye(w, t, 23, -37)


def cow(w: Win, x: float, y: float, s: float = 0.6, face: int = 1, cols=('b8683a', 'c87a48', 'a85a30'), thin: bool = False) -> None:
    """thin: the ugly, bony cows of Pharaoh's dream."""
    t = At(x, y, s, face)
    legs = ((-17, 0), (-11, 1), (11, 0), (17, 1))
    for lx, _ in legs:
        d = 1.7 if thin else 2.8
        w.add(t.poly((lx - d, -16), (lx + d, -16), (lx + d, 0), (lx - d, 0)), cols[0], fine=1.0)
    w.add(t.stroke(1.8, (-22, -34), (-28, -28), (-27, -15)), cols[0], fine=1.0)
    if thin:
        w.add(t.blob((-23, -36), (-14, -34), (0, -31), (14, -36), (23, -38), (22, -24), (12, -17), (0, -22), (-13, -16), (-22, -23)), list(cols), t.across(9), fine=line_for(s))
        for rx in (-7, -2, 3, 8):
            w.dot(t.stroke(1.1, (rx, -30), (rx + 1.5, -26), (rx, -22)), '3a2a24')
    else:
        w.add(t.blob((-24, -32), (-14, -39), (8, -38), (24, -40), (26, -24), (18, -12), (-4, -10), (-20, -13)), list(cols), t.across(14), fine=line_for(s))
    for k in (-1, 1):
        w.add(t.stroke(2.4, (31 + k * 4, -47), (31 + k * 8, -51), (31 + k * 8, -56)), 'f0e4cf', fine=1.0)
        w.add(t.ell(31 + k * 10, -43, 4, 2.6), cols[0], fine=1.0)
    w.add(t.blob((24, -46), (31, -49), (38, -46), (37, -34), (31, -29), (25, -34)), cols[1], fine=line_for(s))
    w.add(t.ell(31, -32, 5.6, 4.4), 'e8b8a0' if not thin else 'b89a88', fine=1.0)
    for k in (-1, 1):
        _eye(w, t, 31 + k * 3.6, -41)
        w.dot(t.ell(31 + k * 2, -32, 0.8, 1), '5a2a20')


def donkey(w: Win, x: float, y: float, s: float = 0.6, face: int = 1, load=None, cols=('8a8078', '9a9088', '7a7068')) -> None:
    """load: colours of the sacks on its back."""
    t = At(x, y, s, face)
    for lx in (-15, -9, 9, 15):
        w.add(t.poly((lx - 2.2, -18), (lx + 2.2, -18), (lx + 2.2, 0), (lx - 2.2, 0)), cols[2], fine=1.0)
    w.add(t.stroke(2, (-20, -32), (-25, -24), (-24, -14)), cols[2], fine=1.0)
    for ex in (24, 30):
        w.add(t.blob((ex, -50), (ex - 5, -62), (ex - 1, -66), (ex + 3, -52)), cols[1], fine=1.0)
    w.add(t.blob((-22, -30), (-12, -36), (6, -34), (16, -44), (23, -52), (32, -50), (27, -36), (20, -22), (12, -14), (-14, -14), (-21, -20)), list(cols[:2]), t.across(14), fine=line_for(s))
    w.add(t.blob((20, -51), (29, -54), (42, -40), (41, -33), (34, -33), (22, -42)), cols[1], fine=line_for(s))
    w.add(t.ell(39, -37, 4.4, 4.4), 'd8cec0', fine=1.0)
    _eye(w, t, 28.5, -47)
    if load:
        w.add(t.blob((-13, -38), (-6, -50), (6, -48), (11, -36), (8, -22), (-10, -22)), list(load), t.across(10), fine=1.0)
        w.add(t.stroke(2, (-12, -33), (0, -31), (11, -33)), '5a3a24', fine=1.0)


def camel(w: Win, x: float, y: float, s: float = 0.6, face: int = 1, load=None, cols=('d8a058', 'e4b068', 'c89048')) -> None:
    t = At(x, y, s, face)
    for lx in (-16, -10, 10, 16):
        w.add(t.poly((lx - 2, -26), (lx + 2, -26), (lx + 1.8, 0), (lx - 1.8, 0)), cols[2], fine=1.0)
    w.add(t.stroke(1.8, (-21, -38), (-26, -30), (-25, -22)), cols[2], fine=1.0)
    w.add(t.blob((-22, -40), (-12, -48), (0, -62), (10, -48), (18, -42), (25, -44), (29, -60), (36, -60), (36, -46), (30, -30), (18, -22), (-16, -22), (-23, -30)), list(cols), t.across(13), fine=line_for(s))
    w.add(t.blob((27, -62), (31, -70), (40, -69), (49, -62), (46, -57), (36, -57)), cols[1], fine=line_for(s))
    w.add(t.blob((29, -69), (27, -74), (32, -73), (33, -69)), cols[2], fine=1.0)
    _eye(w, t, 37, -65)
    if load:
        w.add(t.blob((-13, -44), (-7, -58), (0, -65), (7, -58), (13, -44), (10, -30), (-10, -30)), list(load), t.down(8), pick=lambda c: c, fine=1.0)


def horse(w: Win, x: float, y: float, s: float = 0.6, face: int = 1, cols=('f4efe6', 'e4dccf', 'ffffff'), mane: str = '8a5a34') -> None:
    t = At(x, y, s, face)
    fine = line_for(s)
    for k in (-15, -8, 11, 18):
        w.add(t.poly((k - 3, -20), (k + 3, -20), (k + 2.4, 0), (k - 2.4, 0)), cols[1], fine=1.0)
    w.add(t.stroke(5, (-20, -34), (-28, -28), (-27, -14)), mane, fine=1.0)
    w.add(t.blob((-22, -34), (-10, -40), (10, -38), (21, -34), (22, -22), (10, -16), (-12, -16), (-22, -22)), list(cols), t.across(12), fine=fine)
    w.add(t.blob((8, -34), (16, -54), (22, -62), (29, -58), (28, -48), (23, -30), (16, -24)), cols[0], fine=fine)
    w.add(t.stroke(5, (20, -64), (13, -54), (7, -38)), mane, fine=1.0)
    w.add(t.blob((20, -64), (27, -65), (36, -56), (41, -48), (38, -43), (31, -46), (23, -51)), cols[2], fine=fine)
    w.add(t.poly((21, -63), (22, -71), (27, -64)), cols[1], fine=1.0)
    w.dot(t.stroke(1.4, (31, -60), (32, -46)), 'c23a3a')
    _eye(w, t, 28, -58)


def lion(w: Win, x: float, y: float, s: float = 0.6, face: int = 1, mane: bool = True) -> None:
    """A lion, or a lioness without the mane."""
    t = At(x, y, s, face)
    fine = s < 0.8
    w.add(t.stroke(2.4, (-20, -26), (-30, -30), (-32, -42)), 'd4923a', fine=1.0)
    w.add(t.ell(-32, -44, 4, 4.5), 'a8501f', fine=1.0)
    for lx in (-15, -8, 8, 15):
        w.add(t.poly((lx - 3, -14), (lx + 3, -14), (lx + 3, 0), (lx - 3, 0)), 'd4923a', fine=1.0)
    w.add(t.blob((-23, -28), (-8, -34), (14, -34), (22, -20), (14, -10), (-16, -10)), ['e0a040', 'eab050'], t.across(14), fine=fine)
    out = [(20 + (16 if k % 2 else 13) * math.cos(k * math.pi / 11), -34 + (16 if k % 2 else 13) * math.sin(k * math.pi / 11)) for k in range(22)]
    cx, cy = t.p(20, -34)
    if mane:
        w.add(t.blob(*out), ['a8501f', 'c4662a'], rays(cx, cy, 11), fine=fine)
    else:
        for k in (-1, 1):
            w.add(t.ell(20 + k * 7, -42, 3.6, 3.8), 'e0a040', fine=1.0)
    w.add(t.ell(20, -34, 9, 9.5), 'f0b650', var=0.02, fine=1.0)
    for k in (-1, 1):
        _eye(w, t, 20 + k * 3.6, -36)
        w.dot(t.stroke(0.9, (20, -30.4), (20 + k * 1.4, -29.2), (20 + k * 3, -30)), '5a2a1c')
    w.dot(t.poly((18, -33.6), (22, -33.6), (20, -31)), '5a2a1c')


def elephant(w: Win, x: float, y: float, s: float = 0.6, face: int = 1) -> None:
    t = At(x, y, s, face)
    cols = ['8a94a8', '9aa4b8', '7c869a']
    for lx in (-17, -7, 7, 16):
        w.add(t.poly((lx - 4.5, -18), (lx + 4.5, -18), (lx + 4.5, 0), (lx - 4.5, 0)), cols[2], fine=1.0)
    w.add(t.blob((-26, -30), (-18, -48), (4, -52), (20, -46), (24, -26), (18, -13), (-20, -13)), cols, t.across(16), fine=line_for(s))
    w.add(t.stroke(6.5, (36, -36), (42, -24), (40, -10), (46, -6)), cols[1], fine=1.0)
    w.add(t.ell(28, -42, 13, 13), cols[0], fine=line_for(s))
    w.add(t.blob((22, -53), (10, -52), (8, -36), (16, -28), (23, -36)), 'b0b8c8', fine=1.0)
    w.add(t.stroke(2.4, (35, -34), (40, -31), (44, -34)), 'fff6e0', fine=1.0)
    _eye(w, t, 32, -44)


def giraffe(w: Win, x: float, y: float, s: float = 0.6, face: int = 1) -> None:
    t = At(x, y, s, face)
    skin = ['f0b84a', 'e8a838']
    for lx in (-12, -7, 7, 12):
        w.add(t.poly((lx - 1.9, -28), (lx + 1.9, -28), (lx + 1.7, 0), (lx - 1.7, 0)), skin[1], fine=1.0)
    w.add(t.blob((-17, -40), (-6, -45), (8, -50), (17, -86), (24, -88), (22, -50), (16, -30), (-14, -26)), skin, t.across(12), fine=line_for(s))
    w.add(t.blob((16, -86), (18, -95), (26, -95), (36, -87), (33, -82), (22, -82)), skin[0], fine=1.0)
    for hx in (19, 24):
        w.add(t.stroke(1.6, (hx, -94), (hx, -101)), '8a4a1e', fine=1.0)
    for sx, sy, r in ((-9, -37, 3.2), (0, -40, 3), (8, -40, 3.2), (-2, -31, 2.8), (9, -32, 2.8), (15, -52, 2.8), (17, -62, 2.6), (19, -72, 2.4), (20, -80, 2)):
        w.dot(t.ell(sx, sy, r, r * 0.9), 'a85a22')
    _eye(w, t, 25, -90)


def bird(w: Win, x: float, y: float, s: float = 0.5, face: int = 1, cols=('ffffff', 'e6eef8', 'd3e0f0'), beak: str = 'f58a1f', turn: float = 0) -> None:
    """Flying, wings up: a white dove unless told otherwise. (x, y) is its middle."""
    t = At(x, y, s, face, turn)
    fine = s < 0.8
    w.add(t.blob((6, -4), (6, -16), (14, -27), (17, -14), (14, -2)), cols[2], fine=fine)
    w.add(t.blob((-14, 0), (-30, -5), (-28, 3), (-31, 9), (-15, 7)), cols[1], fine=fine)
    w.add(t.blob((-17, 4), (-6, -4), (10, -7), (18, -12), (25, -9), (24, -1), (14, 8), (-4, 11)), cols[0], fine=fine)
    w.add(t.blob((11, -3), (2, -9), (-9, -26), (-18, -28), (-15, -13), (-6, 4), (5, 4)), list(cols), t.down(9), fine=fine)
    w.add(t.poly((23, -9), (32, -4), (23, -2)), beak, fine=1.0)
    _eye(w, t, 20, -7, 1.5)


RAVEN = ('2a2a3c', '3a3a52', '24243a')


__all__ = ['sheep', 'goat', 'cow', 'donkey', 'camel', 'horse', 'lion', 'elephant', 'giraffe', 'bird', 'RAVEN', 'X', 'Y']
