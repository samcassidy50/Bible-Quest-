"""jhn-045 Whose Children?, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = '“Whoever belongs to God listens to what God says.” A child listens, a hand to the ear.'
STATUS = 'option'


def scene() -> Win:
    w = Win((84, 34, 104))
    w.add(arch(), ['3aa0a8', '4cb4b8', '2c8a94', '7accc8'], rays(104, 4, 26, (52, 84, 116)), pick=lambda c: c % 1000 + c // 1000)
    beam(w, (70, -8), (108, 14), (22, 156), (112, 156))
    bust(w, 46, 68, 'child-3', 1.6, 'smile', look=2)
    p = CAST['child-3']
    w.add(At(46, 68, 1.6).ell(12, 1, 3.2, 4.4), p['skin'], fine=True)
    w.add(stroke(19, (88, 150), (94, 122), (80, 96)), p['robe'][0])
    w.add(blob((74, 98), (68, 84), (69, 68), (73, 60), (78, 62), (80, 72), (86, 80), (87, 92), (82, 99)), p['skin'], var=.02, fine=True)
    for q in (73.4, 77.2):
        w.dot(stroke(.9, (q, 66), (q + .4, 73), (q + 1, 79)), '6a3a20')
    return w
