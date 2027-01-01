"""jhn-035 Not Yet My Time"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'The Feast of Booths is near, but the leafy shelter in Galilee stays: it is not time yet.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 96, 85))
    w.add(arch(), ['f0a0a8', 'e88a9c', 'f8bca8', 'd87a98'], rays(52, 170, 30, (110, 134)))
    w.add(under((-4, 62), (22, 58), (48, 52), (76, 40), (108, 44)), ['8a6aa0', '7a5c92', '9a7ab0'], shards(44, 8))
    for x, h in ((66, 10), (74, 15), (83, 12), (91, 9)):
        house(w, x, 45, 9.4, h, ('f4dcae', 'e8cc98'), None)
    w.add(under((-4, 88), (52, 80), (108, 84)), ['8a9a4a', '7a8a40', '9aaa58'], shards(50, 2))
    w.add(blob((75, 44), (83, 44), (88, 58), (82, 72), (86, 90), (96, 112), (104, 156), (50, 156), (66, 118), (68, 92), (66, 76), (76, 60)), ['f0d8a0', 'e4c88c', 'f7e4b8'], shards(70, 6))
    walker(w, 74, 58, 'c-old-man', .31)
    walker(w, 87, 66, 'c-grumbler', .35)
    w.add(poly([(8, 84), (62, 84), (62, 142), (8, 142)]), ['7a4a3a', '8a5844', '6a3e34'], (X - 8) // 11)
    w.add(poly([(28, 84), (42, 84), (58, 142), (12, 142)]), ['ffe98a', 'fff3c0', 'ffd86a'], rays(35, 40, 44), pick=lambda c: c)
    table(w, 35, 124, 30, 18)
    loaf(w, 30, 120, 7)
    jar(w, 42, 124, .78)
    for x in (9, 61):
        trunk(w, x, 80, 144, 3)
    w.add(blob((-4, 90), (4, 70), (20, 66), (36, 62), (52, 66), (66, 70), (72, 88), (62, 92), (50, 88), (36, 92), (22, 88), (8, 93)), ['3f9b4a', '2f7f3f', '5fb648', '78c24f'], shards(170, 12))
    for x, y, c in ((14, 97, '8a48b0'), (25, 95, 'e8452f'), (46, 95, 'f7b733'), (55, 97, '8a48b0')):
        berry(w, x, y, c, 4)
    for x, y, d in ((9, 110, 8), (9, 124, -8), (61, 108, -8), (61, 124, 8)):
        leaf(w, x, y, d, 9, '78c24f')
    return w
