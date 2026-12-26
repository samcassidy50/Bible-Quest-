"""gen-125 Joseph Says No, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph runs from what is wrong and leaves his cloak behind.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((74, 60, 90))
    palace(w)
    w.add(blob((58, 126), (58, 56), (66, 42), (78, 36), (90, 42), (98, 56), (98, 126)), ['ffe98a', 'fff3c0', 'ffd86a', 'fffdf0'], rays(78, 80, 20))
    figure(w, 20, 66, 'potiphar-wife', .76, 'open', arms=((-6, 44), (22, 32)), look=2)
    figure(w, 76, 68, 'joseph-servant', .78, 'flat', arms=((-20, 24), (18, 14)), look=2)
    w.add(blob((35, 86), (42, 84), (56, 92), (58, 108), (50, 122), (40, 128), (34, 118), (38, 104)), ['c23a3a', 'd8504a', 'a82e30'], (X + Y * .4) // 7, fine=True)
    w.add(ell(37, 90, 3.8, 3.8), 'b9774a', fine=1.0)
    return w
