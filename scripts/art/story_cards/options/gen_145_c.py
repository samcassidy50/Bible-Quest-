"""gen-145 The Silver Cup, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'At Joseph’s orders, the servant slips his cup into the youngest one’s sack.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((62, 90, 80))
    night(w, 54, 64, 12, 8, 34)
    w.add(under((-4, 112), (108, 112)), ['5a4a6c', '4a3c5c', '6a5a7c'], bricks(10, 26))
    w.add(poly([(-4, 34), (30, 34), (30, 112), (-4, 112)]), ['8a7a94', '7a6a86', '9a8aa4'], bricks(12, 18))
    w.add(poly([(2, 48), (24, 48), (24, 112), (2, 112)]), ['ffd86a', 'ffe98a'], rays(12, 40, 20))
    figure(w, 13, 72, 'joseph-egypt', .52, arms=((-5, 46), (18, 30)), look=2)
    figure(w, 54, 60, 'steward', .82, 'flat', arms=((-7, 46), (17, 40)), look=2)
    for x, y in ((32, 146), (54, 148)):
        sack(w, x, y, .95, ('a88a68', '988058'))
    sack(w, 80, 146, 1.2, ('d8b078', 'c8a068'), full=True)
    cup(w, 72, 118, .7)
    return w
