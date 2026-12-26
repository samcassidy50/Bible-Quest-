"""gen-135 Ruler over Egypt, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph rides through Egypt in Pharaoh’s second chariot: “Bow down!”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 50, 95))
    day(w, 52, 40, GOLDEN, (34, 58))
    pyramid(w, 82, 82, 20)
    palm(w, 12, 90, .9, -3)
    hills(w, 82, SAND, 7, 50, 3)
    figure(w, 29, 68, 'joseph-egypt', .72, arms=((-20, 0), (18, 34)), look=2)
    horse(w, 71, 124, .8)
    chariot(w, 29, 126, 1.05)
    w.add(under((-4, 126), (52, 125), (108, 126)), ['d8aa68', 'c89a58', 'e4b87a'], shards(70, 9))
    bowing(w, 24, 146, 'egyptian', .56, 1)
    bowing(w, 82, 146, 'egyptian-wife', .56, -1)
    return w
