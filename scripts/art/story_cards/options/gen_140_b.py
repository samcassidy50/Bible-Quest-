"""gen-140 Jacob’s Sorrow, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'A bag of money in every sack! The whole family is afraid.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 90))
    wall(w, ['b8855a', 'a8764e', 'c89468'], 200, 13)
    w.add(under((-4, 112), (108, 112)), ['c8a068', 'b89058', 'd8b078'], shards(70, 9))
    for x, y, a in ((18, 58, 'levi'), (86, 58, 'dan'), (34, 66, 'reuben'), (70, 66, 'judah')):
        figure(w, x, y, a, .62, 'open', arms=((-18, 18), (18, 18)))
    figure(w, 52, 74, 'jacob', .7, 'sad', arms=((-20, 10), (20, 10)))
    for x, y in ((20, 146), (52, 148), (84, 146)):
        sack(w, x, y, 1.0, ('d8b078', 'c8a068'), full=True)
        bag(w, x, y - 20, .8)
    return w
