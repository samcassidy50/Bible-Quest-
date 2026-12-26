"""gen-004 Living Creatures, option C"""

import math

import numpy as np

from ..glass import *
from ..nature import *
from ..people import *

IDEA = "The land comes alive: a great lion, with a hare, a lizard and a bird close by."
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 44, 105))
    w.add(arch(), ['ffe9a0', 'bfe9f5', 'fff3cf', '8fd3ec'], rays(52, 60, 22, (48,)), pick=lambda c: c % 1000 + c // 1000)
    w.add(under((-4, 92), (24, 84), (52, 88), (80, 83), (108, 91)), ['86c74a', '6db442', 'a3d656'], shards(60, 17))
    # bird
    w.add(poly([(40, 21), (28, 17), (29, 23), (26, 27), (38, 28)]), '1f58a6')
    w.add(blob((36, 22), (48, 18), (58, 14), (65, 17), (62, 24), (50, 29), (39, 28)), '3d8ad6')
    w.add(poly([(65, 16), (72, 18), (65, 21)]), 'f7a823', fine=True)
    w.add(blob((55, 19), (47, 18), (39, 9), (47, 8), (55, 12)), ['5aa6e4', '2b6fc2'], (X + Y) // 13)
    w.dot(ell(61.5, 17.5, 1.1, 1.1), '17121f')
    # lion
    cx, cy = 57, 64
    w.add(blob((37, 134), (36, 104), (44, 84), (70, 84), (79, 104), (80, 134)), ['e0a040', 'd4923a', 'eab050'], (X - 36) // 15)
    for x in (47, 68):
        w.add(ell(x, 132, 9, 6), 'f0bc60')
    out = [(cx + (31 if k % 2 else 26) * math.cos(k * math.pi / 14), cy + (31 if k % 2 else 26) * math.sin(k * math.pi / 14)) for k in range(28)]
    w.add(blob(*out), ['a8501f', 'c4662a', '8f431c'], rays(cx, cy, 14))
    for s in (-1, 1):
        w.add(ell(cx + s * 15, cy - 15, 5.5, 5.5), 'e0a040')
    w.add(ell(cx, cy, 18, 19), 'f0b650', var=.02)
    w.add(ell(cx, cy + 9, 9.5, 7.5), 'fbe3b0', var=.02, fine=True)
    w.dot(poly([(cx - 4, cy + 3), (cx + 4, cy + 3), (cx, cy + 7.5)]), '5a2a1c')
    w.dot((abs(X + .5 - cx) < 1) & (Y >= cy + 7) & (Y <= cy + 10), '5a2a1c')
    w.dot((Y == cy + 11) & (abs(X - cx) <= 3) | (Y == cy + 10) & (abs(abs(X - cx) - 4) < 1), '5a2a1c')
    for s in (-1, 1):
        w.dot(ell(cx + s * 8, cy - 4, 2.2, 2.6), '2a1a16')
        w.dot(ell(cx + s * 8 - .6, cy - 5, .8, .8), 'ffffff')
    w.add(under((-4, 126), (24, 133), (52, 136), (80, 131), (108, 126)), ['3f9b4a', '2f7f3f', '5fb648'], shards(110, 6))
    # hare
    for x, t in ((13, -2), (21, 2)):
        w.add(blob((x - 3, 101), (x - 3 + t, 86), (x + t, 80), (x + 3 + t, 86), (x + 3, 101)), 'c9b59a')
    w.add(ell(17, 124, 13, 15), ['b8a184', 'c9b59a'], X // 17)
    w.add(ell(17, 105, 10.5, 9.5), 'd8c6ac')
    for x in (13, 21):
        w.dot(ell(x, 104, 1.3, 1.6), '2a1a16')
    w.dot(poly([(15, 108), (19, 108), (17, 110.5)]), 'c8646a')
    # lizard, for "every creature that crawls"
    for x, y in ((78, 139), (90, 140)):
        w.add(ell(x, y, 3.4, 4), '2b99bd', fine=True)
    w.add(blob((70, 131), (76, 127), (84, 130), (93, 131), (100, 124), (97, 115), (103, 112), (107, 124), (100, 137), (86, 139), (74, 137)), ['2fa8b8', '46c0cc'], X // 12)
    w.dot(ell(76, 131, 1.2, 1.2), '17121f')
    return w
