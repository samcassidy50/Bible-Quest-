"""gen-158 A Fifth for Pharaoh, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“You have saved our lives!”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 92))
    day(w, 52, 24, GOLDEN, (32, 56))
    hills(w, 84, ['a3d656', '86c74a', '6db442'], 17, 60, 3)
    figure(w, 52, 56, 'joseph-egypt', .84, arms=((-22, 24), (22, 24)))
    for x, y, a in ((12, 84, 'egyptian'), (30, 92, 'egyptian-wife'), (74, 92, 'baker'), (92, 84, 'steward')):
        figure(w, x, y, a, .54, 'open', arms=((-14, -4), (14, -4)), look=2 if x < 50 else -2)
    figure(w, 42, 112, 'child-1', .42, arms=((-14, 0), (14, 0)))
    figure(w, 62, 112, 'child-3', .42, arms=((-14, 0), (14, 0)))
    for k, x in enumerate((8, 20, 32, 72, 84, 96)):
        ear(w, x, 154, .56, 0, rows=4, long=10 + k % 2 * 5)
    return w
