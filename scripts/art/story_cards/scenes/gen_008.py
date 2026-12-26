"""gen-008 A Helper for Adam"""

from ..glass import *
from ..nature import *
from ..people import *

IDEA = 'Adam has named the animals, and now he is not alone: the two hold hands under one tree.'
STATUS = 'draft'  # 'approved' once the user has said yes to this window


def scene() -> Win:
    w = Win((52, 60, 88))
    w.add(arch(), ['f7a8a0', 'ffd08a', 'f58fa8', 'ffe2a8'], rays(52, 70, 20, (46,)), pick=lambda c: c % 1000 + c // 1000)
    # One tree over both.
    trunk(w, 52, 34, 116, 5)
    w.add(ell(52, 20, 36, 17) | ell(24, 32, 16, 10) | ell(80, 32, 16, 10), LEAVES, shards(120, 4))
    for x, y in ((30, 31), (44, 16), (62, 24), (76, 32)):
        flower(w, x, y, 'f08fc0' if x % 4 else 'fff0a0')
    w.add(under((-4, 100), (24, 94), (52, 98), (80, 94), (108, 100)), ['86c74a', '6db442', 'a3d656'], shards(44, 17))
    for who, cx, s in (('adam', 29, 1), ('eve', 75, -1)):
        w.add(blob((cx - 17, 126), (cx - 16, 102), (cx - 6, 93), (cx + 6, 93), (cx + 16, 102), (cx + 17, 126)), CAST[who]['robe'])
        head(w, cx, 74, who)
    # Hands joined in the middle.
    w.add(blob((38, 110), (46, 104), (54, 104), (55, 111), (48, 115), (40, 118)), CAST['adam']['skin'], var=.02)
    w.add(blob((66, 110), (58, 103), (52, 106), (53, 113), (60, 116), (66, 118)), CAST['eve']['skin'], var=.02)
    w.add(under((-4, 118), (14, 113), (32, 120), (52, 117), (72, 120), (90, 113), (108, 118)), LEAVES, shards(120, 6))
    # A lion and a lamb look up from the grass.
    w.add(ell(24, 133, 14, 14), ['c8702a', 'a85a20', 'd98436'], rays(24, 133, 10))
    w.add(ell(24, 134, 8.5, 8.5), 'f2b84a', var=.02)
    eyes(w, 24, 134, 3.5)
    w.dot(poly([(22, 136.6), (26, 136.6), (24, 139.2)]), '5a2a1a')
    w.add(ell(80, 133, 12, 11), ['fff8ea', 'f0e4cf'], shards(120, 5))
    w.add(blob((74, 128), (80, 126), (86, 128), (85, 138), (80, 142), (75, 138)), 'd9b48c', var=.02)
    eyes(w, 80, 134, 3)
    w.dot(stroke(1, (78.3, 138), (80, 138.8), (81.7, 138)), '5a2a1a')
    return w
