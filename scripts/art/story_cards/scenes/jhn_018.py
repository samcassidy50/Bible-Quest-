"""jhn-018 Spirit and Truth"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Not only on this mountain, not only in Jerusalem: she can worship God anywhere.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 30, 100))
    w.add(arch(), ['8a6ac8', '9c7cd8', '7a5ab8', 'b494e4'], rays(52, -8, 26, (54, 82)))
    w.add(poly([(-16, 108), (16, 50), (26, 54), (54, 108)]), ['6a9a5a', '5a8a4c', '7aaa68'], shards(80, 4))
    w.add(poly([(52, 108), (70, 78), (100, 76), (116, 108)]), ['c8a878', 'b89868', 'd4b488'], shards(80, 8))
    temple(w, 84, 79, .5)
    light(w, 52, -4, 126, 46, 8)
    w.add(under((-4, 112), (52, 104), (108, 112)), ['86b84a', '74a83e', '98c85a'], shards(50, 13))
    figure(w, 52, 84, 'samaritan', .78, 'smile', arms=((-27, 0), (27, 0)))
    return w
