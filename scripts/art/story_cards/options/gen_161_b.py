"""gen-161 Crossed Hands, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Not like that, my father.” “I know, my son, I know.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 50, 92))
    palace(w, 118)
    figure(w, 26, 60, 'jacob', .88, 'smile', arms=((-8, 46), (30, 32)), look=2, shut=True)
    figure(w, 82, 54, 'joseph-egypt', .84, 'open', arms=((-26, 26), (18, 18)), look=-2)
    figure(w, 54, 104, 'ephraim', .6, arms=((-5, 44), (5, 44)))
    figure(w, 82, 108, 'manasseh', .62, 'flat', arms=((-5, 44), (5, 44)), look=-2)
    return w
