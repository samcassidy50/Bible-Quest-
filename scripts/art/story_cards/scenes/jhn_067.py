"""jhn-067 I Came to Save"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Light comes down into the dark world, and the dark has to go.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 60, 76))
    w.add(arch(), ['141838', '1c2048', '101430', '262a58'], rays(52, -6, 26, (60, 92)))
    for x, y, s in ((12, 62, .9), (92, 62, .9)):
        cloud(w, x, y, s, ('2a2c50', '34365e', '22244a'))
    light(w, 52, -6, 110, 78, 7)
    w.add(ell(52, 148, 74, 60), ['24406a', '1c3458', '2e4c7a'], shards(70, 8))
    w.add(ell(52, 148, 74, 60) & poly([(45, -6), (59, -6), (112, 160), (-8, 160)]), ['8ad05a', '6db848', 'a4dc70', 'c4e888'], shards(70, 8))
    for x, y, h in ((30, 110, 15), (70, 108, 14), (50, 104, 20), (40, 126, 17), (66, 128, 18)):
        house(w, x, y, 15, h, ('f7e0a8', 'f0d090', 'fbe8bc'), 'e88a3a')
    return w
