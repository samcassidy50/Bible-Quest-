"""jhn-011 Born Again"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Nicodemus comes at night, and hears about the wind nobody can see.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((44, 84, 85))
    w.add(arch(), ['1f2f78', '2a3f8c', '182566', '34509c'], shards(40, 21))
    for p in (((-4, 40), (30, 30), (62, 40), (88, 30), (78, 20), (68, 28)), ((-4, 62), (20, 56), (70, 66), (108, 50)), ((-4, 112), (30, 104), (70, 112), (108, 98))):
        w.add(stroke(5, *p), ['8ac0e8', 'a8d4f0'], X // 20, fine=True)
    w.add(under((-4, 126), (52, 120), (108, 126)), ['2f5a5a', '28504e', '386866'], shards(50, 5))
    figure(w, 54, 62, 'nicodemus', .98, 'open', arms=((-24, 40), (14, 42)), look=-2)
    lamp(w, 22, 101, .7, ('d88a4a', 'c87a3c', 'e89a58'))
    for x, y, a, b in ((86, 42, 9, -5), (88, 78, 9, 5), (90, 112, 9, -5), (14, 76, 8, -6)):
        leaf(w, x, y, a, b, '8ac04a')
    return w
