"""gen-149 “I Am Joseph!”, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“God sent me ahead of you to save lives.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 92))
    w.add(arch(), ['24509a', '1f4488', '2f5fae', '3a6abc'], rays(52, -8, 22, (52, 80)))
    light(w, 52, -4, 156, 92, 9)
    granary(w, 14, 104, .8)
    granary(w, 90, 104, .8)
    hills(w, 104, ['c98d2f', 'dba53e', 'b87a26'], 9, 60, 3)
    figure(w, 52, 56, 'joseph-egypt', .94, 'open', arms=((-9, 40), (19, -12)))
    for x, a in ((17, 'child-1'), (30, 'child-2'), (74, 'child-3'), (88, 'daughter-2')):
        figure(w, x, 114, a, .42, arms=((-14, 14), (14, 14)))
    for x in (6, 42, 62, 99):
        ear(w, x, 154, .6, 0, rows=4, long=14)
    return w
