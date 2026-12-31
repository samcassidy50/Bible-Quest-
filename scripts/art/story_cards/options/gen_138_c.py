"""gen-138 “You Are Spies!”, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Three days in prison.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 90))
    prison(w, 52, 26, 124)
    for x, y, a in ((18, 66, 'gad'), (40, 62, 'levi'), (63, 62, 'dan'), (86, 66, 'asher'), (28, 86, 'reuben'), (52, 84, 'judah'), (76, 86, 'simeon')):
        figure(w, x, y, a, .62, 'sad')
    bars(w, 6, 98, 46, 142, 7, '9aa0b4')
    w.add(poly([(-4, 44), (108, 44), (108, 50), (-4, 50)]) | poly([(-4, 136), (108, 136), (108, 142), (-4, 142)]), '7a8094', fine=True)
    return w
