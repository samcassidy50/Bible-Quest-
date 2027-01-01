"""jhn-037 Judge What Is Right"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'A man was made completely well on the Sabbath. Some see only a broken rule, but he can walk!'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 60, 90))
    w.add(arch(), ['f7a84a', 'ffc76a', 'f0903c', 'ffdc8a'], rays(52, 172, 30, (62, 96, 128)), pick=lambda c: c % 1000 + c // 1000)
    w.add(under((-4, 124), (108, 124)), ['b86a3c', 'a85c32', 'c87a4a'], bricks(9, 26))
    figure(w, 16, 84, 'pharisee', .56, 'sad', 88, arms=((-4, 46), (20, 20)), look=3)
    figure(w, 89, 84, 'pharisee-2', .56, 'sad', 88, arms=((-20, 20), (4, 46)), look=-3)
    t, p = At(52, 60, .92), CAST['lame-man']
    for k in (-1, 1):
        w.add(ell(52 + k * 10, 138, 7.5, 5.5), p['skin'], fine=True)
    figure(w, 52, 60, 'lame-man', .92, 'smile', 82, arms=((-25, -24), (25, -24)))
    w.add(stroke(13, (22, 34), (52, 33), (82, 34)), ['d8b878', 'c8a464', 'e4c88c'], X // 8)
    for x in (34, 70):
        w.add(stroke(4.4, (x, 27.5), (x, 40)), '8a4a2a', fine=1.0)
    for k in (-1, 1):
        w.add(ell(52 + k * 23, 37, 4.6, 4.6), p['skin'], var=.02, fine=True)
    return w
