"""jhn-032 Bread from Heaven"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'They grumble and turn away, while the bread from heaven is right there between them.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 84, 74))
    w.add(arch(), ['a8402f', 'b84e36', '96382c', 'c05c3e'], bricks(13, 24))
    w.add(under((-4, 126), (108, 126)), ['7a3a34', '6a302c', '8a4840'], bricks(9, 26))
    light(w, 52, -6, 132, 42, 7)
    figure(w, 20, 62, 'c-grumbler', .84, 'sad', 92, arms=((-4, 38), (13, 44)), look=-3)
    figure(w, 84, 62, 'pharisee-2', .84, 'sad', 92, arms=((-13, 44), (4, 38)), look=3)
    w.add(poly([(36, 112), (68, 112), (71, 150), (33, 150)]), STONE, bricks(10, 13))
    w.add(poly([(33, 106), (71, 106), (71, 113), (33, 113)]), 'd8ccb4', fine=True)
    loaf(w, 52, 98, 14, ('f0b050', 'f8c468'))
    return w
