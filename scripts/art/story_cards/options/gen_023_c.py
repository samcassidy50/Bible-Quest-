"""gen-023 Water Everywhere, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'A hundred and fifty days and nights on the water, and God keeps them all alive.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 76, 85))
    w.add(arch(), ['8fd3ec', 'bfe9f5', '2b2f86', '1f2468'], rays(52, 72, 24, (47,)), pick=lambda c: (c % 1000 % 2) + (2 if 6 <= c % 1000 < 18 else 0))
    w.add(ell(52, 74, 47, 47), ['1d6fae', '2486c2', '185a96', '3aa0cf'], rays(52, 74, 22, (32, 40), .02))
    w.add(ell(52, 74, 31, 31), ['ffe98a', 'fff3c0', 'ffd86a'], rays(52, 74, 16))
    ark(w, 52, 92, .5)
    w.add(ell(52, 74, 31, 31) & under((-4, 90), (30, 88), (52, 91), (74, 88), (108, 90)), ['2486c2', '3aa0cf'], waves(7, 1.6, 26, 18), fine=True)
    for x, y in ((14, 130), (28, 142), (42, 134), (32, 28)):
        w.add(star(x, y, 5), 'fff0a0', fine=1.0)
    w.add(star(84, 134, 11, 12, .66), 'f58a1f', fine=1.0)
    w.add(ell(84, 134, 6, 6), 'ffe04d', fine=1.0)
    return w
