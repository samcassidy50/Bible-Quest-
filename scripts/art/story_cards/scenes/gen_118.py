"""gen-118 Joseph’s Dreams"""

import math

import numpy as np

from ..glass import *
from ..people import *

IDEA = 'Joseph in his robe of many colours; sun, moon, eleven stars and the bundles of grain bow to him.'
STATUS = 'draft'  # 'approved' once the user has said yes to this window


def scene() -> Win:
    w = Win((52, 40, 96))
    cx, cy = 52, 62
    w.add(arch(), ['1f2468', '2b2f86', '3a2f86', '24409a'], rays(cx, 62, 18, (34, 52)))
    # Sun, moon and eleven stars.
    w.add(star(17, 58, 12.5, 10, .67), 'f58a1f', fine=True)
    w.add(ell(17, 58, 7, 7), 'ffe04d', fine=True)
    w.add(ell(87, 58, 10, 10) & ~ell(82.5, 54.5, 8.5, 8.5), 'f4f1dc')
    for i in range(11):
        a = math.pi*(1.09 + .82*i/10)
        w.add(star(cx + 37*math.cos(a), 54 + 40*math.sin(a), 5), 'fff0a0', fine=True)
    w.add(under((-4, 104), (26, 98), (52, 102), (78, 98), (108, 104)), ['c98d2f', 'dba53e', 'b87a26'], shards(44, 12))
    # Bundles of grain bowing towards him.
    for bx, base, h, s in ((13, 148, 40, 1), (91, 148, 40, -1)):
        q = lambda *p: [(bx + s*x*h/30, base + y*h/30) for x, y in p]
        w.add(blob(*q((-4, -13), (-6, -22), (0, -30), (9, -30), (17, -22), (18, -14), (11, -17), (5, -18), (4, -13))), ['ffd447', 'f7b733', 'ffe27a'], (X + Y*s + 200)//7)
        w.add(poly(q((-4, -12), (4, -12), (8, 0), (-8, 0))), ['e8a52c', 'f7b733'], X//6)
        w.add(poly(q((-5.5, -14.5), (5.5, -14.5), (5.5, -10), (-5.5, -10))), 'c8322e', fine=True)
    # The robe of many colours.
    robe = blob((41, 82), (52, 78), (63, 82), (67, 102), (74, 146), (52, 152), (30, 146), (37, 102))
    coat(w, robe)
    for s in (-1, 1):
        q = lambda *p: blob(*[(cx + s*x, y) for x, y in p])
        w.add(q((27, 97), (33, 90), (39, 89), (38, 97), (31, 104)), 'c98757', var=.02)
        coat(w, q((9, 81), (16, 82), (23, 89), (32, 94), (32, 106), (22, 108), (12, 100)), start=4, along=np.hypot(X-cx-s*6, Y-80))
    head(w, cx, cy, 'joseph')
    return w
