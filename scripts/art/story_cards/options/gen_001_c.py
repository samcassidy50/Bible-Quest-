"""gen-001 Let There Be Light, option C"""

import math

import numpy as np

from ..glass import *
from ..nature import *
from ..people import *

IDEA = "There was evening, and there was morning: the first dawn following the evening over the deep."
STATUS = 'option'  # not chosen; kept in case the user wants it


def scene() -> Win:
    w = Win((80, 84, 100))
    # Long level bands, evening on the left and morning on the right. Never a disc or a half disc:
    # the sun is not made until the fourth day.
    up = 92 - Y + (52 - X) * 0.16 + 3.2 * np.sin(X / 17) + 1.5 * np.sin(X / 7 + 1)
    band = np.digitize(up, (9, 18, 28, 38, 49, 60, 72))
    evening = ['f7a04a', 'ee7a50', 'd85a72', 'a8489a', '6a3a9a', '3a2f86', '252870', '1a1d58']
    morning = ['fffbe0', 'fff0b0', 'ffdc7a', 'fbb87a', 'f09a9a', 'c07ac0', '7a5ab8', '4a429a']
    cut = band * 100 + (X + band * 11) // 23
    late = X + 8 * np.sin(Y / 11) > 50
    w.add(arch(), evening + morning, cut + 1000 * late, var=0.07, pick=lambda c: c % 1000 // 100 + 8 * (c // 1000))
    sea = Y >= 92
    s = waves(8, 2.4, 44, 26, 1)
    w.add(sea, ['1d2f78', '17306f', '26408c', '142457'], s)
    for y, x0, x1, c in ((100, 46, 98, 'fff0b0'), (108, 10, 50, 'ee7a50'), (116, 56, 94, 'ffdc7a'), (125, 18, 54, 'd85a72'), (135, 48, 84, 'f09a9a')):
        m = (x0 + x1) / 2
        w.add(blob((x0, y + 1), (m - 8, y - 3), (m + 6, y - 2), (x1, y + 1), (m + 8, y + 4), (m - 6, y + 3)), c, X // 22)
    return w
