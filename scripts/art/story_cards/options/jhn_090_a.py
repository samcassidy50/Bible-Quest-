"""jhn-090 Pilate Decides, option A"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Pilate sits on the judge’s seat. Everyone shouts at him, and he is afraid.'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 50, 88))
    sky(w, ('7ab0c8', '98c8d8', '6aa0bc', 'c8e0e0'), 52, -10)
    pavement(w, 100)
    seat(w, 52, 116, 1)
    figure(w, 52, 50, 'pilate', .78, 'sad', 78, arms=((-5, 46), (12, 14)), look=-1)
    for x, y, a, k in ((16, 110, 'pharisee', 1), (88, 110, 'pharisee-2', -1)):
        figure(w, x, y, a, .8, 'open', arms=((-5, 46), (21, -6)) if k > 0 else ((-21, -6), (5, 46)), look=3 * k)
    return w
