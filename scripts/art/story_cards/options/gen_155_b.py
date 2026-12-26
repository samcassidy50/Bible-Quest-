"""gen-155 Together Again, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Judah goes ahead to find the way to Goshen.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    day(w, 74, 28, ('bfe9f5', 'fff3cf', '8fd3ec', 'ffe9a0'), (34, 58), 24)
    hills(w, 66, ['a3d656', '86c74a', 'b8dc78'], 17, 60, 3)
    w.add(under((-4, 76), (52, 72), (108, 78)), ['2486c2', '3aa0cf', '1d6fae'], waves(7, 1.6, 34, 22))
    hills(w, 86, ['6db442', '86c74a', '5fa83c'], 5, 60, 3)
    palm(w, 90, 92, .9, -4)
    reeds(w, 10, 92, .8)
    reeds(w, 56, 90, .7)
    w.add(blob((60, 88), (72, 88), (58, 104), (70, 122), (94, 156), (30, 156), (40, 124), (36, 106)), ['fff0c8', 'f7e4b4', 'e8d09c'], Y // 10)
    figure(w, 31, 74, 'judah', .82, 'open', arms=((-7, 46), (27, 4)), look=2)
    cart(w, 78, 146, .62, ('c23a3a', 'f7c04a'))
    back(w, 60, 110, 'jacob', .4)
    return w
