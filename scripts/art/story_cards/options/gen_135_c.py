"""gen-135 Ruler over Egypt, option C"""

import math

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Fine linen and a chain of gold: Pharaoh sets Joseph over all of Egypt.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 50, 95))
    palace(w, 120)
    light(w, 38, -4, 142, 64)
    figure(w, 78, 62, 'pharaoh', .82, arms=((-24, 24), (6, 46)), look=-2)
    figure(w, 36, 66, 'joseph-egypt', .86, arms=((-6, 48), (6, 48)))
    for k in range(9):
        a = math.pi * (k / 8)
        w.add(ell(36 + 15 * math.cos(a), 87 + 19 * math.sin(a), 2.9, 2.9), GOLD, fine=1.0)
    w.add(ell(36, 109, 5, 5), 'ffe27a', fine=1.0)
    return w
