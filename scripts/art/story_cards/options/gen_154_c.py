"""gen-154 Seventy in All, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Grandchildren, and more grandchildren, all around Jacob.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    day(w, 52, 26, GOLDEN, (32, 56))
    tent(w, 20, 92, .92)
    tent(w, 84, 92, .92, ('c86a5a', 'b85a4c', 'd87a68'))
    hills(w, 92, ['a3d656', '86c74a', '6db442'], 17, 60, 3)
    for x, y, a in ((17, 72, 'levi'), (34, 66, 'wife-1'), (70, 66, 'reuben'), (88, 72, 'wife-3')):
        figure(w, x, y, a, .5)
    figure(w, 52, 72, 'jacob', .8, arms=((-20, 36), (20, 36)))
    for x, y, a in ((14, 104, 'child-3'), (30, 108, 'daughter-1'), (46, 118, 'child-1'), (62, 118, 'child-2'), (77, 108, 'benjamin'), (91, 104, 'daughter-2')):
        figure(w, x, y, a, .4, arms=((-14, 12), (14, 12)))
    return w
