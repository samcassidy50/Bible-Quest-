"""gen-052 Angels in Sodom, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Lot welcomes them in with a feast and fresh flat bread.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 92))
    wall(w, ['c8905c', 'b8804e', 'd8a06c'], 13, 24)
    w.add(blob((36, 58), (36, 34), (52, 22), (68, 34), (68, 58)), ['2b2f86', '1f2468'], rays(52, 60, 14))
    for x, y in ((44, 36), (54, 31), (61, 42)):
        w.dot(star(x, y, 3), 'fff0a0')
    for x in (18, 86):
        w.add(blob((x - 6, 52), (x + 6, 52), (x + 4, 57), (x - 4, 57)), 'c8643a', fine=1.0)
        flame(w, x, 52, .5)
    figure(w, 26, 80, 'angel-1', .74, arms=((-6, 40), None), look=2)
    figure(w, 78, 80, 'angel-2', .74, arms=(None, (6, 40)), look=-2)
    figure(w, 52, 70, 'lot', .74, arms=((-14, 48), (14, 48)))
    w.add(ell(52, 107, 15, 5), 'd8d0c0', fine=True)
    for x in (45, 59, 52):
        bread(w, x, 104, 6.5)
    table(w, 52, 112, 88, 36)
    jar(w, 80, 113, .7)
    for x in (22, 33):
        cup(w, x, 113, .36, ('c8643a', 'a84e2c', 'd8784a'), 'c22a4a')
    return w
