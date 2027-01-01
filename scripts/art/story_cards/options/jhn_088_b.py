"""jhn-088 What Is Truth?, option B"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“My kingdom is not part of this world.” A crown of light, far above Pilate’s palace.'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 42, 78))
    sky(w, ('3a3a8c', '4a4a9c', '32327c', '5a54a8'), 52, 44, 20, (40, 66))
    w.add(star(52, 44, 40, 12, .72), ['ffe98a', 'fff3c0', 'ffd86a'], rays(52, 44, 24))
    crown_ = poly([(31, 58), (27, 32), (40, 44), (52, 24), (64, 44), (77, 32), (73, 58)])
    w.add(crown_, ['ffc93a', 'f7b733'], X // 10.5)
    w.add(poly([(30, 56), (74, 56), (74, 64), (30, 64)]), 'ffdf7a', fine=True)
    for x, y in ((27, 31), (52, 23), (77, 31)):
        w.add(ell(x, y, 4, 4), 'fffdf0', fine=True)
    w.add(under((-4, 122), (108, 122)), ['4a3a5a', '3e304e', '564468'], bricks(10, 24))
    w.add(poly([(16, 106), (52, 90), (88, 106)]), ['b8a8c0', 'a898b2'], X // 24)
    w.add(poly([(20, 106), (84, 106), (84, 136), (20, 136)]), '342a4c')
    for x in (23, 42, 62, 81):
        marble(w, x, 105, 137, 7, ('cabcd0', 'b8aac0', 'dacce0'))
    figure(w, 52, 116, 'pilate', .4, 'flat', arms=(None, None))
    return w
