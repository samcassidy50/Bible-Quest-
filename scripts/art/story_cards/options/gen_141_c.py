"""gen-141 Judah’s Promise, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“We could have gone and come back twice by now.” The road waits between home and Egypt.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 30, 100))
    day(w, 52, 22, DAWN, (30, 52), 24)
    hills(w, 56, ['c8a0a0', 'b89098', 'd8b0a8'], 5, 50, 3)
    pyramid(w, 82, 66, 18)
    palm(w, 58, 70, .5)
    w.add(under((-4, 62), (52, 66), (108, 62)), SAND, shards(80, 9))
    w.add(blob((76, 66), (88, 66), (86, 78), (52, 88), (34, 96), (60, 108), (84, 122), (50, 156), (8, 156), (50, 126), (30, 114), (8, 100), (30, 82), (70, 74)), ['fff0c8', 'f7e4b4', 'e8d09c'], (X + Y) // 13)
    tent(w, 22, 148, .84)
    donkey(w, 56, 88, .4, 1, ('c8a068', 'b89058'))
    donkey(w, 58, 118, .52, 1, ('c8a068', 'b89058'))
    back(w, 76, 112, 'judah', .38)
    back(w, 38, 82, 'reuben', .26)
    return w
