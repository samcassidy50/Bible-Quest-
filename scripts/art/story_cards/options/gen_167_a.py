"""gen-167 The Journey Home, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'A very large crowd goes with Joseph, all the way to Canaan.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((74, 40, 95))
    day(w, 74, 32, ('9a8ac8', 'f0a890', 'b89ad0', 'f7c8a0'), (34, 58), 24)
    hills(w, 74, ['a3a866', '8f9858', 'b4b878'], 17, 60, 3)
    hills(w, 90, SAND, 7, 60, 3)
    chariot(w, 26, 108, .8, 1)
    horse(w, 74, 106, .7, 1)
    for x, y, a in ((14, 104, 'judah'), (33, 98, 'levi'), (52, 104, 'joseph-egypt'), (71, 98, 'reuben'), (90, 104, 'benjamin')):
        figure(w, x, y, a, .56, 'flat', look=2)
    return w
