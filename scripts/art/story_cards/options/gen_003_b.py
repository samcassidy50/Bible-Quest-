"""gen-003 Sun, Moon and Stars, option B"""

import math

import numpy as np

from ..glass import *
from ..nature import *
from ..people import *

IDEA = "A round of the year: sun, moon and stars in the middle, the four seasons round them."
STATUS = 'option'  # not chosen; kept in case the user wants it


def scene() -> Win:
    w = Win((52, 72, 92))
    cx, cy = 52, 72
    q = (X >= cx) + 2 * (Y >= cy)
    seasons = (['f4b6cf', 'f7cbdc', 'ec9fc0'], ['8fcf4c', 'a8d957', '6fb944'], ['cfe6f4', 'b4d3ea', 'e4f2fa'], ['f0913a', 'e2742c', 'f7b04a'])
    v = shards(80, 19)
    for i, cols in enumerate(seasons):
        w.add(arch() & (q == i), cols, v)
    # blossom, green leaf, snowflake, autumn leaf
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2
        w.add(ell(27 + 6 * math.cos(a), 27 + 6 * math.sin(a), 4.6, 4.6), 'fff0f6', fine=True)
    w.add(ell(27, 27, 3, 3), 'ffd447', fine=True)
    leaf(w, 71, 36, 16, -18, '2f7f3f')
    w.dot((abs(X + .5 - 71 + (Y + .5 - 36) * 16 / 18) < .8) & (Y > 21) & (Y < 33), 'a8d957')
    for k in range(3):
        a = k * math.pi / 3 + math.pi / 2
        c, s = math.cos(a), math.sin(a)
        for t in (-1, 1):
            w.dot((abs((X + .5 - 19) * s - (Y + .5 - 128) * c) < 1.1) & (np.hypot(X + .5 - 19, Y + .5 - 128) < 11), '3a6fb0')
            w.dot(ell(19 + t * 8 * c, 128 + t * 8 * s, 2.4, 2.4), '3a6fb0')
    pts = [(0, -13), (3, -6), (10, -8), (7, -1), (12, 4), (4, 5), (0, 8), (-4, 5), (-12, 4), (-7, -1), (-10, -8), (-3, -6)]
    w.add(poly([(86 + x * .97 + y * .26, 129 + y * .97 - x * .26) for x, y in pts]), ['b03a24'], fine=True)
    for x, y in ((-3, 13), (-9, -1), (8, -3), (2, -9)):
        for t in np.linspace(0, 1, 14):
            w.dot((X == int(87 + x * t)) & (Y == int(130 + y * t)), '6b1f1a' if (x, y) == (-3, 13) else 'f0913a')
    # the medallion
    w.add(ell(cx, cy, 42, 42), ['f7c04a', 'e0a030'], rays(cx, cy, 24), pick=lambda c: c)
    w.add(ell(cx, cy, 37, 37), ['1f2468', '2b2f86', '27307a', '35308a'], rays(cx, cy, 14, (25,), .03))
    w.add(ell(cx - 3, cy, 30, 30) & ~ell(cx + 7, cy, 25.5, 25.5), ['f4f1dc', 'dfe3ee', 'cdd3e6'], Y // 13)
    w.add(star(cx + 9, cy, 20, 12, .64), ['f58a1f', 'f7a823'], rays(cx + 9, cy, 12, (), 1 / 24), fine=True)
    w.add(ell(cx + 9, cy, 11.5, 11.5), ['ffe04d', 'ffd02e'], rays(cx + 9, cy, 4))
    for x, y in ((62, 43), (78, 53), (78, 91), (62, 101)):
        w.add(star(x + .5, y + .5, 5), 'fff0a0', fine=True)
    return w
