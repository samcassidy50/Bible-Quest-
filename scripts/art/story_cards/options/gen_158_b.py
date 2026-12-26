"""gen-158 A Fifth for Pharaoh, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Four parts for the people, and one part for Pharaoh.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 92))
    w.add(arch(), ['24509a', '1f4488', '2f5fae', '3a6abc'], rays(52, 52, 22, (44, 64)))
    glory(w, 52, 48, 32, 20)
    sheaf(w, 52, 78, 1.5)
    hills(w, 82, ['c98d2f', 'dba53e', 'b87a26'], 9, 60, 3)
    w.add(poly([(30, 76), (74, 76), (78, 90), (26, 90)]), ['f7c04a', '2b5fa8', 'f7c04a', 'c23a3a'], (X - 26) // 7.4, pick=lambda c: c)
    for x, y in ((16, 142), (40, 144), (64, 144), (88, 142)):
        sheaf(w, x, y, 1.08)
    return w
