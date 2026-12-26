"""gen-138 “You Are Spies!”, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“You are spies!” Joseph pretends to be a stranger.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 40, 95))
    palace(w, 120, ('d8c0b0', 'c8b0a0', 'e4d0c0'))
    figure(w, 26, 56, 'joseph-egypt', .92, 'open', arms=((-7, 48), (27, 22)), look=3)
    for x, y, a in ((68, 72, 'dan'), (92, 74, 'levi'), (80, 86, 'reuben')):
        figure(w, x, y, a, .56, 'sad', arms=((-14, 26), (14, 26)), look=-2)
    figure(w, 64, 104, 'simeon', .56, 'open', arms=((-14, 20), (14, 20)), look=-2)
    figure(w, 92, 106, 'judah', .56, 'open', arms=((-14, 20), (14, 20)), look=-2)
    return w
