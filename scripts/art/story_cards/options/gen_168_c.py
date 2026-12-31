"""gen-168 God Meant It for Good, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'What was meant to hurt became good: the pit became bread for many people.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 95))
    day(w, 52, 30, GOLDEN, (34, 58))
    hills(w, 72, ['c98d2f', 'dba53e', 'b87a26'], 9, 60, 3)
    w.add(under((-4, 104), (52, 98), (108, 104)), ['946a3e', '845c34', 'a87a4a'], shards(90, 8))
    w.add(blob((28, 102), (76, 102), (70, 124), (66, 156), (38, 156), (34, 124)), '3a2434')
    for x, y, r_, l in ((30, 98, -13, 58), (74, 98, 13, 58), (41, 92, -6, 60), (63, 92, 6, 60), (52, 88, 0, 62)):
        ear(w, 52 + (x - 52) * .55, 146, 1.1, r_, rows=5, long=l)
    for x, y, a in ((13, 78, 'egyptian'), (91, 78, 'judah')):
        figure(w, x, y, a, .54, arms=((-5, 44), (14, 20)) if x < 50 else ((-14, 20), (5, 44)))
    bread(w, 16, 140, 8)
    bread(w, 88, 140, 8)
    return w
