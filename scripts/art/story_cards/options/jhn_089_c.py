"""jhn-089 A Crown of Thorns, option C"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'A soldier twists thorn branches into a crown. He does not know who the King is.'
STATUS = 'option'


def scene() -> Win:
    w = Win((30, 30, 95))
    wall(w, ('6a7a6a', '5c6c5e', '788878'), 13, 24)
    w.add(poly([(14, 30), (34, 24), (34, 62), (14, 62)]), ['ffe9a0', 'fff6d0'], X // 12)
    w.add(under((-4, 124), (108, 124)), ['a89478', '98846a', 'b8a488'], bricks(11, 26))
    robe_cloth(w, 84, 132, .8)
    figure(w, 54, 58, 'soldier', 1.05, 'flat', arms=(None, None), look=-1)
    thorns(w, 54, 99, 21, 9.5, 4.6)
    t = At(54, 58, 1.05)
    for sx, hand, k in ((-12, (-19, 38.5), -1), (12, (19, 38.5), 1)):
        arm(w, t, CAST['soldier'], sx, hand, k, False)
    return w
