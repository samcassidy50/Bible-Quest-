"""gen-147 Judah Speaks Up, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'One brother speaks for all the others.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 80, 92))
    palace(w, 118, ('d8c0b0', 'c8b0a0', 'e4d0c0'))
    light(w, 52, -4, 156, 60)
    for x, y, a in ((12, 66, 'dan'), (30, 62, 'levi'), (74, 62, 'simeon'), (92, 66, 'reuben')):
        figure(w, x, y, a, .5, 'sad')
    for x, y, a in ((18, 90, 'asher'), (87, 90, 'issachar')):
        figure(w, x, y, a, .54, 'sad')
    figure(w, 52, 70, 'judah', .92, 'open', arms=((-20, 22), (20, 22)))
    return w
