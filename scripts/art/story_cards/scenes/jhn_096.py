"""jhn-096 Mary!"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Mary.” She hears her name, and she knows who it is. Jesus is alive!'
STATUS = 'draft'


def scene() -> Win:
    w = Win((84, 50, 90))
    day(w, 96, -10, ('fff0b8', 'f9c0b0', 'ffe08a', 'f4a8b8'), (60, 96))
    hills(w, 84, ['86c74a', '6db442', '9ad84a'], 6, 46, 3)
    tomb(w, 26, 100, .66, 'none')
    roller(w, 10, 92, 10)
    beam(w, 100, -6, 92, 156, 56, 8)
    w.add(under((-4, 126), (52, 128), (108, 124)), ['4c9a3f', '3d8540', '5aa848'], shards(60, 3))
    figure(w, 60, 72, 'mary-magdalene', 1.06, 'smile', arms=((-21, 30), (25, 10)), look=3)
    for x, y in ((52.5, 78), (69, 78)):
        w.dot(ell(x, y, 1.1, 1.7), 'bfe8ff')
    for x, y, c in ((12, 132, 'f7c04a'), (22, 142, 'ffffff'), (90, 138, 'f7c04a'), (98, 130, 'f4a0c8'), (80, 144, 'ffffff')):
        flower(w, x, y, c)
    return w
