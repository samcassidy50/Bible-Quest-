"""gen-145 The Silver Cup, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Stop!” Joseph’s servant catches up with the brothers.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 50, 92))
    day(w, 26, 44, DAWN, (34, 56), 24)
    w.add(poly([(-4, 50), (22, 50), (22, 96), (-4, 96)]), ['e4c890', 'd8b87c', 'f0d8a8'], bricks(10, 14))
    hills(w, 94, SAND, 7, 60, 3)
    donkey(w, 86, 118, .74, 1, ('d8b078', 'c8a068'))
    figure(w, 30, 64, 'steward', .8, 'open', arms=((-7, 46), (26, -4)), look=2)
    figure(w, 64, 78, 'judah', .64, 'open', arms=((-18, 20), (18, 20)), look=-2)
    figure(w, 90, 86, 'benjamin', .56, 'open', arms=((-5, 44), (5, 44)), look=-2)
    figure(w, 74, 98, 'reuben', .58, 'open', arms=((-18, 20), (18, 20)), look=-2)
    return w
