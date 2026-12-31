"""gen-134 A Wise Plan, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph’s plan: gather food in the good years and store it for the hungry ones.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 95))
    day(w, 52, 30)
    for x, s in ((14, .8), (90, .8), (38, .92), (68, .92)):
        granary(w, x, 98 if s < .9 else 104, s)
    w.add(under((-4, 100), (52, 104), (108, 100)), SAND, shards(80, 9))
    figure(w, 52, 74, 'joseph-egypt', .78, 'open', arms=((-16, 42), (16, 42)))
    w.add(poly([(33, 104), (71, 104), (71, 126), (33, 126)]), 'fff3cf', fine=True)
    for x in (31, 73):
        w.add(stroke(5, (x, 102), (x, 128)), 'd8a860', fine=1.0)
    for x in (42, 52, 62):
        w.dot(ell(x, 118, 3.6, 5) & (Y < 120), 'c89048')
        w.dot(stroke(1, (x, 111), (x, 107)), 'c89048')
    return w
