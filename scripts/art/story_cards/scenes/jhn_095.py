"""jhn-095 The Empty Tomb"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'From inside the empty tomb: only the strips of linen, and two friends looking in.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 50, 80))
    w.add(arch(), ['5a4a6a', '4c3e5c', '685676', '564668'], shards(38, 11))
    door = blob((24, 112), (20, 66), (30, 36), (52, 26), (74, 36), (84, 66), (80, 112))
    w.add(door, ['ffd88a', 'f7b08a', 'fff0b8', 'f4a0a0'], rays(52, 18, 30, (44,)), pick=lambda c: c % 1000 + c // 1000)
    w.add(door & under((-4, 92), (108, 90)), ['6db442', '5fa83c'], X // 14)
    figure(w, 65, 56, 'peter', .66, 'open', arms=(None, None), look=-2)
    figure(w, 42, 66, 'john', .74, 'open', arms=((-15, 40), (12, 44)), look=2)
    w.add(under((-4, 112), (108, 112)) & (Y + .5 < 127), ['b0a0b8', 'a090aa', 'c0b0c6'], X // 26)
    w.add(under((-4, 126), (108, 126)), ['6a5a7a', '5c4e6c', '786888'], bricks(13, 30))
    strips(w, 38, 113)
    w.add(ell(86, 113, 9, 6.5), 'fffaf0', fine=True)
    w.dot(stroke(1, (81, 113), (86, 109.5), (91, 113), (87, 116), (84.5, 113.4)), 'a89cb8')
    return w
