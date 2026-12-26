"""gen-003 Sun, Moon and Stars, option C"""

import math

import numpy as np

from ..glass import *
from ..nature import *
from ..people import *

IDEA = "The great sun comes up behind the hills while the moon and stars still shine above."
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 96, 96))
    cx, cy = 52, 104
    sky = ['ffd86a', 'fbb04a', 'f0805a', 'b8559a', '5a3f9e', '2b2f86', '1c2260']
    rc = rays(cx, cy, 28, (34, 44, 55, 66, 78, 92))
    w.add(arch(), sky, rc, var=0.12, pick=lambda c: c // 1000)
    w.add(star(cx, cy, 45, 24, .78), ['f58a1f', 'f7a823'], rays(cx, cy, 24, (), 1 / 48))
    w.add(ell(cx, cy, 31, 31), ['ffd02e', 'ffe04d', 'ffc52e'], rays(cx, cy, 14, (19,)))
    w.add(ell(cx, cy, 14, 14), 'fff6c2')
    w.add(ell(50, 27, 13, 13) & ~ell(57, 22.5, 11.5, 11.5), ['f4f1dc', 'dfe3ee'], Y // 10)
    for x, y, r in ((27, 34, 6), (76, 35, 6.5), (13, 57, 5.5), (91, 60, 5.5), (64, 17, 4.5), (33, 52, 4.5), (72, 53, 4.5)):
        w.add(star(x + .5, y + .5, r), 'fff0a0', fine=True)
    w.add(under((-4, 100), (16, 98), (34, 103), (52, 106), (72, 102), (90, 96), (108, 98)), ['4c9a3f', '6fb944', '3d8540'], shards(60, 8))
    w.add(under((-4, 122), (24, 118), (50, 126), (80, 119), (108, 124)), ['2f6a4a', '27566b', '1f5a3a'], shards(50, 31))
    return w
