"""gen-007 The Garden of Eden"""

from ..glass import *
from ..nature import *
from ..people import *

IDEA = 'Two trees in the middle of the garden, and one river that parts into four.'
STATUS = 'draft'  # 'approved' once the user has said yes to this window


def scene() -> Win:
    w = Win((52, 44, 98))
    w.add(arch(), ['8fd9ee', 'fbe3a0', 'b6e8f2', '74c7e6'], rays(52, 78, 18, (44,)), pick=lambda c: c % 1000 + c // 1000)
    w.add(under((-4, 82), (24, 74), (52, 78), (80, 74), (108, 82)), ['86c74a', '6db442', 'a3d656'], shards(50, 14))
    # The river out of Eden: one stream, then four.
    blue = ['2486c2', '3aa0cf', '1d6fae', '5bbbe0']
    for pts in (
        [(48, 104), (30, 106), (8, 118), (-6, 134), (-6, 114), (10, 104), (30, 97), (48, 96)],
        [(56, 104), (74, 106), (96, 118), (110, 134), (110, 114), (94, 104), (74, 97), (56, 96)],
        [(46, 100), (40, 116), (24, 134), (16, 156), (36, 156), (42, 138), (51, 120), (53, 100)],
        [(58, 100), (64, 116), (80, 134), (88, 156), (68, 156), (62, 138), (53, 120), (51, 100)],
    ):
        w.add(blob(*pts), blue, bricks(9, 200))
    w.add(blob((49, 77), (56, 78), (54, 86), (62, 97), (60, 106), (52, 110), (44, 106), (43, 97), (47, 88)), blue, Y // 9)
    # The tree of life, golden; the tree of the knowledge of good and evil, red.
    trunk(w, 24, 60, 98, 4)
    crown(w, 26, 48, 17, seed=3, fruit='ffd447')
    trunk(w, 80, 60, 98, 4)
    crown(w, 78, 48, 17, cols=['2f7f6a', '3f9b7a', '27685e', '5cb48c'], seed=8, fruit='e8372f')
    for x, y, c in ((9, 143, 'f08fc0'), (52, 141, 'ffd447'), (95, 143, 'f08fc0'), (28, 122, 'ffd447'), (77, 122, 'ffffff')):
        flower(w, x, y, c)
    return w
