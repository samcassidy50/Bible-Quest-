"""gen-011 Thorns and Thistles"""

from ..glass import *
from ..nature import *
from ..people import *

IDEA = 'Now the ground grows thorns, and the man must work hard for his bread.'
STATUS = 'draft'  # 'approved' once the user has said yes to this window


def scene() -> Win:
    w = Win((26, 44, 88))
    w.add(arch(), ['f0a050', 'e8804a', 'f7c06a', 'c8604a'], rays(24, 46, 20, (34, 60)), pick=lambda c: c % 1000 + c // 1000)
    w.add(ell(24, 46, 10, 10), 'fff0a8')
    w.add(under((-4, 84), (24, 78), (56, 86), (84, 80), (108, 86)), ['a87a4a', '946a3e', 'bc8c58'], shards(44, 7))
    w.add(under((-4, 104), (30, 98), (64, 104), (108, 98)), ['7a4a2a', '8a5630', '6a3e24'], bricks(9, 26, -.08))
    # The man in his fig leaves, with a hoe.
    w.add(blob((20, 134), (22, 104), (32, 92), (50, 92), (60, 104), (62, 134)), ['5a8a3a', '4a7a34', '6e9c44'], shards(90, 15))
    w.add(poly([(69, 48), (74, 48), (74, 136), (69, 136)]), 'c98d4a')
    w.add(blob((70, 44), (86, 44), (96, 52), (92, 57), (82, 52), (70, 53)), ['8a92a4', 'a4acbc'], X // 14)
    head(w, 41, 72, 'adam', 'sad')
    w.add(blob((52, 104), (60, 108), (66, 100), (76, 94), (79, 100), (72, 108), (62, 118), (52, 116)), CAST['adam']['skin'], var=.02)
    # Brambles, with thorns, and purple thistles.
    w.add(under((-4, 128), (14, 122), (34, 128), (54, 124), (76, 129), (92, 122), (108, 128)), ['4a3a34', '5a463a', '3e302e'], shards(60, 19))
    for pts in ([(-4, 146), (10, 130), (26, 134), (40, 146)], [(34, 148), (48, 134), (64, 138), (76, 149)], [(64, 144), (80, 134), (94, 138), (108, 130)]):
        line = smooth(pts, False)
        w.add(poly(line + [(x, y + 4) for x, y in reversed(line)]), '7f9a4a', fine=True)
        for i in range(9, len(line) - 6, 15):
            x, y = line[i]
            w.dot(poly([(x - 2, y + 1), (x + 2, y + 1), (x + 1, y - 5)]), 'c8d88a')
    for x, y in ((12, 116), (90, 112), (56, 126)):
        w.add(poly([(x - 1.5, y + 5), (x + 1.5, y + 5), (x + 1.5, y + 20), (x - 1.5, y + 20)]), '7f9a4a', fine=True)
        w.add(poly([(x - 7, y - 8), (x - 3, y - 3), (x, y - 10), (x + 3, y - 3), (x + 7, y - 8), (x + 5, y + 2), (x - 5, y + 2)]), 'b45ad0', fine=True)
        w.add(ell(x, y + 4, 5.5, 4.5), '6e9c44', fine=True)
    return w
