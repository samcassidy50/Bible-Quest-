"""gen-001 Let There Be Light, option B"""

import math

import numpy as np

from ..glass import *
from ..nature import *
from ..people import *

IDEA = "The light sets itself apart: darkness drawn back on both sides like heavy curtains."
STATUS = 'option'  # not chosen; kept in case the user wants it


def scene() -> Win:
    w = Win((52, 60, 92))
    rc = rays(52, -60, 57, (92, 122, 154), 0.25 / 57)  # the middle ray falls straight down
    w.add(arch(), ['fff3b0', 'ffe27a', 'fbc64a'], rc, pick=lambda c: c % 1000 + c // 1000)
    w.add(arch() & (rc % 1000 == 14), ['fffdf0', 'fff8d8'], rc)
    sea = under((-4, 118), (18, 114), (36, 119), (52, 116), (70, 119), (88, 114), (108, 118))
    wc = waves(8, 2, 36, 21)
    w.add(sea, ['2486c2', '1d6fae', '3aa0cf', '185a96'], wc)
    w.add(sea & (abs(X - 52 + 2 * np.sin(Y / 3)) < 9 + (Y - 116) * 0.35), ['ffe98a', 'ffd447', 'fff3b0'], wc // 100)
    # Folds of darkness, widest at the top and swept outwards at the foot.
    dark = [['3a2a86', '4a3aa0'], ['2b2470', '35308a'], ['1d1a52', '251f66']]
    for side in (1, -1):
        fx = lambda x: x if side == 1 else GW - x
        for (top, waist, foot), cols in zip(((47, 35, 7), (32, 23, 0), (18, 12, -8)), dark):
            edge = smooth([(top, -6), (top - 1, 28), (waist, 68), (foot + 9, 100), (foot + 3, 124), (foot + 10, 142)], False)
            w.add(poly([(fx(-8), -6)] + [(fx(x), y) for x, y in edge] + [(fx(-8), 142)]), cols, (Y + (X if side == 1 else GW - X) // 2) // 27)
    return w
