"""gen-159 Bury Me with My Fathers, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'At the head of his bed, Israel bows and worships God.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 34, 92))
    night(w, 52, 28, 0)
    for x, y in ((16, 60), (24, 38), (80, 38), (88, 60), (13, 82), (91, 82)):
        w.add(star(x, y, 4.4), 'fff0a0', fine=1.0)
    w.add(under((-4, 112), (52, 112), (108, 112)), ['5a4a6c', '4e405e', '66567a'], bricks(12, 20))
    light(w, 52, 28, 150, 74, 8)
    glory(w, 52, 28, 23, 20)
    w.add(blob((8, 156), (8, 118), (14, 112), (90, 112), (96, 118), (96, 156)), ['3d6ab0', 'e8b040', '2f5a9c'], X // 12)
    bowing(w, 52, 121, 'jacob', .92, 1)
    return w
