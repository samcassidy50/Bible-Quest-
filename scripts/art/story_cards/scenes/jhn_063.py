"""jhn-063 The King on a Donkey"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'A young donkey, light on the road, and a crowd waving palm branches: the King is coming to Jerusalem.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 60, 95))
    day(w, 52, 46, ('8fd3ec', 'fff3cf', '6fbfe4', 'ffe9a0'), (40, 66))
    city(w, 78, gate=None, towers=((52, 30, 15),))
    w.add(under((-4, 78), (52, 75), (108, 78)), ['c8d078', 'b4c064', 'd8dc8c'], shards(60, 9))
    w.add(poly([(43, 76), (61, 76), (88, 156), (16, 156)]), ['fffdf0', 'fff3c0', 'ffe98a'], rays(52, 30, 60), pick=lambda c: c)
    for x, y, lean in ((12, 78, -6), (36, 70, 14), (92, 78, 6), (68, 70, -14)):
        frond(w, x, y, .78, lean)
    figure(w, 24, 88, 'wife-2', .64, 'open', arms=((-19, -14), (17, -26)))
    figure(w, 80, 88, 'lot-wife', .64, 'open', arms=((-17, -26), (19, -14)))
    donkey(w, 47, 140, .86, 1)
    figure(w, 13, 118, 'child-1', .62, 'smile', arms=(None, (15, -6)), look=2)
    figure(w, 93, 118, 'child-2', .62, 'smile', arms=((-15, -6), None), look=-2)
    return w
