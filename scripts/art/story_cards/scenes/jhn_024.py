"""jhn-024 The Father and the Son"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The dead will hear His voice, and come out to live.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 30, 105))
    w.add(arch(), ['ffe08a', 'fff0b8', 'ffd060', 'fff8dc'], rays(52, -6, 30, (44, 70)))
    w.add(under((-4, 70), (24, 50), (52, 46), (80, 50), (108, 70)), ['6a8a9a', '5a7a8c', '7c9cac'], shards(80, 5))
    for x, y in ((20, 108), (84, 108), (52, 98)):
        doorway(w, x, y, 24, 46, '2a3450', 'a8bcc8')
    w.add(under((-4, 112), (30, 108), (74, 108), (108, 112)), ['86c74a', '6db442', 'a3d656'], shards(60, 5))
    figure(w, 20, 84, 'builder-1', .62, 'smile', arms=((-17, 2), (18, 2)))
    figure(w, 84, 84, 'wife-1', .62, 'smile', arms=((-18, 2), (17, 2)))
    figure(w, 52, 78, 'builder-4', .74, 'smile', arms=((-22, -4), (22, -4)))
    for x, c in ((8, 'f08fc0'), (36, 'ffd447'), (68, 'f08fc0'), (97, 'ffd447')):
        flower(w, x, 142, c)
    return w
