"""jhn-076 The True Vine"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'One strong vine holds up every branch, and the branches that stay joined are heavy with grapes.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 50, 90))
    w.add(arch(), ['fff0b8', 'd8ecb0', 'ffe08a', 'eef4c0'], rays(52, 64, 24, (44, 70)), pick=lambda c: c % 1000 + c // 1000)
    w.add(under((-4, 128), (30, 123), (74, 123), (108, 128)), ['8a5a3a', '7a4c30', '9a6844'], shards(70, 5))
    w.add(blob((38, 134), (45, 118), (44, 96), (49, 78), (45, 62), (50, 46), (56, 46), (59, 62), (57, 80), (61, 98), (60, 118), (68, 134), (52, 131)), ['8f5a34', 'a06a3e', '7a4a2a'], (Y + X * .3) // 15)
    for k in (-1, 1):
        w.add(stroke(6, (52, 56), (52 + k * 16, 48), (52 + k * 32, 56), (52 + k * 44, 54)), '8f5a34', X // 17, fine=True)
        w.add(stroke(5.5, (53, 88), (53 + k * 16, 82), (53 + k * 30, 88), (53 + k * 42, 86)), 'a06a3e', X // 17, fine=True)
    w.add(stroke(5.5, (53, 50), (50, 34), (55, 22)), '8f5a34', fine=True)
    def vl(x, y, s, turn, col):
        t = At(x, y, s, 1, turn)
        w.add(t.blob((0, 6), (-7, 9), (-12, 1), (-8, -4), (-7, -11), (0, -9), (7, -11), (8, -4), (12, 1), (7, 9)), col, fine=True)
        w.dot(t.stroke(.9, (0, 5), (0, -5)), '1f6a34')
    for x, y, a, c in ((38, 42, -20, '5fb648'), (64, 40, 15, '4fa03f'), (55, 22, 0, '78c24f'), (14, 50, -30, '4fa03f'), (90, 48, 20, '78c24f'), (37, 76, -10, '4fa03f'), (70, 75, 15, '5fb648'), (12, 82, -20, '78c24f'), (94, 80, 20, '4fa03f')):
        vl(x, y, .92, a, c)
    for x, y in ((28, 54), (76, 54), (25, 88), (80, 88)):
        grapes(w, x, y, 1.05)
    w.add(stroke(5.5, (74, 141), (88, 136), (99, 139)) | stroke(5, (86, 137), (91, 128)), 'b0a080', fine=1.0)
    return w
