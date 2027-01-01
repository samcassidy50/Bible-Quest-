"""jhn-091 The Cross, option C"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“What I have written, I have written.” Pilate will not change the sign.'
STATUS = 'option'


def scene() -> Win:
    w = Win((36, 70, 90))
    wall(w, ('4a7a7a', '3e6c6e', '568888'), 13, 24)
    w.add(under((-4, 126), (108, 126)), ['b89a80', 'a88a72', 'c8aa90'], bricks(11, 26))
    figure(w, 84, 76, 'high-priest', .74, 'open', arms=((-24, 8), (14, 6)), look=-3)
    figure(w, 38, 56, 'pilate', .98, 'flat', arms=(None, None), look=2)
    w.add(poly([(8, 92), (68, 92), (68, 116), (8, 116)]), ['b07a44', 'a06c3a'], Y // 12.5)
    w.add(poly([(13, 97), (63, 97), (63, 111), (13, 111)]), 'fff0cc')
    t = At(38, 56, .98)
    for sx, hand, k in ((-12, (-27, 50), -1), (12, (27, 50), 1)):
        arm(w, t, CAST['pilate'], sx, hand, k, False)
    return w
