"""gen-154 Seventy in All, option B"""

import math

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Seventy people, and every one of them counted.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 92))
    w.add(arch(), ['24509a', '1f4488', '2f5fae', '35308a'], rays(52, 66, 22, (30, 52)))
    n = 0
    for r, m in ((29, 14), (37, 18), (45, 24)):
        for k in range(m):
            a = math.tau * (k + r % 2 / 2) / m
            w.add(star(52 + r * math.cos(a), 74 + r * math.sin(a) * 1.02, 3.6, 5, .5), ['ffe04d', 'fff0a0', 'f7b733'][n % 3], fine=.8)
            n += 1
    for k in range(14):
        w.add(star(8 + k * 6.8, 134 + 6 * (k % 2), 3.6, 5, .5), ['ffe04d', 'fff0a0', 'f7b733'][k % 3], fine=.8)
    w.add(ell(52, 74, 24, 24), ['ffd88a', 'ffe9b0'], rays(52, 74, 14), fine=True)
    w.add(ell(52, 74, 24, 24) & blob((30, 104), (34, 90), (52, 86), (70, 90), (74, 104)), CAST['jacob']['robe'], X // 9, fine=True)
    head(w, 52, 73, 'jacob', s=.8)
    return w
