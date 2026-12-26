"""gen-006 God Rests, option C"""

import math

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Everything is finished. The whole world rests in the evening light.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    w.add(arch(), ['ffd88a', 'f7b08a', 'fff0b8', 'e89aa0'], rays(52, 70, 22, (26, 42)), pick=lambda c: c // 1000 + c % 1000 % 2)
    hills(w, 62, ['a88ab8', 'b89ac4', '987aa8'], 5, 60)
    hills(w, 76, ['8fbf6a', 'a4cc78', '7aae5a'], 9, 70, 4, 2)
    w.add(under((-4, 94), (30, 90), (70, 92), (108, 88)), ['f7c08a', '6aa8d0', '8abce0', 'f0a890'], waves(6, 1.2, 40, 24))
    w.add(under((-4, 112), (24, 104), (56, 108), (84, 102), (108, 106)), LEAVES, shards(90, 6))
    trunk(w, 84, 60, 112, 4.5)
    crown(w, 82, 48, 18, fruit='f7a823')
    for x in (22,):
        w.add(ell(x, 121, 17, 10) | ell(x - 8, 115, 8, 7) | ell(x + 6, 114, 8, 6), ['fff8ea', 'f0e4cf', 'ffffff'], shards(180, 5))
        w.add(blob((x + 12, 113), (x + 20, 111), (x + 28, 117), (x + 25, 123), (x + 16, 122)), '6b5240', fine=True)
        w.dot(stroke(.9, (x + 18, 116), (x + 20, 117.4), (x + 22, 116.4)), '17121f')
    w.add(ell(82, 128, 17, 10), ['e0a040', 'eab050'], X // 11)
    cx, cy = 71, 122
    w.add(blob(*[(cx + (13 if k % 2 else 10.5) * math.cos(k * math.pi / 11), cy + (13 if k % 2 else 10.5) * math.sin(k * math.pi / 11)) for k in range(22)]), ['a8501f', 'c4662a'], rays(cx, cy, 11), fine=True)
    w.add(ell(cx, cy, 7.6, 8), 'f0b650', var=.02, fine=True)
    for k in (-1, 1):
        w.dot(stroke(.9, (cx + k * 3 - 1.6, cy - 2), (cx + k * 3, cy - .8), (cx + k * 3 + 1.6, cy - 2)), '2a1a16')
    w.dot(poly([(cx - 1.6, cy + 1), (cx + 1.6, cy + 1), (cx, cy + 3)]), '5a2a1c')
    for x, y in ((12, 138), (48, 140), (92, 140)):
        flower(w, x, y, 'f08fc0')
    return w
