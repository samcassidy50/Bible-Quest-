"""jhn-093 Blood and Water, option C"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Just as the Scriptures said: “Not one of His bones will be broken.”'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 60, 84))
    sky(w, ('1f5a5a', '2a6a68', '184c4e', '347a76'), 52, -10)
    light(w, 52, -4, 120, 84, 9)
    w.add(under((-4, 116), (108, 116)), ['8a6a4a', '7a5c40', '9a7a58'], bricks(11, 28))
    w.add(poly([(20, 64), (84, 64), (84, 112), (20, 112)]), ['fff6dc', 'fbecc4'], X // 21.5)
    for y in (73, 81, 89, 97, 105):
        for a, b in ((26, 46), (56, 78)):
            w.dot(stroke(1.1, (a, y), ((a + b) / 2, y + .8), (b - (y // 3) % 5, y)), '8a6a4a')
    for x in (16, 88):
        w.add(poly([(x - 5, 58), (x + 5, 58), (x + 5, 118), (x - 5, 118)]), ['c8883c', 'd89a4c'], Y // 15)
        for y in (55, 121):
            w.add(ell(x, y, 4.6, 5), '8a5a2e', fine=True)
    spear(w, 10, 137, 88, 134)
    return w
