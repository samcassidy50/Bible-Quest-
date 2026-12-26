"""gen-157 The Hungry Years, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Give us seed, so that we can live.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 40, 92))
    palace(w, 118)
    figure(w, 30, 54, 'joseph-egypt', .9, 'smile', arms=((-8, 46), (24, 34)), look=2)
    for k in range(9):
        w.dot(ell(53 + (k * 7) % 9, 88 + k * 3.4, 1.4, 1.9), 'c98a20')
    figure(w, 70, 88, 'egyptian', .62, 'open', arms=((-20, 40), (-4, 40)), look=-2)
    figure(w, 91, 86, 'egyptian-wife', .6, 'sad', arms=((-14, 26), (6, 40)), look=-2)
    sack(w, 24, 148, .95, full=True)
    sack(w, 48, 149, .8, full=True)
    return w
