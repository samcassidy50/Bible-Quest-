"""jhn-090 Pilate Decides, option B"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“You would have no power over Me at all if God had not given it to you.”'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 30, 82))
    sky(w, ('4a2450', '5a2f60', '3e1e46', '683a6e'), 52, -10, 20)
    w.add(poly([(40, -4), (64, -4), (104, 156), (0, 156)]), ['fffdf0', 'ffe98a', 'fff3c0', 'ffd86a'], rays(52, -40, 70, (100, 140)), pick=lambda c: c % 1000 + c // 1000)
    w.add(under((-4, 130), (108, 130)), ['8a6a8a', '7a5c7c', '9a7a9a'], bricks(10, 26))
    seat(w, 52, 138, .66)
    figure(w, 52, 97, 'pilate', .48, 'open', 78, arms=((-20, 30), (20, 30)))
    return w
