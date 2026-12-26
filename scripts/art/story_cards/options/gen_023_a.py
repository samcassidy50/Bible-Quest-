"""gen-023 Water Everywhere, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Nothing but water, higher than the mountains, and one small ark on top of it.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 90))
    w.add(arch(), ['8a94b4', 'a0aac8', '7480a4', 'b8c0d8'], shards(34, 14))
    light(w, 60, -4, 60, 40)
    ark(w, 54, 64, .52)
    sea(w, 60, ['3aa0cf', '2486c2', '5bbbe0'], 8, 0, 3)
    w.add(under((-4, 80), (24, 77), (52, 81), (80, 77), (108, 80)), ['1d6fae', '2486c2'], waves(9, 2, 38, 24))
    w.add(poly([(-6, 150), (20, 98), (36, 122), (54, 92), (76, 124), (88, 104), (112, 150)]), ['2f5a8a', '26507c', '3a6898'], shards(70, 5))
    w.add(poly([(13, 112), (20, 98), (28, 110), (20, 114)]) | poly([(46, 106), (54, 92), (63, 106), (54, 110)]) | poly([(82, 112), (88, 104), (94, 113), (88, 116)]), '8ab4d4', fine=True)
    for x, y, c, f in ((36, 100, 'f7a823', 1), (74, 104, 'f25c54', -1), (14, 128, 'ffd447', 1), (66, 136, 'c58af0', -1), (92, 134, 'f7a823', -1)):
        w.add(ell(x, y, 5, 3.4) | poly([(x - f * 3.6, y), (x - f * 9, y - 4), (x - f * 9, y + 4)]), c, fine=1.0)
        w.dot(ell(x + f * 2.6, y - .7, .8, .8), '17121f')
    return w
