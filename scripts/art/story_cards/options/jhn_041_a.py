"""jhn-041 The First Stone, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'The stones lie dropped on the ground, and every footprint leads away.'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 50, 92))
    w.add(arch(), ['ffd8a0', 'fbc0a0', 'ffe8c0', 'f4a89a'], rays(52, 100, 30, (52, 76)), pick=lambda c: c % 1000 + c // 1000)
    temple(w, 78, xs=(16, 88), wide=11)
    w.add(under((-4, 78), (108, 78)), ['d8b884', 'ccaa74', 'e4c898'], shards(60, 4))
    w.add(poly([(40, 78), (64, 78), (98, 156), (6, 156)]), ['ffe98a', 'fff3c0', 'ffdf80'], rays(52, 40, 50), pick=lambda c: c)
    for n, (x0, x1, y0) in enumerate(((47, 30, 122), (53, 52, 118), (58, 74, 124))):
        for k in range(5):
            q = k / 4
            footprint(w, x0 + (x1 - x0) * q ** 1.3 + (1.6 if k % 2 else -1.6) * (.5 + q), 84 + (y0 - 84) * q ** 1.2, .38 + .42 * q, 1 if k % 2 else -1, 'a07440')
    for x, y, r in ((15, 112, 9), (90, 110, 9), (16, 139, 12), (40, 143, 11), (65, 142, 12), (91, 138, 11)):
        rock(w, x, y, r)
    return w
