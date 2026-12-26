"""gen-004 Living Creatures, option B"""

import math

import numpy as np

from ..glass import *
from ..nature import *
from ..people import *

IDEA = "Under the sea: a great turtle swims up through the light among fish of every kind."
STATUS = 'option'  # not chosen; kept in case the user wants it


def scene() -> Win:
    w = Win((58, 14, 125))
    b = np.clip(Y // 38, 0, 3)
    v = rays(60, -30, 34, (62, 92, 122, 150))
    w.add(arch(), ['9fe0ea', '5cc0d8', '2b99bd', '1f7fa8', '185a96', '1a4a86'], v, pick=lambda c: c // 1000 + c % 2)
    # weed and coral
    for x, h, c in ((9, 44, '3f9b4a'), (20, 28, '5fb648'), (95, 48, '2f7f3f'), (84, 26, '5fb648')):
        w.add(blob((x - 4, 150), (x - 5, 150 - h * .4), (x - 2, 150 - h * .7), (x + 1, 150 - h), (x + 4, 150 - h * .65), (x + 2, 150 - h * .35), (x + 5, 150)), [c], Y // 14)
    w.add(under((-4, 143), (22, 139), (52, 142), (82, 138), (108, 143)), ['e8c67a', 'd8ae5c', 'f2d898'], shards(110, 6))
    for x, y in ((38, 137), (46, 131), (53, 138)):
        w.add(ell(x, y, 5.5, 6.5), 'f2706a')
    # turtle, seen from above, swimming up and to the right
    a = math.radians(24)
    T = lambda x, y: (50 + x * math.cos(a) - y * math.sin(a), 76 + x * math.sin(a) + y * math.cos(a))
    S = lambda *p: blob(*[T(*q) for q in p])
    skin = ['8fbf5a', 'a4cf6a']
    for s in (-1, 1):
        w.add(S((s * 14, -19), (s * 27, -26), (s * 39, -17), (s * 44, 2), (s * 35, -6), (s * 25, -10), (s * 16, -8)), skin, (X + Y) // 13)
        w.add(S((s * 12, 18), (s * 21, 22), (s * 26, 33), (s * 17, 32), (s * 8, 26)), skin)
    w.add(S((-7, -24), (-8, -36), (0, -43), (8, -36), (7, -24)), 'a4cf6a')
    w.add(S((0, -29), (13, -25), (22, -10), (21, 9), (11, 24), (0, 31), (-11, 24), (-21, 9), (-22, -10), (-13, -25)), ['c98d3a', 'b5772c'], rays(50, 76, 14))
    u = (X + .5 - 50) * math.cos(a) + (Y + .5 - 76) * math.sin(a)
    v = -(X + .5 - 50) * math.sin(a) + (Y + .5 - 76) * math.cos(a)
    mid = abs(u) < 8.5 - 3 * abs(((v + 7) % 14) / 7 - 1)
    plates = np.where(mid, 10 + (v + 35) // 14, 20 + 10 * (u > 0) + (v + 28) // 14).astype(int)
    w.add((u / 16) ** 2 + (v / 23) ** 2 <= 1, ['7a4a22', '9c6630', '8a5528'], plates)
    for s in (-1, 1):
        w.dot(ell(*T(s * 4.5, -36), 1.4, 1.4), '17121f')
    for x, y, c, s in ((88, 58, 'f7a823', -1), (16, 88, 'f25c54', 1), (80, 112, 'ffd447', -1), (62, 121, 'f25c54', -1), (22, 112, 'c58af0', 1), (36, 27, 'ffd447', 1)):
        w.add(ell(x, y, 7, 4.8) | poly([(x - s * 5, y), (x - s * 12, y - 5.5), (x - s * 12, y + 5.5)]), c, fine=True)
        w.dot(ell(x + s * 3.5, y - 1, 1.1, 1.1), '17121f')
    return w
