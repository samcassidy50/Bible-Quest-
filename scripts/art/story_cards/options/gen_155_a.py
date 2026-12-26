"""gen-155 Together Again, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph hugs his father, after all those years.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 90))
    day(w, 52, 40, GOLDEN, (36, 60))
    hills(w, 92, ['a3d656', '86c74a', '6db442'], 17, 60, 3)
    chariot(w, 13, 112, .8, 1)
    hug(w, 39, 62, 'joseph-egypt', 'jacob', 1.0, 1, drop=4)
    for x, y in ((37, 67.5), (47, 67.5), (67, 71)):
        w.dot(ell(x, y, 1.2, 2), '4aa8e0')
    return w
