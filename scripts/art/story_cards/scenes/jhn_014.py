"""jhn-014 He Must Grow Greater"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“He must become greater.” John is full of joy as the light grows.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((36, 44, 100))
    w.add(arch(), ['ffc0a0', 'f7a0a0', 'ffd8b0', 'f08c98'], rays(38, 48, 22, (48, 74)))
    glory(w, 38, 48, 36, 20)
    w.add(under((-4, 96), (40, 90), (76, 86), (108, 92)), ['86c74a', '6db442', 'a3d656'], shards(50, 11))
    figure(w, 76, 86, 'baptist', .68, 'smile', arms=((-26, 0), (24, 4)), look=-3)
    sea(w, 118, ('2fa8b8', '3fb8c8', '2494a4', '68d0d8'), 8)
    return w
