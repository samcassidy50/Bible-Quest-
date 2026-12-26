"""gen-010 Hiding from God"""

from ..glass import *
from ..nature import *
from ..people import *

IDEA = 'The man and the woman hide among the trees, but the light still comes to find them.'
STATUS = 'draft'  # 'approved' once the user has said yes to this window


def scene() -> Win:
    w = Win((52, 14, 84))
    # Evening light between the trunks: God comes looking for them.
    w.add(arch(), ['ffd447', 'fff0b0', 'f7a823', 'ffe27a'], rays(52, -6, 26, (52, 90)))
    w.add(under((-4, 104), (52, 98), (108, 104)), ['2f7f6a', '27685e', '3f9b7a'], shards(50, 3))
    for x, wide in ((10, 8), (94, 8)):
        w.add(poly([(x - wide, -5), (x + wide, -5), (x + wide + 1, 155), (x - wide - 1, 155)]), ['4a3050', '5c3a52', '3c2848'], bricks(17, 200))
    for who, cx, cy in (('adam', 30, 74), ('eve', 74, 76)):
        w.add(blob((cx - 18, cy + 42), (cx - 17, cy + 26), (cx - 6, cy + 18), (cx + 6, cy + 18), (cx + 17, cy + 26), (cx + 18, cy + 42)), CAST[who]['robe'])
        head(w, cx, cy, who, 'sad')
    # Leaves above, and a dark bush they crouch behind.
    w.add(ell(8, 26, 30, 22) | ell(96, 26, 30, 22) | ell(24, 8, 24, 12) | ell(80, 8, 24, 12), DARK_LEAVES, shards(100, 13))
    w.add(under((-4, 104), (10, 96), (24, 103), (40, 98), (52, 106), (64, 100), (80, 104), (94, 97), (108, 104)), DARK_LEAVES, shards(110, 6))
    for x, y, dx, dy in ((22, 134, -10, -16), (28, 136, 4, -20), (34, 134, 14, -13), (70, 134, -14, -13), (76, 136, -3, -20), (82, 134, 11, -16)):
        leaf(w, x, y, dx, dy, '5fb648')
    return w
