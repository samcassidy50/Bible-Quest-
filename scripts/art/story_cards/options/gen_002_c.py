"""gen-002 Sky, Sea and Land, option C"""

import math

import numpy as np

from ..glass import *
from ..nature import *
from ..people import *

IDEA = "Fruit with seeds inside: one ripe fruit cut open on its branch, with wheat and flowers below."
STATUS = 'option'  # not chosen; kept in case the user wants it


def scene() -> Win:
    w = Win((52, 66, 84))
    w.add(arch(), ['bfe9f5', '8fd3ec', 'd8f3f4', '6fbfe4'], rays(52, 70, 20, (44, 62)), pick=lambda c: c % 1000 + c // 1000)
    w.add(under((-4, 126), (26, 120), (52, 124), (78, 120), (108, 126)), LEAVES, shards(90, 12))
    w.add(under((-4, 140), (26, 135), (52, 138), (78, 135), (108, 140)), BARK, shards(70, 5))
    for s in (-1, 1):  # wheat
        w.add(blob((52 + s * 39, 109), (52 + s * 43, 109), (52 + s * 41, 134), (52 + s * 37, 134)), 'c9963a')
        for k in range(5):
            x, y = 52 + s * 41, 64 + k * 11
            w.add(blob((x, y + 7), (x - 5, y), (x, y - 7), (x + 5, y)), ['f7c04a', 'ffd86a'][k % 2])
    # the branch the fruit hangs from
    w.add(poly(smooth([(-6, 40), (20, 30), (50, 22), (82, 24), (110, 34)], False) + smooth([(110, 40), (82, 31), (50, 29), (20, 37), (-6, 48)], False)), BARK, X // 19)
    w.add(blob((49, 26), (55, 26), (55, 44), (49, 44)), '7a4a26')
    for x, y, dx, dy, c in ((40, 25, -9, -15, '5fb648'), (62, 23, 9, -14, '3f9b4a'), (34, 33, -8, 17, '3f9b4a'), (72, 31, 9, 17, '5fb648')):
        leaf(w, x, y, dx, dy, c)
    # A pear, cut through. (Not the red fruit of gen-009.)
    pear = lambda k: blob(*[(52 + x * k, 80 + (y - 2) * k + 2) for x, y in ((0, -40), (11, -36), (15, -20), (26, -2), (29, 14), (22, 30), (8, 36), (0, 35), (-8, 36), (-22, 30), (-29, 14), (-26, -2), (-15, -20), (-11, -36))])
    w.add(pear(1), ['a8c93a', 'c4d84a', '8fb534'], rays(52, 86, 12, (), 1 / 24))
    w.add(pear(0.78), ['fff3cf', 'ffe9b0', 'fffaf0'], rays(52, 86, 10))
    w.add(blob((52, 72), (62, 81), (62, 95), (52, 104), (42, 95), (42, 81)), 'f6d27a')
    for x in (47, 57):
        w.add(blob((x, 80), (x + 4, 89), (x, 97), (x - 4, 89)), '6b3a1e', fine=True)
        w.dot(ell(x - 1, 88, 0.8, 2), 'c98a55')
    for x, y, c in ((13, 134, 'f08fc0'), (30, 139, 'ffd447'), (74, 139, 'f08fc0'), (91, 134, 'ffd447')):
        flower(w, x, y, c)
    return w
