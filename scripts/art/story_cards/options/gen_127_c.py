"""gen-127 Two Dreams in Prison, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Don’t the meanings of dreams belong to God?”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 92))
    wall(w, ('5a5870', '4e4c64', '68667e'), 13, 24)
    light(w, 52, -4, 150, 86, 7)
    figure(w, 52, 58, 'joseph-servant', .9, 'open', arms=((-10, 46), (18, -12)))
    figure(w, 18, 88, 'cupbearer', .66, 'open', arms=(None, (6, 40)), look=2)
    figure(w, 87, 90, 'baker', .66, 'open', arms=((-6, 40), None), look=-2)
    return w
