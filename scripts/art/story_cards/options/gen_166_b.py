"""gen-166 Joseph Mourns His Father, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Go and bury your father, just as he made you promise.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((60, 50, 92))
    palace(w, 118)
    throne(w, 72, 52, .84)
    figure(w, 72, 52, 'pharaoh', .84, 'open', arms=((-24, 24), (10, 44)), look=-2)
    figure(w, 25, 74, 'joseph-egypt', .78, 'sad', arms=((-7, 44), (7, 44)), look=2)
    return w
