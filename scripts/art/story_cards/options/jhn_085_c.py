"""jhn-085 Torches in the Garden, option C"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“I am He.” The soldiers step back and fall to the ground.'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 40, 80))
    sky(w, ('2a2f6a', '343a7c', '24285a', '40468c'))
    w.add(under((-4, 92), (108, 92)), ['2f5a4a', '284e42', '386854'], shards(60, 5))
    light(w, 52, -4, 156, 50, 7)
    for x, k, a in ((19, 1, 'soldier'), (85, -1, 'temple-guard')):
        t = At(x, 92, .78, k)
        p = CAST[a]
        w.add(t.blob((-16, 20), (-4, 14), (10, 22), (20, 40), (33, 46), (35, 55), (18, 58), (-12, 58), (-20, 40)), p['robe'], t.across(13))
        w.add(t.ell(35, 50, 5, 6), p['shade'], fine=True)
        head(w, x, 92, a, 'open', .78, 3 * k)
        arm(w, t, p, -12, (-20, 54), -1, False)
        arm(w, t, p, 11, (22, 14), 1, False)
    spear(w, 6, 146, 40, 142)
    spear(w, 98, 145, 64, 142)
    return w
