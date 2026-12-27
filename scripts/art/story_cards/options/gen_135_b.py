"""gen-135 Ruler over Egypt, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Pharaoh’s own ring, for Joseph’s finger.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 66, 85))
    w.add(arch(), ['c23a3a', 'a82e30', 'd8504a', '8a2430'], rays(52, 66, 22, (40, 62)))
    glory(w, 52, 60, 34, 20)
    w.add(ell(52, 70, 15, 15) & ~ell(52, 70, 9.4, 9.4), ['f7c04a', 'ffe27a', 'd8982c'], rays(52, 70, 12), fine=True)
    w.add(blob((52, 46), (62, 50), (60, 60), (52, 62), (44, 60), (42, 50)), '2b8fb8', fine=True)
    w.dot(ell(49, 51, 2.4, 1.8), 'd8f3f4')
    for k, col, cuff in ((-1, 'c98757', ['ffffff', 'e4eaf4']), (1, 'a56a40', ['f7c04a', '2b5fa8', 'f7c04a'])):
        t = At(52, 0, 1, k)
        w.add(t.blob((60, 150), (56, 128), (40, 112), (34, 96), (24, 86), (17, 84), (15, 90), (22, 98), (14, 98), (12, 104), (22, 112), (26, 128), (32, 152)), col, var=.02)
        w.dot(t.stroke(1, (16, 104), (24, 106)), '5a3320')
        w.add(t.poly((26, 126), (58, 118), (64, 154), (32, 156)), cuff, Y // 9 if k > 0 else X // 12)
    return w
