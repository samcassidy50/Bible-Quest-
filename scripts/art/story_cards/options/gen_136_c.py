"""gen-136 Grain Like the Sand, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'When the bad years come, Joseph opens the storehouses to feed the hungry.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 60, 90))
    day(w, 80, 30, ('ffd88a', 'f0b86a', 'fff0b8', 'e8a05a'), (34, 60))
    w.add(poly([(-4, 26), (58, 26), (58, 126), (-4, 126)]), ['e4c890', 'd8b87c', 'f0d8a8'], bricks(12, 22))
    w.add(poly([(6, 46), (50, 46), (50, 126), (6, 126)]), '5a3a2c')
    w.add(blob((4, 128), (12, 104), (28, 92), (44, 104), (52, 128)), ['f7c94a', 'ffd86a', 'f0b83a'], shards(150, 9))
    w.add(under((-4, 122), (108, 122)), ['c89a58', 'b88a4a', 'd8aa68'], shards(80, 9))
    figure(w, 30, 66, 'joseph-egypt', .76, arms=((-6, 46), (22, 40)), look=2)
    sack(w, 50, 112, .72)
    figure(w, 72, 72, 'egyptian', .64, 'smile', arms=((-20, 40), (5, 46)), look=-2)
    figure(w, 92, 80, 'egyptian-wife', .6, 'flat', arms=((-5, 46), (5, 46)), look=-2)
    figure(w, 74, 108, 'child-1', .44, arms=((-18, 20), (18, 20)))
    figure(w, 92, 112, 'trader', .42, arms=((-5, 44), (5, 44)))
    return w
