"""gen-158 A Fifth for Pharaoh, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Here is seed for you, so you can plant the land.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((60, 40, 95))
    day(w, 74, 30, ('bfe9f5', 'fff3cf', '8fd3ec', 'ffe9a0'), (34, 58), 24)
    w.add(under((-4, 76), (52, 72), (108, 76)), ['2486c2', '3aa0cf', '1d6fae'], waves(7, 1.6, 34, 22))
    w.add(under((-4, 88), (52, 86), (108, 88)), ['8a5a2e', '7a4a26', '9a6636'], rays(52, 60, 34))
    palm(w, 10, 90, .8, 3)
    figure(w, 40, 58, 'egyptian', .84, arms=((-10, 44), (26, 26)), look=2)
    sack(w, 32, 116, .66, full=True)
    for k in range(12):
        w.dot(ell(64 + (k * 11) % 30, 86 + k * 4.2, 1.4, 1.9), 'f7d070')
    for x in (12, 34, 58, 82):
        w.dot(stroke(1.7, (x, 148), (x, 139)), '4fb04a')
        leaf(w, x, 142, -7, -6, '5fb648')
        leaf(w, x, 141, 7, -6, '78c24f')
    return w
