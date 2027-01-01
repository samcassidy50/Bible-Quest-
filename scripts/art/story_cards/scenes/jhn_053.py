"""jhn-053 The Good Shepherd"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'A wolf comes, but the shepherd’s staff stands in the light between it and the sheep.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 84, 84))
    w.add(arch(), ['4a3a86', '5f4496', '3a2f76', '7a4a9a'], rays(52, 100, 22, (70,)))
    w.add(under((-4, 84), (22, 80), (44, 92), (108, 98)), ['3a4a6a', '2f3f5e', '465a78'], shards(70, 5))
    wolf(w, 27, 84, .66, 1)
    light(w, 74, -4, 132, 46, 8)
    w.add(under((-4, 124), (30, 112), (62, 108), (108, 114)), ['4f8f4a', '3f7f44', '64a452'], shards(80, 11))
    staff(w, 66, 130, 1.02)
    sheep(w, 89, 122, .66, -1)
    sheep(w, 83, 144, .92, -1)
    sheep(w, 26, 140, .74, 1)
    return w
