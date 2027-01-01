"""jhn-003 The Word Became Flesh"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = "God's Son came to live among us: one small house is full of light."
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 96, 80))
    night(w, 52, 84, 10, 4, 50)
    w.add(under((-4, 92), (30, 82), (70, 86), (108, 80)), ['2f3a78', '28326a', '364488'], shards(60, 3))
    for x, y, a, b in ((15, 112, 24, 22), (91, 114, 24, 26)):
        house(w, x, y, a, b, ('5a5a98', '4e4e8a', '6666a8'), '2a2a5c')
    w.add(under((-4, 112), (52, 108), (108, 113)), ['3a4a80', '324174', '44548c'], shards(50, 12))
    w.add(poly([(44, 118), (60, 118), (86, 154), (18, 154)]), ['ffe98a', 'fff3c0', 'ffd86a'], rays(52, 90, 50), pick=lambda c: c)
    w.add(box(28, 68, 76, 120), ['f0c070', 'e8b25c', 'f7d088'], bricks(10, 16))
    w.add(box(25, 62, 79, 69), 'd89a48', X // 18)
    doorway(w, 52, 120, 15, 34, ('fff8d8', 'ffe98a'), 'b87434')
    for x in (35.5, 68.5):
        w.add(box(x - 4, 78, x + 4, 88), 'fff3c0', fine=True)
    return w
