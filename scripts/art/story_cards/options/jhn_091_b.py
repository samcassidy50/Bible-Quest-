"""jhn-091 The Cross, option B"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'His shirt is woven in one piece. “Let us not tear it,” say the soldiers.'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 70, 88))
    sky(w, ('a8b0b8', 'c0c4c8', '98a0ac', 'd8d4c8'), 52, -10)
    hills(w, 96, ['a88a5a', '98784c', 'b89a68'], 5, 50, 3)
    for x in (16, 88):
        figure(w, x, 56, 'soldier', .8, 'flat', arms=(None, None), look=3 if x < 52 else -3)
    t = At(52, 80, .95)
    for k in (-1, 1):
        w.add(t.blob((k * 12, 2), (k * 21, 4), (k * 27, 18), (k * 29, 38), (k * 20, 40), (k * 15, 22)), ['f0e0c0', 'fff6e0'], t.down(9))
    w.add(t.blob((-8, 0), (0, 5), (8, 0), (18, 3), (17, 24), (19, 44), (23, 66), (0, 68), (-23, 66), (-19, 44), (-17, 24), (-18, 3)), ['fff6e0', 'f0e0c0', 'fbeccb'], t.down(9))
    w.add(t.blob((-8, 0), (0, 5), (8, 0), (0, -2)), 'c8a878', fine=1.0)
    for x, k in ((16, 1), (88, -1)):
        arm(w, At(x, 56, .8), CAST['soldier'], 12 * k, (23 * k, 33), k, False)
    return w
