"""gen-126 Joseph in Prison, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph takes good care of the other prisoners.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 60, 88))
    prison(w, 34, 32, beam=36)
    w.add(poly([(60, 44), (106, 44), (106, 130), (60, 130)]), ['2e2a3e', '38344a'], bricks(13, 24))
    figure(w, 72, 74, 'young-man-1', .6, 'smile', arms=((-12, 34), None), look=-2)
    figure(w, 90, 82, 'young-man-2', .58, 'smile', arms=(None, None), look=-2)
    bars(w, 62, 98, 44, 130, 4, '9aa0b4')
    w.add(poly([(58, 42), (108, 42), (108, 48), (58, 48)]) | poly([(58, 126), (108, 126), (108, 132), (58, 132)]), '7a8094', fine=True)
    figure(w, 32, 70, 'joseph-servant', .82, arms=((-12, 48), (18, 44)), look=2)
    basket(w, 36, 112, 1)
    return w
