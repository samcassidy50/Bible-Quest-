"""jhn-061 The Plot, option C"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Away from the plotting city, Jesus and His friends are safe in the little town of Ephraim, near the wilderness.'
STATUS = 'option'


def scene() -> Win:
    w = Win((62, 98, 84))
    w.add(arch(), ['f0a070', 'e88a60', 'f7b884', 'd87858'], rays(52, 130, 26, (76, 104)), pick=lambda c: c % 1000 + c // 1000)
    cloud(w, 24, 34, .8, ('6a4a6a', '5a3e5c', '7a587a'))
    w.add(under((-4, 74), (20, 66), (48, 76), (108, 68)), ['a86a5a', '98604f', 'b87a66'], shards(50, 4))
    for x, h in ((9, 14), (18, 19), (27, 14)):
        w.add(box(x - 4.5, 70 - h, x + 4.5, 72), '5a4660', fine=True)
    w.add(box(-4, 60, 34, 74), '6a5470', fine=True)
    w.add(under((-4, 96), (30, 88), (70, 94), (108, 84)), ['d8a060', 'c89054', 'e8b474'], shards(60, 9))
    light(w, 66, -5, 116, 62, 6)
    w.add(under((-4, 122), (40, 112), (70, 114), (108, 110)), ['e8c080', 'dcb070', 'f4d094'], shards(70, 13))
    for x, y, b, h in ((52, 114, 20, 22), (80, 113, 20, 19), (66, 124, 22, 24)):
        house(w, x, y, b, h, ('fff0c8', 'f4e0b0', 'fff8e0'), 'e88a3a')
    palm(w, 94, 132, .8, -4)
    for x, y in ((14, 126), (30, 140), (54, 142)):
        stone(w, x, y, 5.5, ('b88a68',))
    return w
