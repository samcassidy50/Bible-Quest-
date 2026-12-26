"""gen-145 The Silver Cup, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The silver cup, hidden at the top of Benjamin’s sack.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 88))
    w.add(arch(), ['3a2f86', '2b2f86', '4a3f9a', '24409a'], rays(52, 66, 22, (48,)))
    glory(w, 52, 64, 40, 22)
    cup(w, 52, 86, 1.5)
    w.add(blob((20, 152), (14, 122), (24, 94), (40, 86), (64, 86), (80, 94), (90, 122), (84, 152)), ['d8b078', 'c8a068', 'e4be88'], (X + 4) // 15)
    w.add(ell(52, 88, 29, 9), ['f7c94a', 'ffd86a', 'f0b83a'], shards(140, 5), fine=True)
    w.add(poly([(48, 86), (56, 86), (55, 78), (49, 78)]), 'b8c0d0', fine=1.0)
    for x, y in ((30, 86), (74, 87), (66, 92)):
        coin(w, x, y, 3.8)
    return w
