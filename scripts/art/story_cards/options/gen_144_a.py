"""gen-144 A Feast with Joseph, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Benjamin gets five times as much as anyone else!'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 92))
    palace(w, 124)
    figure(w, 16, 70, 'dan', .64, 'open', arms=((-5, 46), None), look=3)
    figure(w, 88, 70, 'levi', .64, 'open', arms=(None, (5, 46)), look=-3)
    figure(w, 52, 62, 'benjamin', .8, 'smile', arms=((-22, 14), (22, 14)))
    table(w, 52, 112, 100, 34)
    for x in (16, 88):
        w.add(ell(x, 110, 9, 3.4), 'd8d0c0', fine=1.0)
        bread(w, x, 107, 5)
    for x, y in ((33, 107), (42.5, 107), (52, 107), (61.5, 107), (71, 107)):
        w.add(ell(x, y + 3, 7, 3), 'd8d0c0', fine=1.0)
    for x, y in ((38, 100), (48, 100), (57, 100), (67, 100), (52, 93), (43, 93), (61, 93)):
        bread(w, x, y + 3, 5.6)
    for x, c in ((30, 'e8372f'), (74, '8a48b0'), (70, 'f7a823'), (34, '4fb04a')):
        berry(w, x, 105, c, 3.2)
    return w
