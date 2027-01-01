"""jhn-042 The Light of the World"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = '“Whoever follows Me will not walk in the dark.” A mother and child follow the light.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 44, 70))
    w.add(arch(), ['14193c', '1c2450', '10142f', '242a5c'], rays(52, 46, 24, (34, 58, 84)))
    for k in (-1, 1):
        w.add(blob(*[(52 + k * a, b) for a, b in ((8, 92), (22, 78), (44, 70), (62, 74), (62, 160), (30, 160))]), ['1a2f3e', '22394a', '142632'], shards(60, 5 + k))
    w.add(poly([(48, 60), (56, 60), (86, 156), (18, 156)]), ['ffe98a', 'fff3c0', 'ffd86a', 'fffdf0'], rays(52, 46, 44) + 100 * ((Y + 2) // 19).astype(int), pick=lambda c: c)
    w.add(star(52, 46, 38, 8, .46), ['ffd86a', 'ffe98a'], rays(52, 46, 16), pick=lambda c: c)
    w.add(ell(52, 46, 14, 14), 'fffdf0')
    walker(w, 43, 92, 'c-woman', .56)
    walker(w, 64, 108, 'child-3', .42)
    return w
