"""jhn-092 It Is Finished, option C"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“It is finished!” His mother, three other women and John stand near, and the light breaks through.'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 30, 86))
    sky(w, ('2f3a5e', '3c4a72', '263052', '485a84'), 52, -10)
    light(w, 52, -4, 92, 60, 9, ('fffdf0', 'ffe98a', 'fff3c0', 'ffd86a'))
    w.add(under((-4, 100), (30, 86), (52, 80), (74, 86), (108, 100)), ['5a6a4a', '4c5c40', '687a56'], shards(60, 6))
    cross(w, 52, 84, .62, True, '4a2e24')
    w.add(under((-4, 122), (52, 116), (108, 122)), ['3e4c3c', '344234', '485846'], shards(50, 3))
    for x, y, a in ((14, 114, 'mary-clopas'), (90, 114, 'mary-magdalene'), (32, 109, 'mary-sister')):
        back(w, x, y, a, .66)
    back(w, 72, 108, 'john', .7)
    back(w, 53, 111, 'mary-mother', .68)
    return w
