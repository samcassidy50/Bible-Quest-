"""gen-124 God Was with Joseph, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Potiphar does not worry about a thing except what is for dinner.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 95))
    palace(w, 122)
    column(w, 9, 34, 124, 11)
    figure(w, 72, 70, 'potiphar', .84, arms=((-14, 44), (16, 40)), shut=True)
    table(w, 68, 112, 64, 32)
    w.add(ell(60, 108, 14, 5), 'd8d0c0', fine=True)
    for x in (53, 67, 60):
        bread(w, x, 105, 6)
    cup(w, 88, 113, .5, (GOLD, 'd8982c', 'ffe27a'), 'c22a4a')
    for x, c in ((78, 'e8372f'), (74, '8a48b0')):
        berry(w, x, 108, c, 3.6)
    figure(w, 25, 74, 'joseph-servant', .78, arms=((-14, 44), (12, 40)), look=2)
    scroll(w, 26, 107, .95)
    return w
