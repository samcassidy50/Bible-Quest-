"""gen-141 Judah’s Promise, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The last grain is gone, and there are little children to feed.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    day(w, 52, 28, ('f0b86a', 'e8a05a', 'ffd88a', 'd88a5a'), (30, 52))
    hills(w, 84, ['c89a68', 'b88a5a', 'd8aa78'], 7, 60, 3)
    tent(w, 84, 96, .8)
    figure(w, 30, 62, 'jacob', .72, 'sad', arms=((-6, 46), (18, 30)), look=2)
    figure(w, 66, 66, 'dan', .66, 'sad', arms=((-16, 34), (6, 46)), look=-2)
    figure(w, 18, 100, 'child-2', .46, 'sad')
    figure(w, 86, 102, 'child-1', .46, 'sad')
    figure(w, 70, 106, 'child-3', .42, 'sad')
    basket(w, 42, 144, 1.5, False)
    w.add(ell(42, 126, 21, 5), '4a3020', fine=True)
    for x in (36, 42, 47):
        w.dot(ell(x, 127, 1.3, 1), 'f7c94a')
    return w
