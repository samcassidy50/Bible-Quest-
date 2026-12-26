"""gen-133 Seven Good Years, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Fourteen years in a ring: seven golden, seven bare.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 74, 95))
    w.add(arch(), ['24509a', '1f4488', '2f5fae', '35308a'], rays(52, 74, 20, (56,)))
    d = rays(52, 74, 14)
    w.add(ell(52, 74, 46, 46), 'f7c04a')
    w.add(ell(52, 74, 43, 43) & (X >= 51.9), ['9ad84a', '6db442', '86c74a'], d)
    w.add(ell(52, 74, 43, 43) & (X < 51.9), ['c89a68', 'a87a50', 'b88a5c'], d)
    for k in range(14):
        a = (k + .5) / 14 * 360
        good = k < 7
        t = At(52, 74, 1, 1, a)
        x, y = t.p(0, -22)
        ear(w, x, y, .5 if good else .42, a, ('f7c04a', 'ffd86a') if good else ('8a7858', '7a684c'), 'b9962e' if good else '6a5a40', 4 if good else 3, 3)
    glory(w, 52, 74, 20, 14)
    return w
