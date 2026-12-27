"""gen-025 Out of the Ark, option C"""

import math

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Planting and harvest, cold and heat, day and night will never stop.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 74, 100))
    q = (X > 51.5) + 2 * (Y > 77)
    w.add(arch() & (q == 0), ['cfe6f4', 'b4d3ea', 'e4f2fa'], shards(80, 19))
    w.add(arch() & (q == 1), ['ffd86a', 'ffe98a', 'f7b84a'], rays(74, 46, 16, (24,)))
    w.add(arch() & (q == 2), ['bfe4a0', 'a4d480', 'd4eeb8'], shards(80, 19))
    w.add(arch() & (q == 3), ['f0913a', 'f7b04a', 'e2742c'], shards(80, 19))
    w.add(star(74, 46, 15, 12, .66), 'f58a1f', fine=True)
    w.add(ell(74, 46, 8, 8), 'fff0a0', fine=True)
    for k in range(3):
        c, s = math.cos(k * math.pi / 3 + math.pi / 2), math.sin(k * math.pi / 3 + math.pi / 2)
        w.dot(stroke(2.2, (30 - 13 * c, 46 - 13 * s), (30 + 13 * c, 46 + 13 * s)), '3a7ac0')
        for t in (-1, 1):
            for g in (.6, -.6):
                d = math.atan2(t * s, t * c) + g
                w.dot(stroke(1.8, (30 + t * 7 * c, 46 + t * 7 * s), (30 + t * 7 * c + 5 * math.cos(d), 46 + t * 7 * s + 5 * math.sin(d))), '3a7ac0')
    w.add((Y > 122) & (q == 2), ['7a4a26', '8f5a2e'], X // 12)
    for x in (14, 28, 42):
        w.dot(stroke(1.8, (x, 122), (x, 108)), '3f9b4a')
        leaf(w, x, 113, -8, -8, '5fb648')
        leaf(w, x, 111, 8, -9, '78c24f')
        w.dot(ell(x, 130, 1.8, 2.4), 'ffe0a0')
    for x, a in ((62, -6), (75, 0), (88, 6)):
        ear(w, x, 152, .78, a, rows=5, long=34)
    w.add(ell(52, 77, 17, 17), 'f7c04a')
    w.add(ell(52, 77, 14, 14) & (X < 51.5), ['ffe04d', 'fff0a0'], rays(52, 77, 12), fine=True)
    w.add(ell(52, 77, 14, 14) & (X > 51.5), '2b2f86', fine=True)
    w.add(star(59, 73, 4.4), 'fff0a0', fine=.8)
    w.add(star(57, 83, 3.6), 'fff0a0', fine=.8)
    return w
