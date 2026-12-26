"""gen-020 Two of Every Kind, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Food of every kind, stored away for Noah and all the animals.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 95))
    wall(w, ['b87a3c', 'a86c32', 'c88a48'], 11, 34)
    w.add(poly([(38, 14), (66, 14), (66, 36), (38, 36)]), ['ffe98a', 'fff3c0'], rays(52, 0, 24))
    for x in (14, 90):
        w.add(poly([(x - 4, -5), (x + 4, -5), (x + 4, 150), (x - 4, 150)]), ['7a4a26', '8a5630'], Y // 22)
    w.add(under((-4, 124), (108, 124)), ['8a5a2e', '7a4a26', '9a6636'], bricks(9, 30))
    figure(w, 52, 62, 'noah', .8, arms=((-15, 42), (15, 42)))
    basket(w, 52, 105, 1.15)
    sack(w, 20, 128, 1.1, full=True)
    sack(w, 84, 128, 1.1, ('d8b078', 'c8a068'))
    jar(w, 36, 146, .95)
    sheaf(w, 66, 146, .85)
    for x, c in ((14, 'e8372f'), (22, '4fb04a'), (18, 'f7a823')):
        berry(w, x, 142 - (x == 18) * 6, c, 4)
    sheep(w, 90, 148, .55, -1)
    return w
