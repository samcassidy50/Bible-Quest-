"""jhn-079 The Spirit of Truth, option B"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Their hearts are full of sadness, but the promised Helper’s light is on its way.'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 22, 92))
    w.add(arch(), ['2f4f7a', '284468', '385c8c', '223a5a'], rays(52, -12, 24, (58, 92)))
    w.add(blob((52, -8), (70, 0), (80, 18), (66, 30), (52, 40), (38, 30), (24, 18), (34, 0)), BEAM, rays(52, -20, 46), pick=lambda c: c)
    bust(w, 24, 82, 'thomas', .98, 'sad', arms=((-5, 44), None), look=1)
    bust(w, 80, 82, 'andrew', .98, 'sad', arms=(None, (5, 44)), look=-1)
    bust(w, 52, 90, 'john', 1.06, 'sad', arms=((-4, 42), (4, 44)), shut=True)
    tears(w, (47, 98), s=1.3)
    return w
