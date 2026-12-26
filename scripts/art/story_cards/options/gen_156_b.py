"""gen-156 Jacob Blesses Pharaoh, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Five shepherd brothers stand in front of Pharaoh.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 92))
    palace(w, 100)
    throne(w, 52, 44, .7)
    figure(w, 52, 44, 'pharaoh', .7, 'open', arms=((-20, 26), (12, 44)))
    figure(w, 86, 54, 'joseph-egypt', .56, arms=((-18, 24), (5, 44)), look=-2)
    for x, y, a in ((12, 96, 'gad'), (32, 104, 'levi'), (52, 98, 'judah'), (72, 104, 'dan'), (92, 96, 'reuben')):
        w.add(stroke(2.8, (x + 10, 154), (x + 10, y - 6), (x + 11, y - 12), (x + 15, y - 12), (x + 16, y - 7)), 'c98d4a', fine=1.0)
        back(w, x, y, a, .54)
    return w
