"""gen-157 The Hungry Years, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The hungry people bring their animals, and Joseph gives them food.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 50, 92))
    day(w, 84, 30, ('ffd88a', 'f0b86a', 'fff0b8', 'e8a05a'), (34, 58))
    w.add(poly([(-4, 30), (40, 30), (40, 120), (-4, 120)]), ['e4c890', 'd8b87c', 'f0d8a8'], bricks(12, 20))
    hills(w, 100, SAND, 7, 60, 3)
    figure(w, 23, 60, 'joseph-egypt', .82, arms=((-6, 46), (20, 40)), look=2)
    sack(w, 43, 112, .8)
    figure(w, 74, 62, 'egyptian', .66, 'smile', arms=((-18, 34), (6, 46)), look=-2)
    horse(w, 86, 122, .6, -1)
    cow(w, 60, 146, .56, -1)
    sheep(w, 90, 147, .56, -1)
    goat(w, 26, 147, .56)
    return w
