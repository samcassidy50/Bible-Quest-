"""gen-054 Fire from Heaven, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Abraham sees the smoke rising, and God remembers Abraham and saves Lot.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((70, 40, 95))
    day(w, 74, -8, GOLDEN, (52, 80), 26)
    light(w, 76, -4, 100, 44)
    for x, y, s in ((24, 34, 1.0), (15, 50, .86), (25, 64, .72), (18, 77, .58), (22, 88, .46)):
        cloud(w, x, y, s, ('8a8494', '9a94a4', '7a7484'))
    for x, a, b in ((10, 12, 14), (32, 12, 13), (21, 12, 20)):
        house(w, x, 102, a, b, ('5a3a48', '4a2c40', '6a4654'), 'f7a823')
    hills(w, 100, ['d8a86a', 'c8985c', 'e4b87a'], 5, 50, 2)
    w.add(under((-4, 134), (30, 130), (50, 116), (70, 112), (108, 112)), ['8fa84a', '7a9440', 'a3b856'], shards(80, 9))
    figure(w, 76, 56, 'abraham', .76, 'flat', arms=((-22, 16), (17, 40)), look=-3)
    w.add(stroke(3, (89, 74), (90, 100), (91, 124)), 'c98d4a', fine=True)
    w.add(ell(88.8, 86.6, 3.4, 3.4), 'c08050', fine=1.0)
    return w
