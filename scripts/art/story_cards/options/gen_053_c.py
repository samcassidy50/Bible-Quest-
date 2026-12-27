"""gen-053 Run to the Hills, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Lot warns the young men, but they think he is joking.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 60, 85))
    night(w, 40, 60, 10, 4, 40)
    house(w, 84, 122, 44, 74, ('9a7a8c', '8a6a7c', 'aa8a9c'), 'ffd86a')
    house(w, 12, 122, 34, 56, ('8a6a7c', '7a5c6e', '9a7a8c'), 'ffd86a')
    w.add(under((-4, 120), (108, 120)), ['8a6a5c', '7a5c50', '9a7a6c'], bricks(10, 22))
    figure(w, 29, 68, 'lot', .8, 'open', arms=((-24, 6), (24, 26)), look=2)
    figure(w, 64, 74, 'young-man-1', .76, 'smile', arms=((-6, 46), (8, 44)), shut=True)
    figure(w, 86, 78, 'young-man-2', .74, 'open', arms=((-12, 44), (6, 46)), shut=True)
    torch(w, 48, 66, .9)
    return w
