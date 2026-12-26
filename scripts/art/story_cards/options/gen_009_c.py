"""gen-009 The Tricky Serpent, option C"""

import numpy as np

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'One bite, with the serpent curled round it.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 76, 80))
    w.add(arch(), ['4a3f8a', '7a5aa8', '5a4a9a', '35308a'], rays(52, 76, 22, (44, 62)))
    skin = ['9ccc3c', 'c8dc4a', '6faa34']
    r0 = np.hypot((X - 51.5) / 1.0, (Y - 82) / 1.08)
    ring = (r0 < 46) & (r0 > 33)
    w.add(ring, skin, rays(52, 82, 26), pick=lambda c: c)
    fruit = blob((52, 48), (64, 43), (77, 50), (81, 68), (74, 92), (60, 106), (52, 103), (44, 106), (30, 92), (23, 68), (27, 50), (40, 43))
    bite = lambda k: ell(84, 59, 9 + k, 8 + k) | ell(82, 72, 9 + k, 8 + k) | ell(82, 84, 7 + k, 6 + k)
    w.add(fruit & ~bite(0), ['d8342e', 'c02a2a', 'e8473a'], rays(52, 76, 10))
    w.add(fruit & bite(5) & ~bite(0), 'fff3cf', fine=True)
    w.add(blob((50, 50), (49, 38), (55, 32), (57, 36), (54, 42), (54, 50)), '7a4a26', fine=True)
    leaf(w, 55, 40, 18, -12, '3f9b4a')
    w.dot(ell(38, 60, 3, 5), 'ff9a80')
    w.add(blob((78, 118), (70, 128), (56, 132), (44, 128), (42, 119), (52, 112), (68, 111)), 'c8dc4a', var=.02)
    w.dot(ell(56, 119, 2.8, 2.8), 'fff6c8')
    w.dot(ell(55.4, 119, .9, 2.5), '7a1f1f')
    w.dot(stroke(1, (45, 125), (52, 126.4), (60, 125)), '3a4a1a')
    for y in (127, 134):
        w.dot(stroke(1.1, (43, 125), (34, 128), (27, y)), 'e8372f')
    return w
