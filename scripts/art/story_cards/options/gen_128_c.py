"""gen-128 The Cupbearer’s Dream, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“When things go well for you, please remember me.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((74, 50, 85))
    wall(w, ('5a5870', '4e4c64', '68667e'), 13, 24)
    w.add(poly([(56, 24), (106, 24), (106, 124), (56, 124)]), ['ffe98a', 'fff3c0', 'ffd86a', 'fffdf0'], rays(84, 20, 26))
    w.add(under((-4, 122), (108, 122)), ['4a4458', '3e3a4c', '56506a'], bricks(10, 28))
    w.add(poly([(56, 122), (106, 122), (106, 154), (30, 154)]), ['ffe98a', 'ffd86a'], rays(84, 20, 34))
    bars(w, 58, 64, 24, 124, 2, '9aa0b4')
    figure(w, 80, 66, 'cupbearer', .78, 'smile', arms=((-6, 46), (18, 0)), look=-2)
    figure(w, 30, 72, 'joseph-servant', .8, 'sad', arms=((8, 34), (22, 30)), look=2)
    return w
