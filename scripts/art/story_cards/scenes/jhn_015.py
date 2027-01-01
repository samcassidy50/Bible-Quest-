"""jhn-015 From Above"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The One who comes from above: heaven opens over the earth.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 26, 105))
    w.add(arch(), ['5a5ab0', '6a6ac0', '4c4c9c'], rays(52, -6, 26, (62, 96)))
    light(w, 52, -4, 118, 88, 16)
    for x, y, s in ((16, 48, 1), (90, 48, 1), (24, 32, .8), (82, 31, .8)):
        cloud(w, x, y, s, ('f4f1fa', 'dcd8f0', 'fffdf8'))
    w.add(under((-4, 112), (24, 102), (52, 110), (80, 102), (108, 112)), ['3f9b6a', '2f8558', '52ac7c'], shards(60, 4))
    for x, a, b in ((34, 15, 15), (52, 16, 20), (70, 15, 14)):
        house(w, x, 124, a, b)
    w.add(under((-4, 126), (52, 120), (108, 126)), ['2f7f4a', '3f9b5a', '246a3c'], shards(55, 15))
    return w
