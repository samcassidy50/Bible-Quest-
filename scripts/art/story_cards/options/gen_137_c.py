"""gen-137 Ten Brothers Go to Egypt, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Down the long road to Egypt with ten empty sacks.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    day(w, 74, 32, DAWN, (34, 58), 24)
    pyramid(w, 74, 70, 20)
    pyramid(w, 48, 70, 12)
    hills(w, 68, ['d0a060', 'c09050', 'dcb070'], 7, 60, 3)
    w.add(blob((60, 72), (72, 72), (60, 88), (40, 98), (66, 116), (92, 154), (4, 154), (24, 118), (16, 98), (46, 84)), ['fff0c8', 'f7e4b4', 'e8d09c'], Y // 10)
    for x, y, a in ((62, 66, 'zebulun'), (52, 70, 'naphtali'), (42, 76, 'gad'), (31, 82, 'dan')):
        back(w, x, y, a, .3 + (y - 66) * .003)
    donkey(w, 82, 146, .74, 1, ('d8b078', 'c8a068'))
    back(w, 24, 100, 'levi', .5)
    back(w, 46, 110, 'judah', .52)
    return w
