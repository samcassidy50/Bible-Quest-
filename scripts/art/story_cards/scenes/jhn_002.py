"""jhn-002 The True Light"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'John tells everyone: the true light is coming!'
STATUS = 'draft'


def scene() -> Win:
    w = Win((84, 54, 90))
    w.add(arch(), ['f7b08a', 'ffd88a', 'e88a8a', 'ffe9b0'], rays(88, 62, 26, (34, 62)))
    glory(w, 84, 62, 24, 18)
    w.add(under((-4, 94), (30, 84), (60, 76), (84, 70), (108, 74)), ['6a4a8c', '5a3f7c', '7a5a9c'], shards(50, 4))
    w.add(under((-4, 126), (40, 120), (108, 128)), ['3f3468', '4a3d78', '352b5a'], shards(45, 8))
    figure(w, 36, 58, 'baptist', .95, 'open', arms=((-14, 46), (32, 4)), look=3)
    return w
