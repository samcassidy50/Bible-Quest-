"""gen-054 Fire from Heaven, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Lot’s wife looks back, and becomes a pillar of salt.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((42, 70, 85))
    w.add(arch(), ['c8604a', 'e8804a', 'f0a050', 'a84a44'], rays(-8, 70, 24, (52, 80)), pick=lambda c: c % 1000 + c // 1000)
    hills(w, 92, ['8a5a50', '7a4c46', '9a6a5c'], 5, 50, 3)
    w.add(under((-4, 114), (52, 108), (108, 112)), ['e4c8a8', 'd4b898', 'f0d8b8'], shards(80, 19))
    back(w, 80, 74, 'daughter-1', .4)
    back(w, 92, 78, 'daughter-2', .4)
    back(w, 84, 88, 'lot', .46)
    figure(w, 40, 58, 'salt', .98, 'flat', arms=((-9, 46), (9, 46)), look=-3, shut=True)
    w.add(blob((12, 144), (20, 134), (32, 138), (42, 133), (52, 138), (64, 134), (70, 144)), ['ffffff', 'e4eaf4', 'f4f7fc'], X // 11)
    for x, y in ((18, 60), (66, 56), (14, 104), (64, 112), (24, 34)):
        w.dot(star(x, y, 4), 'ffffff')
    return w
