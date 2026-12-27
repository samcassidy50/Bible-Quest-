"""gen-130 Pharaoh’s Dreams, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Seven fat cows, and seven thin ones, come up out of the Nile.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 30, 95))
    night(w, 47, 28, 0)
    w.add(ell(52, 26, 10, 10) & ~ell(57, 23, 8, 8), 'f4f1dc', fine=True)
    for x, y in ((24, 40), (36, 24), (70, 22), (82, 42), (12, 58), (92, 60)):
        w.add(star(x, y, 4), 'fff0a0', fine=1.0)
    hills(w, 58, ['3f7f5a', '4a8a5a', '357050'], 9, 50, 3)
    w.add(under((-4, 74), (52, 70), (108, 74)), ['2486c2', '3aa0cf', '1d6fae'], waves(8, 2, 38, 22))
    w.add(under((-4, 92), (52, 90), (108, 92)), ['c8b060', 'b89c50', 'd8c070'], shards(80, 9))
    for x, y in ((13, 83), (38, 81), (63, 81), (88, 83), (24, 101), (50, 100), (76, 101)):
        cow(w, x, y, .4)
    for x, y in ((13, 123), (38, 121), (63, 121), (88, 123), (24, 144), (50, 143), (76, 144)):
        cow(w, x, y, .4, 1, ('a89a94', 'b8aaa4', '988a84'), thin=True)
    return w
