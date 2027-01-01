"""jhn-052 The Gate for the Sheep"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The gate of the sheep pen stands open in the light, and the sheep come out to green grass.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 62, 92))
    w.add(arch(), ['8fd3ec', 'bfe9f5', 'fff0b8', '6fbfe4'], rays(52, 70, 24, (48,)), pick=lambda c: c % 1000 + c // 1000)
    hills(w, 62, ['7cc050', '5fa848', '92d060'], 4, 50, 5)
    w.add(box(-4, 66, 108, 104), ['b8a890', 'a89880', 'c8b8a0', '98886e'], bricks(9.5, 17))
    w.add(box(28, 52, 37, 106) | box(67, 52, 76, 106), ['d8c8a8', 'c8b898'], Y // 14)
    w.add(box(37, 54, 67, 106), ['fffdf0', 'fff3c0', 'ffe98a'], rays(52, 30, 50), pick=lambda c: c)
    w.add(box(24, 44, 80, 54), ['a8703c', 'b87c44'], X // 19)
    for k in (-1, 1):
        w.add(poly([(52 + k * 15, 66), (52 + k * 33, 72), (52 + k * 33, 110), (52 + k * 15, 105)]), ['9a6232', '8a5629'], (X + 200) // 6, fine=True)
    w.add(under((-4, 106), (30, 103), (52, 102), (74, 103), (108, 106)), ['6db442', '86c74a', '5a9e3c', '9ad84a'], shards(90, 11))
    w.add(poly([(38, 103), (66, 103), (84, 156), (20, 156)]), ['d8ec8a', 'c4e070', 'ecf4a8'], rays(52, 60, 40), pick=lambda c: c)
    sheep(w, 54, 109, .62, 1)
    sheep(w, 27, 128, .88, -1)
    sheep(w, 74, 138, 1.0, 1)
    for x, y, c in ((12, 138, 'ffd447'), (44, 142, 'f08fc0'), (95, 142, 'ffd447')):
        flower(w, x, y, c)
    return w
