"""gen-144 A Feast with Joseph, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“God be kind to you, my son.” Joseph sees his little brother Benjamin.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 92))
    palace(w, 122)
    light(w, 52, -4, 146, 90)
    figure(w, 32, 60, 'joseph-egypt', .9, 'smile', arms=((-7, 48), (30, 16)), look=2)
    figure(w, 72, 80, 'benjamin', .74, 'smile', arms=((-5, 44), (5, 44)), look=-2)
    for x, a, f in ((14, 'dan', 1), (92, 'reuben', -1)):
        bowing(w, x, 148, a, .5, f)
    return w
