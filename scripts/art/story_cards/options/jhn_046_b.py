"""jhn-046 Before Abraham, I Am, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'They pick up stones, but He is not there: only the open door, full of light.'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 70, 84))
    wall(w, ('4a5a8a', '42507c', '546698'), 13, 22)
    w.add(under((-4, 118), (108, 118)), ['39456c', '434f78', '303a5e'], bricks(10, 26))
    w.add(poly([(32, 62), (72, 62), (72, 120), (32, 120)]) | ell(52, 62, 20, 20), ['e8d8b0', 'd8c498'], rays(52, 80, 18), fine=True)
    w.add(poly([(37, 62), (67, 62), (67, 120), (37, 120)]) | ell(52, 62, 15, 15), ['fffdf0', 'ffe98a', 'fff3c0'], rays(52, 20, 44), pick=lambda c: c)
    w.add(poly([(37, 120), (67, 120), (76, 156), (28, 156)]), ['ffe98a', 'fff3c0', 'ffd86a'], rays(52, 80, 40), pick=lambda c: c)
    for x, y, who, a, b, lk in ((18, 76, 'pharisee', (-6, 42), (20, 30), 3), (86, 76, 'pharisee-2', (-20, 30), (6, 42), -3)):
        figure(w, x, y, who, .84, 'open', 76, arms=(a, b), look=lk)
        k = 1 if lk > 0 else -1
        rock(w, x + k * 17.5, y + 27.5, 7.5)
        w.add(ell(x + k * 17, y + 28, 4.6, 3.8), CAST[who]['skin'], var=.02, fine=1.0)
    return w
