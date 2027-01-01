"""jhn-065 A Voice from Heaven"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'A voice answers from heaven like thunder, and the crowd looks up.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 24, 84))
    w.add(arch(), ['4a3a7a', '5a468c', '3c3068', '6a549c'], rays(52, 18, 22, (48, 76)))
    light(w, 52, -4, 160, 74, 16)
    glory(w, 52, 26, 17, 14)
    for x, y, s in ((17, 46, 1), (88, 48, 1), (30, 62, .7), (76, 64, .7)):
        cloud(w, x, y, s, ('8a7ab8', '7a6aa8', '9c8cc8'))
    bolt(w, 12, 58, .62)
    bolt(w, 86, 58, .62, 1)
    w.add(under((-4, 132), (52, 128), (108, 132)), ['5a4a5a', '4c3e4e', '68566a'], shards(70, 4))
    figure(w, 20, 92, 'andrew', .72, 'open', arms=((-14, 20), (16, 12)), look=2)
    figure(w, 84, 92, 'peter', .72, 'open', arms=((-16, 12), (14, 20)), look=-2)
    figure(w, 52, 100, 'wife-3', .8, 'open', arms=((-20, 8), (20, 8)))
    return w
