"""gen-142 Back to Egypt, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Afraid at the door of Joseph’s great house.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 90))
    wall(w, ('f0d8a0', 'e8cc8c', 'f7e4b4'), 14, 30)
    band(w, 20, 26, ['2b8fb8', 'f7c04a', 'c23a3a', 'f7c04a'], 7)
    w.add(poly([(28, 34), (76, 34), (76, 112), (28, 112)]), ['2b5fa8', '3570bc'], X // 12)
    w.add(poly([(33, 40), (71, 40), (71, 112), (33, 112)]), '3a2a3c')
    column(w, 14, 30, 118, 13)
    column(w, 90, 30, 118, 13)
    w.add(under((-4, 112), (108, 112)), ['b8704a', 'a86040', 'c88058'], bricks(9, 24))
    figure(w, 52, 58, 'steward', .62, arms=((-20, 20), (20, 20)))
    for x, y, a in ((14, 92, 'levi'), (90, 92, 'dan'), (32, 100, 'reuben'), (72, 100, 'judah')):
        back(w, x, y, a, .62)
    figure(w, 52, 110, 'benjamin', .56, 'open', arms=((-14, 26), (14, 26)))
    return w
