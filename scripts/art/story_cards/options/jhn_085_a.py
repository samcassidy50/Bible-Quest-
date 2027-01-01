"""jhn-085 Torches in the Garden, option A"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Night in the garden: torches and lanterns come through the trees, with Judas in front.'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 74, 80))
    sky(w, DUSK)
    stars(w, ((40, 20, 1), (60, 14, 1.2), (66, 30, 1), (50, 34, .9)))
    w.add(under((-4, 84), (52, 78), (108, 84)), ['2a4a4a', '24403e', '30564e'], shards(50, 3))
    olive(w, 9, 116, 1.2)
    olive(w, 96, 116, 1.15)
    w.add(under((-4, 110), (52, 106), (108, 110)), ['2f5a4a', '284e42', '386854'], shards(60, 5))
    for x, k, a in ((25, -1, 'soldier'), (79, 1, 'temple-guard')):
        torch(w, x + k * 12, 66, 1)
        figure(w, x, 72, a, .64, 'flat', arms=((-19, 18), (5, 46)) if k < 0 else ((-5, 46), (19, 18)), look=-2 * k)
    figure(w, 52, 78, 'judas', .8, 'flat', arms=((-6, 48), (17, 30)))
    lantern(w, 66, 103, .95)
    return w
