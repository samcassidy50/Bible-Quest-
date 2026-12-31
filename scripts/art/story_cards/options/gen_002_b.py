"""gen-002 Sky, Sea and Land, option B"""

import math

import numpy as np

from ..glass import *
from ..nature import *
from ..people import *

IDEA = "The waters split apart: a great curl of water above, another below, and the new sky opening between."
STATUS = 'option'  # not chosen; kept in case the user wants it


def scene() -> Win:
    w = Win((52, 72, 80))
    w.add(arch(), ['bfe9f5', 'fff6d0', 'd8f3f4', 'ffe9a0'], shards(34, 4))
    blues = ['1f58a6', '2b6fc2', '3d8ad6', '5aa6e4']
    teals = ['17648f', '1f7fa8', '2b99bd', '46b3cc']
    for flip, cols in ((False, blues), (True, teals)):
        fx = (lambda p: (GW - p[0], 148 - p[1])) if flip else (lambda p: p)
        layer = lambda pts: poly([fx(p) for p in pts])
        # Three bands of one wave, each ending in a curl.
        for k, (h, col) in enumerate(((0, cols[2]), (-11, cols[1]), (-22, cols[0]))):
            line = smooth([(-8, 78 + h), (6, 66 + h), (22, 55 + h), (42, 48 + h), (62, 47 + h), (80, 52 + h), (112, 40 + h)], False)
            cut = (X + (30 if flip else 0) + k * 9) // 21
            w.add(layer(line + [(112, -8), (-8, -8)]), [col, cols[(2 - k + 1) % 4]] if k else [col], cut)
        curl = smooth([(58, 44), (76, 44), (90, 54), (91, 68), (80, 75), (69, 70), (68, 62), (75, 59), (79, 64), (83, 61), (80, 54), (70, 52), (60, 54)])
        w.add(layer(curl), [cols[3], 'e8f7fb'], (Y + X) // 15)
        for x, y in ((36, 57), (48, 62), (25, 66)):
            px, py = fx((x, y))
            w.add(ell(px, py, 3.6, 3.6), cols[3], fine=True)
    return w
