"""gen-139 Simeon Stays Behind, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Simeon must stay behind until they bring Benjamin.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 90))
    prison(w, 24, 40, beam=30)
    w.add(poly([(56, 30), (108, 30), (108, 120), (56, 120)]), ['ffd88a', 'ffe9b0', 'f7c06a', 'fff3cf'], rays(84, -10, 30))
    w.add(poly([(56, 116), (108, 116), (108, 154), (48, 154)]), SAND, Y // 9)
    donkey(w, 80, 138, .62, 1, ('d8b078', 'c8a068'))
    for x, y, a in ((68, 64, 'judah'), (90, 66, 'dan'), (80, 80, 'reuben')):
        back(w, x, y, a, .52)
    figure(w, 30, 74, 'simeon', .84, 'sad', arms=((-3, 44), (3, 44)), look=2)
    for y in (110.5, 113.5):
        w.dot(stroke(1.7, (24, y), (36, y)), 'f0dcb0')
    bars(w, 50, 56, 28, 124, 2, '9aa0b4')
    return w
