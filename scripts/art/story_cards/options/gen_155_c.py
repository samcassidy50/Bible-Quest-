"""gen-155 Together Again, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“We have looked after animals all our lives, just as our fathers did.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 50, 95))
    day(w, 52, 28)
    hills(w, 88, ['a3d656', '86c74a', '6db442'], 17, 60, 3)
    for x, a, y in ((22, 'reuben', 62), (52, 'dan', 58), (82, 'judah', 62)):
        figure(w, x, y, a, .7, arms=((-5, 46), (17, 40)))
        h = x + 12
        w.add(stroke(2.8, (h, 124), (h, y - 2), (h + 1, y - 10), (h + 6, y - 11), (h + 7, y - 5)), 'c98d4a', fine=1.0)
        w.add(ell(h, y + 28, 3, 3), 'b9774a', fine=1.0)
    w.add(under((-4, 122), (22, 117), (52, 121), (82, 117), (108, 122)), LEAVES, shards(110, 6))
    for x, y, f in ((16, 142, 1), (44, 146, 1), (72, 142, -1), (94, 147, -1)):
        sheep(w, x, y, .6, f)
    return w
