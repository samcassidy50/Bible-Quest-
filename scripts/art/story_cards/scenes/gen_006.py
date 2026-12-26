"""gen-006 God Rests"""

from ..glass import *
from ..nature import *
from ..people import *

IDEA = 'The work is finished. In the quiet, light from above gives the first man, made from dust, his breath.'
STATUS = 'draft'  # 'approved' once the user has said yes to this window


def scene() -> Win:
    w = Win((52, 10, 105))
    # Seven rays, for the seventh day.
    sky = rays(52, 4, 14, (40, 70))
    w.add(arch(), ['ffd88a', 'f3b6a0', 'ffe9b0', 'c9a4c8'], sky, pick=lambda c: c % 1000 + c // 1000)
    w.add(under((-4, 92), (24, 84), (52, 80), (80, 84), (108, 92)), ['b08ab0', 'c49ab4', '9c7ca8'], shards(40, 5))
    # Mist coming up from the bare ground.
    for y, cols in ((94, ['f2ecf0', 'dfe4ee']), (104, ['cfdbe8', 'e6e8f0'])):
        w.add(under((-4, y), (16, y - 5), (36, y + 1), (56, y - 4), (76, y + 1), (92, y - 4), (108, y)), cols, X // 24)
    ground = under((-4, 118), (20, 113), (52, 108), (84, 113), (108, 118))
    w.add(ground, ['a8662f', '8f5426', 'c07c40', '9a5c2a'], shards(60, 12))
    # The breath of life: a path of light down to him.
    w.add(poly([(49, -4), (55, -4), (84, 108), (20, 108)]), ['fffdf0', 'ffe98a', 'fff3c0'], rays(52, -8, 60), pick=lambda c: c)
    # He rises out of the dust he was made from.
    w.add(blob((32, 136), (33, 108), (42, 97), (62, 97), (71, 108), (72, 136)), CAST['adam']['robe'])
    for s in (-1, 1):
        w.add(blob(*[(52 + s * x, y) for x, y in ((14, 102), (21, 105), (25, 120), (24, 138), (15, 138), (16, 120))]), CAST['adam']['robe'])
    head(w, 52, 74, 'adam')
    w.add(under((-4, 134), (18, 128), (36, 132), (52, 126), (70, 132), (88, 127), (108, 133)), ['8f5426', '7a4520', 'a8662f'], shards(70, 31))
    return w
