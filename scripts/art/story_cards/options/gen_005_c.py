"""gen-005 Made in God's Image, option C"""

from ..glass import *
from ..nature import *
from ..people import *

IDEA = 'Trusted with every living thing: a lamb, a bird and the fish close round the man and woman.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((26, 30, 118))
    w.add(arch(), ['8fd3ec', 'bfe9f5', '6fbfe4', 'fff0b0'], rays(8, 18, 40, (38, 62, 86)), pick=lambda c: c % 1000 + c // 1000)
    w.add(under((-4, 82), (24, 74), (52, 80), (80, 70), (108, 78)), ['a3d656', '86c74a', '6db442'], shards(60, 17))
    for who, cx, cy in (('adam', 69, 48), ('eve', 32, 62)):
        w.add(blob((cx - 21, cy + 56), (cx - 19, cy + 26), (cx - 6, cy + 17), (cx + 6, cy + 17), (cx + 19, cy + 26), (cx + 21, cy + 56)), CAST[who]['robe'])
        head(w, cx, cy, who)
    # bird on his shoulder
    w.add(blob((86, 60), (91, 58), (95, 63), (95, 72), (90, 80), (84, 76), (82, 67)), 'e8372f')
    w.add(blob((91, 65), (97, 68), (96, 82), (91, 76)), 'a82430', fine=True)
    w.add(poly([(83, 61), (78, 64), (83, 66)]), 'f7a823', fine=True)
    w.dot(ell(87, 63, 1.6, 1.6), 'fff8ea')
    w.dot(ell(86.7, 63, .9, .9), '17121f')
    bush = under((-4, 98), (10, 92), (26, 97), (42, 93), (58, 97), (74, 91), (90, 95), (108, 90))
    w.add(bush, ['3f9b4a', '2f7f3f', '5fb648', '2a6e44'], shards(130, 6))
    for x, y, c in ((12, 102, 'f08fc0'), (92, 104, 'ffd447'), (16, 121, 'ffd447'), (89, 122, 'f08fc0')):
        flower(w, x, y, c)
    # lamb, looking at us
    for x in (43, 61):
        w.add(blob((x - 3, 118), (x + 3, 118), (x + 3, 131), (x - 3, 131)), '5b4636')
    w.add(ell(52, 113, 18, 11) | ell(41, 107, 9, 8) | ell(63, 107, 9, 8) | ell(52, 101, 13, 8), ['fff8ea', 'f0e4cf', 'ffffff'], shards(150, 5))
    for s in (-1, 1):
        w.add(blob((52 + s * 7, 103), (52 + s * 15, 102), (52 + s * 15, 107), (52 + s * 8, 108)), '8a6b52')
    w.add(blob((44, 101), (52, 97), (60, 101), (58, 112), (52, 117), (46, 112)), '6b5240')
    for x in (48.5, 55.5):
        w.dot(ell(x, 106, 1.5, 1.8), '17121f')
        w.dot((X == int(x - .5)) & (Y == 104), 'fff8ea')
    w.dot((Y == 112) & (abs(X - 51.5) < 2), 'e8a0a0')
    w.add(under((-4, 132), (24, 129), (52, 133), (80, 129), (108, 132)), ['2486c2', '3aa0cf', '1d6fae'], waves(9, 1.5, 40, 24))
    for x, c, s in ((24, 'f7a823', 1), (80, 'f25c54', -1)):
        w.add(ell(x, 141, 7, 4.8) | poly([(x - s * 5, 141), (x - s * 12, 135.5), (x - s * 12, 146.5)]), c, fine=True)
        w.dot(ell(x + s * 3.5, 140, 1.1, 1.1), '17121f')
    return w
