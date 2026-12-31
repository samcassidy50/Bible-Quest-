"""gen-167 The Journey Home, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'They bury Jacob in the cave at Machpelah, where Abraham is buried.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 92))
    day(w, 52, 22, ('9a8ac8', 'f0a890', 'b89ad0', 'f7c8a0'), (32, 56))
    w.add(blob((-4, 156), (-4, 78), (14, 58), (38, 46), (68, 46), (92, 60), (108, 80), (108, 156)), ['a8927a', '988068', 'b8a48c'], shards(70, 9))
    w.add(blob((32, 156), (32, 86), (40, 70), (52, 65), (64, 70), (72, 86), (72, 156)), '3a2a44')
    hills(w, 122, ['8fa84a', 'a3b856', '7a9640'], 17, 60, 3)
    trunk(w, 92, 66, 116, 3.4)
    crown(w, 92, 58, 14, seed=5)
    for x, y, a in ((18, 100, 'reuben'), (38, 106, 'judah'), (60, 106, 'joseph-egypt'), (80, 100, 'benjamin')):
        back(w, x, y, a, .54)
    return w
