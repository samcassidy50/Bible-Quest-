"""gen-010 Hiding from God, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Where are you?” Two pairs of eyes in the dark leaves, and the light coming down the path.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 34, 84))
    w.add(arch(), ['ffd447', 'fff0b0', 'f7a823', 'ffe27a'], rays(52, 40, 24, (18, 36)), pick=lambda c: c // 1000 + c % 1000 % 2)
    w.add(ell(52, 40, 12, 12), 'fffdf0')
    w.add(under((-4, 74), (52, 68), (108, 74)), ['2f7f6a', '27685e', '3f9b7a'], shards(60, 3))
    w.add(poly([(47, 70), (57, 70), (80, 150), (26, 150)]), ['ffe98a', 'fff3c0', 'ffd86a'], Y // 12)
    for x, wide in ((14, 6), (90, 6)):
        w.add(poly([(x - wide, -5), (x + wide, -5), (x + wide + 1, 110), (x - wide - 1, 110)]), ['4a3050', '5c3a52', '3c2848'], bricks(17, 200))
    w.add(ell(8, 20, 28, 20) | ell(98, 20, 28, 20), DARK_LEAVES, shards(110, 13))
    for k, x in ((-1, 20), (1, 85)):
        w.add(ell(x, 112, 28, 24) | ell(x + k * 6, 140, 34, 22) | ell(x - k * 8, 126, 20, 18), DARK_LEAVES, shards(130, 6 + k))
    for x, y, c in ((20, 108, 'b9774a'), (85, 112, 'c98757')):
        w.add(ell(x, y, 11, 7), c, var=.02, fine=True)
        for q in (-4.5, 4.5):
            w.dot(ell(x + q, y, 2.6, 3), 'fffdf0')
            w.dot(ell(x + q + (1 if x < 50 else -1), y - .6, 1.4, 1.7), '2a1a16')
    return w
