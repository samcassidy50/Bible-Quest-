"""gen-146 Found in Benjamin’s Sack, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'From the oldest to the youngest, sack after sack, and then…'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((78, 118, 72))
    w.add(arch(), ['5a3a5a', '6a466a', '4a304c', '7a5678'], rays(78, 118, 24, (46, 70)))
    w.add(under((-4, 134), (108, 134)), ['8a6a5c', '7a5c50', '9a7a6c'], bricks(9, 24))
    for x, y, s in ((16, 62, .62), (36, 62, .62), (56, 62, .62), (76, 62, .62), (14, 92, .74), (37, 92, .74), (60, 92, .74), (84, 92, .74), (14, 138, .9), (40, 138, .9)):
        w.add(poly([(x - 11 * s, y - 1), (x + 11 * s, y - 1), (x + 11 * s, y + 2.4), (x - 11 * s, y + 2.4)]), '3a2438', fine=1.0)
        sack(w, x, y, s, ('a88a68', '988058'), full=True)
    glory(w, 78, 112, 25, 20)
    cup(w, 78, 120, .85)
    sack(w, 78, 143, 1.2, ('d8b078', 'c8a068'), full=True)
    w.add(poly([(74.5, 116), (81.5, 116), (80, 109), (76, 109)]), 'b8c0d0', fine=1.0)
    return w
