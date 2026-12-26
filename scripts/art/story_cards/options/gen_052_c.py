"""gen-052 Angels in Sodom, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The visitors pull Lot safely back inside and shut out the angry men.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 74, 72))
    w.add(arch(), ['2b2650', '3a3266', '221e44', '463c78'], shards(50, 12))
    w.add(poly([(14, 34), (90, 34), (90, 128), (14, 128)]), ['8a6a5a', '7a5c4e', '9a7866'], bricks(12, 20))
    w.add(poly([(10, 26), (94, 26), (94, 35), (10, 35)]), ['a87a5a', '98684c'], X // 16)
    w.add(blob((30, 130), (30, 66), (38, 52), (52, 46), (66, 52), (74, 66), (74, 130)), ['ffe98a', 'fff3c0', 'ffd86a'], rays(52, 130, 26))
    figure(w, 42, 72, 'angel-1', .6, 'flat', arms=((-6, 46), (12, 44)), look=2)
    figure(w, 64, 72, 'angel-2', .6, 'flat', arms=((-14, 44), (6, 46)), look=-2)
    figure(w, 53, 86, 'lot', .6, 'open', arms=((-14, 26), (14, 26)))
    torch(w, 7, 88, .8)
    torch(w, 96, 86, .8)
    torch(w, 31, 104, .7)
    for x, y, a in ((14, 116, 'young-man-2'), (84, 114, 'young-man-1'), (40, 124, 'builder-1'), (64, 126, 'builder-3'), (91, 130, 'young-man-2')):
        back(w, x, y, a, .7)
    return w
