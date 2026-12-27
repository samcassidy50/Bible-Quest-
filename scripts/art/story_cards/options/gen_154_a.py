"""gen-154 Seventy in All, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'One old father, twelve sons, and a family like a great tree.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 92))
    w.add(arch(), ['ffe9b0', 'ffd88a', 'fff3cf', 'f7c06a'], rays(52, 62, 22, (56,)))
    hills(w, 124, ['6db442', '5fa83c', '86c74a'], 17, 60, 3)
    w.add(blob((36, 134), (44, 118), (43, 92), (24, 74), (28, 70), (46, 82), (50, 60), (55, 60), (58, 82), (76, 70), (80, 74), (61, 92), (60, 118), (68, 134)), BARK, Y // 13)
    w.add(ell(52, 52, 45, 38) | ell(20, 72, 17, 15) | ell(84, 72, 17, 15), LEAVES, shards(120, 6))
    S_ = ['reuben', 'simeon', 'levi', 'judah', 'issachar', 'zebulun', 'joseph-egypt', 'benjamin', 'dan', 'naphtali', 'gad', 'asher']
    for (x, y), a in zip(((38, 28), (66, 28), (22, 46), (44, 48), (62, 48), (83, 46), (15, 68), (34, 68), (71, 68), (90, 68), (44, 86), (61, 86)), S_):
        w.add(ell(x, y, 8.6, 9.6), 'ffe9b0', fine=1.0)
        head(w, x, y, a, s=.38)
    figure(w, 52, 116, 'jacob', .62)
    return w
