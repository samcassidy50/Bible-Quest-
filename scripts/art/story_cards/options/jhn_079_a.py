"""jhn-079 The Spirit of Truth, option A"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The synagogue door is shut on Peter, but God’s light is outside with him.'
STATUS = 'option'


def scene() -> Win:
    w = Win((30, 50, 90))
    w.add(arch(), ['c8b088', 'b8a078', 'd8c098', 'a89068'], bricks(14, 25))
    w.add(box(46, 34, 100, 138), ['e8dcc0', 'd8ccb0'], Y // 17)
    w.add(box(53, 42, 93, 138), ['6a3f28', '7c4c32'], X // 10)
    for y in (58, 112):
        w.add(box(53, y, 93, y + 7), '4a4458', fine=True)
    w.add(box(50, 84, 96, 93), 'a8743c', X // 24)
    slant(w, 26, -6, 26, 160, 10, 50)
    w.add(under((-4, 138), (108, 136)), ['9a8a78', '8a7a68', 'aa9a88'], X // 21)
    figure(w, 29, 76, 'peter', .86, 'sad', arms=((-6, 42), (6, 42)), look=-1)
    return w
