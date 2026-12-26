"""gen-009 The Tricky Serpent"""

from ..glass import *
from ..nature import *
from ..people import *

IDEA = 'The serpent winds round the tree, and a hand reaches for the fruit.'
STATUS = 'draft'  # 'approved' once the user has said yes to this window


def scene() -> Win:
    w = Win((60, 58, 82))
    w.add(arch(), ['7a5aa8', '5a4a9a', '9a6ab0', '4a3f8a'], shards(34, 11))
    w.add(under((-4, 126), (24, 120), (52, 124), (80, 120), (108, 126)), DARK_LEAVES, shards(70, 9))
    trunk(w, 42, 30, 142, 9)
    w.add(ell(48, 20, 44, 20) | ell(14, 34, 18, 14) | ell(88, 34, 18, 13), DARK_LEAVES, shards(110, 21))
    # The serpent: three coils round the trunk, then its head beside the fruit.
    skin = ['9ccc3c', 'c8dc4a', '6faa34']
    for y in (124, 102, 80):
        w.add(blob((22, y + 6), (24, y - 3), (42, y - 4), (60, y - 10), (64, y - 4), (60, y + 3), (42, y + 9), (28, y + 12)), skin, (X + 4) // 9)
    w.add(blob((56, 74), (62, 66), (58, 56), (46, 52), (44, 44), (54, 42), (66, 48), (72, 60), (68, 74), (60, 80)), skin, Y // 8)
    w.add(blob((52, 40), (42, 38), (32, 43), (26, 50), (34, 55), (46, 55), (55, 50)), 'c8dc4a', var=.02)
    w.dot(ell(40, 45, 2.4, 2.4), 'fff6c8')
    w.dot((X >= 39) & (X <= 40) & (Y >= 43) & (Y <= 46), '7a1f1f')
    w.dot((Y == 51) & (X >= 29) & (X <= 38), '3a4a1a')
    w.dot((Y == 52) & (X >= 20) & (X <= 27) | (Y == 51) & (X >= 18) & (X <= 20) | (Y == 53) & (X >= 18) & (X <= 20), 'e8372f')
    # The fruit, and the woman's hand.
    w.dot((abs(X - 82) <= 0) & (Y > 44) & (Y < 56), '7a4a26')
    w.add(ell(82, 64, 8.5, 8.5), 'f04a3a')
    w.dot(ell(79, 61, 2, 2), 'ffd8c8')
    arm = CAST['eve']['skin']
    w.add(blob((112, 122), (100, 102), (90, 90), (80, 90), (82, 100), (92, 116), (104, 134)), arm, var=.02)
    for x0, y0, x1, y1 in ((79, 92, 71, 78), (84, 90, 80, 75), (89, 91, 90, 77)):
        dx, dy = (3.4, 0) if x0 < 88 else (3.2, 1)
        w.add(blob((x0 - dx, y0), (x1 - dx, y1), (x1 + dx, y1), (x0 + dx, y0 + dy)), arm, var=.02)
    w.add(blob((76, 91), (84, 87), (93, 90), (95, 100), (88, 106), (80, 102)), arm, var=.02)
    return w
