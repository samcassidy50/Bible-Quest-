"""gen-137 Ten Brothers Go to Egypt, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph’s brothers bow down to him, and do not know who he is.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    palace(w, 100)
    throne(w, 52, 46, .72)
    figure(w, 52, 46, 'joseph-egypt', .72, 'flat')
    for x, y, a, f in ((22, 116, 'dan', 1), (82, 116, 'levi', -1), (24, 131, 'judah', 1), (80, 131, 'simeon', -1), (28, 147, 'reuben', 1), (76, 147, 'asher', -1)):
        bowing(w, x, y, a, .56, f)
    return w
