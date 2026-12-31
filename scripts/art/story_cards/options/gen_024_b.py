"""gen-024 The Raven and the Dove, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The raven flies back and forth; the dove looks for a place to rest.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((70, 50, 85))
    day = (X + .5) > 104 - (Y + .5) * .74
    w.add(arch() & ~day, ['4a5484', '3a4470', '5a6494', '6a74a4'], shards(44, 14))
    w.add(arch() & day, ['ffe9a0', 'bfe9f5', 'ffd86a', '8fd3ec'], rays(100, 30, 26, (40, 66)), pick=lambda c: c % 1000 + c // 1000)
    bird(w, 32, 48, 1.02, -1, RAVEN, '5a5a6c', 8)
    bird(w, 70, 88, 1.02, 1, turn=8)
    sea(w, 118, high=9)
    ark(w, 24, 128, .34)
    w.add(under((-4, 128), (52, 126), (108, 128)), ['185a96', '1d6fae', '2486c2'], waves(9, 2, 38, 24, 1))
    return w
