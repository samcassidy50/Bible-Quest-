"""gen-134 A Wise Plan, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'One part in every five is saved.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 95))
    day(w, 52, 46, GOLDEN, (30, 56))
    granary(w, 52, 92, 1.35)
    hills(w, 90, ['c98d2f', 'dba53e', 'b87a26'], 9, 60, 3)
    glory(w, 52, 122, 22, 18)
    for x, y in ((16, 118), (88, 118), (24, 146), (80, 146)):
        sack(w, x, y, .82, ('a88a68', '988058'), full=True)
    sack(w, 52, 142, 1.2, ('f0c878', 'e4b864'), full=True)
    return w
