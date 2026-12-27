"""gen-119 Into the Pit, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Here comes the dreamer!” Joseph finds his brothers, but they are not glad to see him.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((82, 34, 95))
    day(w, 82, 34, ('bfe9f5', 'fff3cf', '8fd3ec', 'ffe9a0'), (34, 56))
    hills(w, 74, ['b8c866', 'a3b856', 'c8d878'], 17, 60, 4)
    sheep(w, 20, 82, .42)
    sheep(w, 86, 80, .42, -1)
    sheep(w, 74, 90, .42)
    hills(w, 92, ['8fa84a', '7a9440', 'a3b856'], 5, 60, 3, 2)
    w.add(blob((48, 76), (56, 76), (58, 92), (72, 122), (32, 122), (46, 92)), ['f0d8a0', 'e4c88c'], Y // 9)
    figure(w, 52, 60, 'joseph', .5, arms=((-5, 46), (20, 2)))
    for x, y, a, s in ((14, 98, 'dan', .74), (90, 98, 'levi', .74), (36, 108, 'simeon', .78), (68, 110, 'gad', .78)):
        back(w, x, y, a, s)
    return w
