"""gen-006 God Rests, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Six days of making, and in the middle the seventh, blessed and shining.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 72, 100))
    w.add(arch(), ['5a3a86', '6a4a96', '4a2f7a', '7a5aa4'], rays(52, 72, 24, (30, 56)))
    def ring(cx, cy, cols, cut=None):
        m = ell(cx, cy, 17, 17)
        w.add(ell(cx, cy, 19.5, 19.5), 'f7c04a')
        w.add(m, cols, cut, fine=True)
        return m
    m = ring(52, 26, ['ffe98a'])
    w.add(m & (X > 51.5), ['2b2f86'], fine=True)
    m = ring(85, 53, ['bfe9f5'])
    w.add(m & (Y < 47), ['2b6fc2', '3d8ad6'], waves(5, 1.4, 16, 11), fine=True)
    w.add(m & (Y > 59), ['1f7fa8', '2b99bd'], waves(5, 1.4, 16, 11), fine=True)
    m = ring(85, 96, ['d8f3f4'])
    w.add(m & (Y > 104), '8a5a2e', fine=True)
    trunk(w, 85, 94, 106, 1.8)
    crown(w, 85, 91, 8, panes=150)
    m = ring(52, 122, ['35308a'])
    w.add(star(47, 121, 9, 10, .66), 'f58a1f', fine=1.0)
    w.add(ell(47, 121, 5, 5), 'ffe04d', fine=1.0)
    w.add(ell(60, 117, 6, 6) & ~ell(57, 115, 5.2, 5.2), 'f4f1dc', fine=1.0)
    for x, y in ((52, 111), (59, 129)):
        w.add(star(x, y, 3.6), 'fff0a0', fine=.7)
    m = ring(19, 96, ['8fd3ec'])
    w.add(m & (Y > 97), ['1d6fae', '2486c2'], waves(6, 1.4, 16, 13), fine=True)
    bird(w, 19, 89, .42)
    w.add(ell(18, 105, 6, 4) | poly([(13, 105), (7, 101), (7, 109)]), 'f7a823', fine=1.0)
    w.dot(ell(21, 104, .9, .9), '17121f')
    m = ring(19, 53, ['ffe9b0'])
    w.add(m & (Y > 60), ['6db442', '86c74a'], X // 9, fine=True)
    lion(w, 20, 65, .34)
    w.add(ell(52, 74, 24, 24), ['ffd86a', 'fff0b0'], rays(52, 74, 14), pick=lambda c: c)
    w.add(ell(52, 74, 13, 13), 'fffdf0')
    return w
