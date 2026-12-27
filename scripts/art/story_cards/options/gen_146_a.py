"""gen-146 Found in Benjamin’s Sack, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The cup is in Benjamin’s sack!'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    day(w, 52, 30, DAWN, (34, 56), 24)
    hills(w, 92, SAND, 7, 60, 3)
    figure(w, 16, 70, 'judah', .62, 'open', arms=((-12, -4), (12, -4)), look=2)
    figure(w, 88, 70, 'reuben', .62, 'open', arms=((-12, -4), (12, -4)), look=-2)
    figure(w, 40, 66, 'steward', .76, 'flat', arms=((-6, 46), (18, -6)), look=2)
    cup(w, 54, 63, .62)
    sack(w, 52, 146, 1.2, ('d8b078', 'c8a068'), full=True)
    figure(w, 78, 98, 'benjamin', .62, 'sad', arms=((-16, 20), (16, 20)), look=-2)
    return w
