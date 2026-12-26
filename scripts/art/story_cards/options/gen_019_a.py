"""gen-019 Build the Ark, option A"""

import numpy as np

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Noah builds the ark, plank by plank, just as God told him.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((26, 30, 105))
    w.add(arch(), ['ffd88a', 'bfe9f5', 'fff0b8', '8fd3ec'], rays(10, 10, 36, (44, 72)), pick=lambda c: c % 1000 + c // 1000)
    hills(w, 100, ['c8a058', 'b89048', 'd8b068'], 7, 50)
    t = At(66, 124)
    for k in range(-3, 4):
        w.add(t.stroke(4, (k * 5, -4), (k * 13, -24), (k * 15, -62)), 'b06c36', fine=True)
    w.add(t.stroke(5, (-46, -62), (0, -57), (46, -62)), 'c98d4a', fine=True)
    hull = t.blob((-52, -42), (-30, -37), (0, -35), (30, -37), (52, -42), (47, -20), (34, -3), (0, 0), (-34, -3), (-47, -20))
    row = t.down(9)
    w.add(hull, ['9a5a2c', 'b06c36', '8a4e26', 'c07c40'], row * 50 + np.floor(t.across(1) / 21 + row * .43))
    w.add(under((-4, 126), (30, 122), (70, 125), (108, 121)), ['a87a3c', 'c09048', 'b48442'], shards(80, 9))
    figure(w, 26, 66, 'noah', .82, arms=((-10, 48), (30, 6)), look=2)
    w.add(stroke(3.4, (46, 77), (56, 60)), 'c98d4a', fine=True)
    w.add(At(56, 60, 1, 1, 30).poly((-8, -4), (8, -4), (8, 4), (-8, 4)), '8a92a4', fine=True)
    w.add(ell(51, 70, 3.8, 3.8), 'c98757', fine=True)
    for y in (142, 136):
        w.add(poly([(56, y), (98, y - 3), (98, y + 3), (56, y + 6)]), 'd69c58', fine=True)
    return w
