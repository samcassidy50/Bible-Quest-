"""gen-161 Crossed Hands, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“The God who has been my shepherd all my life.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 30, 95))
    night(w, 52, 28, 0)
    hills(w, 82, ['3f6a5a', '35594e', '4a7a66'], 7, 50, 3)
    light(w, 52, 28, 156, 84, 9)
    glory(w, 52, 28, 23, 20)
    w.add(blob((44, 80), (60, 80), (48, 98), (58, 118), (82, 156), (22, 156), (42, 122), (34, 100)), ['fff0c8', 'f7e4b4', 'e8d09c'], Y // 10)
    back(w, 52, 88, 'jacob', .56)
    sheep(w, 20, 118, .6)
    sheep(w, 86, 118, .6, -1)
    sheep(w, 18, 146, .66)
    sheep(w, 86, 146, .66, -1)
    for x, y in ((17, 58), (24, 38), (80, 38), (87, 58)):
        w.add(star(x, y, 4.4), 'fff0a0', fine=1.0)
    return w
