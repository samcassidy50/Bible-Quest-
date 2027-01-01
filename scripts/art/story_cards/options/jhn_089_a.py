"""jhn-089 A Crown of Thorns, option A"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The crown of thorns and the purple robe. The soldiers laugh, but He really is the King.'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 50, 80))
    w.add(arch(), ['4a4668', '3e3a5a', '565276'], bricks(13, 24))
    light(w, 52, -4, 118, 84, 9)
    w.add(under((-4, 112), (108, 112)), ['9a8a9a', '8a7a8c', 'aa9aaa'], bricks(13, 30))
    robe_cloth(w, 52, 130, 1.3)
    w.add(blob((20, 122), (36, 116), (56, 120), (62, 134), (56, 150), (28, 150), (24, 136)), ['7a2f9a', '8c3fae', '6a2488'], (X + Y * .3) // 10)
    thorns(w, 52, 92, 27, 12, 5)
    return w
