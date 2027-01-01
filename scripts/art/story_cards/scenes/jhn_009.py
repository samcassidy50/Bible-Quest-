"""jhn-009 My Father’s House"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = "The traders' table is tipped over, coins roll and the animals run out of God's house."
STATUS = 'draft'


def scene() -> Win:
    w = Win((50, 60, 100))
    w.add(arch(), ['f7e4b4', 'f0d8a0', 'fff3cf'], rays(52, 176, 30, (80, 112)))
    for x in (16, 52, 88):
        w.add(box(x - 6.5, 24, x + 6.5, 112), ['fffaf0', 'ece0c8'], (X - x + 60) // 6.5, pick=lambda c: c)
        w.add(box(x - 10, 16, x + 10, 26), 'f7c04a', fine=True)
    ground(w, 110, ('c89a70', 'b88a62', 'd8ac82'))
    bird(w, 33, 46, .6, -1)
    bird(w, 72, 36, .6, 1)
    sheep(w, 78, 113, .9, 1)
    t = At(33, 114, .86, 1, -32)
    for x in (-20, 18):
        w.add(t.poly((x - 3, -38), (x + 3, -38), (x + 3, -8), (x - 3, -8)), '8a5228', fine=True)
    w.add(t.poly((-32, -10), (32, -10), (32, 2), (-32, 2)), ['b06c36', 'c07c40', '9a5a2c'], t.across(16))
    for x, y in ((74, 124), (62, 132), (84, 134), (48, 138), (72, 143), (92, 145), (34, 144), (18, 138)):
        coin(w, x, y, 4.4, 'f7c94a' if x % 4 else 'e8ecf4')
    return w
