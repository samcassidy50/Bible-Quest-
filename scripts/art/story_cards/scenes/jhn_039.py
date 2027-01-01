"""jhn-039 Rivers of Living Water"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = '“Is anyone thirsty? Come to Me and drink!” Living water flows, enough for everyone.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 34, 95))
    w.add(arch(), ['bfeadf', 'e8f7c8', '9adcd0', 'd4f2d8'], rays(52, 26, 24, (40, 64)), pick=lambda c: c % 1000 + c // 1000)
    hills(w, 62, ['5fb06a', '4f9e5e', '74c07a'], 6, 46, 4)
    w.add(blob((44, 44), (60, 44), (66, 62), (57, 82), (66, 104), (88, 134), (112, 160), (-8, 160), (14, 134), (38, 106), (40, 80), (38, 62)), ['2fb0d0', '4cc4e0', '1f98c0', '7ad8ec'], waves(9, 2, 38, 24))
    glory(w, 52, 34, 22, 18)
    for x, y, c in ((10, 78, 'f08fc0'), (70, 74, 'ffd447'), (28, 70, 'ffd447'), (96, 72, 'f08fc0')):
        flower(w, x, y, c)
    kneel(w, 24, 92, 'c-girl', .62, 'smile', arms=((8, 28), (16, 28)), look=2)
    w.add(ell(31.5, 108, 5.4, 2.6), '9ae4f4', fine=1.0)
    figure(w, 82, 80, 'c-young-man', .66, 'smile', 84, arms=((-24, 20), (10, 44)), look=-3)
    w.add(under((-4, 138), (30, 134), (52, 142), (76, 136), (108, 140)), ['2fb0d0', '4cc4e0', '1f98c0', '7ad8ec'], waves(9, 2, 38, 24))
    return w
