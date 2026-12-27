"""gen-005 Made in God's Image, option B"""

import math

import numpy as np

from ..glass import *
from ..nature import *
from ..people import *

IDEA = "Hand in hand, seen from behind, the man and woman look out over everything they are given to care for."
STATUS = 'option'  # not chosen; kept in case the user wants it


def scene() -> Win:
    w = Win((52, 26, 112))
    w.add(arch(), ['ffe27a', 'fbc64a', 'fff0b0', 'ffd86a'], rays(52, 26, 24, (30, 56)), pick=lambda c: c % 1000 + c // 1000)
    w.add(ell(52, 26, 12, 12), ['fffdf0', 'fff6c8'], rays(52, 26, 8))
    w.add(under((-4, 74), (18, 64), (36, 70), (60, 74), (84, 62), (108, 70)), ['8fb8d8', '7aa4cc', 'a4c8e0'], shards(70, 5))
    w.add(under((-4, 84), (30, 80), (60, 85), (108, 80)), ['2b99bd', '46b3cc', '1f7fa8'], waves(6, 1.5, 34, 20))
    w.add(under((-4, 94), (24, 90), (52, 94), (80, 89), (108, 93)), ['86c74a', '6db442', 'a3d656'], shards(70, 17))
    for x, y in ((22, 40), (83, 42)):  # birds, far off
        w.add(blob((x - 9, y - 4), (x - 3, y - 4), (x, y), (x + 3, y - 4), (x + 9, y - 4), (x + 2, y + 4), (x - 2, y + 4)), 'ffffff', fine=True)
    # arms first, so that they come out from behind the backs
    for s, sk in ((-1, CAST['adam']['robe'][0]), (1, CAST['eve']['robe'][0])):
        w.add(blob((52 + s * 13, 88), (52 + s * 8, 98), (52 - s * 1, 105), (52 - s * 1, 113), (52 + s * 6, 114), (52 + s * 16, 106), (52 + s * 20, 90)), sk)
        w.add(blob((52 + s * 30, 88), (52 + s * 38, 94), (52 + s * 41, 110), (52 + s * 38, 128), (52 + s * 31, 128), (52 + s * 31, 108)), sk)
    for who, cx, top in (('adam', 30, 55), ('eve', 74, 60)):
        p = CAST[who]
        w.add(blob((cx - 6, top + 15), (cx + 6, top + 15), (cx + 5, top + 29), (cx - 5, top + 29)), p['shade'], fine=True)
        w.add(blob((cx - 14, top + 29), (cx - 5, top + 24), (cx + 5, top + 24), (cx + 14, top + 29), (cx + 12, top + 50), (cx + 12, 132), (cx - 12, 132), (cx - 12, top + 50)), p['robe'], X // 60)
        if who == 'eve':
            w.add(blob((cx, top - 5), (cx + 10, top), (cx + 13, top + 18), (cx + 12, top + 38), (cx, top + 43), (cx - 12, top + 38), (cx - 13, top + 18), (cx - 10, top)), p['hair'], (X - cx + 80) // 7)
        else:
            w.add(blob((cx, top - 4), (cx + 10, top), (cx + 11, top + 12), (cx + 6, top + 20), (cx - 6, top + 20), (cx - 11, top + 12), (cx - 10, top)), p['hair'], (X - cx + 80) // 7)
    bush = under((-4, 116), (10, 113), (24, 118), (38, 116), (52, 122), (66, 116), (80, 119), (94, 113), (108, 116))
    w.add(bush, ['3f9b4a', '2f7f3f', '5fb648', '2a6e44'], shards(130, 6))
    for x, y, c in ((11, 126, 'ffd447'), (34, 128, 'f08fc0'), (71, 128, 'ffd447'), (93, 126, 'e8372f'), (22, 140, 'e8372f'), (52, 137, 'ffd447'), (82, 140, 'f08fc0')):
        flower(w, x, y, c)
    return w
