"""jhn-082 Jesus Prays"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'At night a prayer goes up from the house where the friends are, and heaven’s light shines down on it.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 50, 86))
    night(w, 52, 96, 0, 3, 62, ('1f1f58', '2b2a70', '3a2f7e', '242866'))
    light(w, 50, -5, 92, 46, 8)
    for x, y, r in ((26, 40, 3.2), (15, 62, 2.6), (26, 76, 2.2), (78, 38, 2.8), (88, 62, 3.2), (76, 74, 2.2)):
        w.dot(star(x, y, r), 'fff0a0')
    hills(w, 112, ['3a4a7a', '2f3f6c', '465888'], 7, 50, 3)
    w.add(box(20, 92, 84, 138), ['d8b078', 'c8a068', 'e4c08c', 'b89058'], bricks(11, 17))
    w.add(box(16, 85, 88, 94), ['e8c890', 'd8b47c'], X // 19)
    w.add(blob((29, 114), (29, 105), (35, 100), (41, 105), (41, 114)), 'ffd05a', fine=True)
    w.add(box(44, 104, 60, 138) | ell(52, 105, 8, 8), ['ffe98a', 'ffd05a'], Y // 17)
    w.add(blob((63, 114), (63, 105), (69, 100), (75, 105), (75, 114)), 'ffd05a', fine=True)
    w.add(under((-4, 138), (52, 135), (108, 138)), ['4a4a78', '3e3e68'], X // 22)
    w.add(poly([(44, 136), (60, 136), (72, 156), (32, 156)]), ['ffe98a', 'fff3c0'], X // 14)
    olive(w, 98, 142, .66)
    olive(w, 6, 142, .6)
    return w
