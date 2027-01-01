"""jhn-091 The Cross, option A"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Three crosses on a hill far away. Jesus is the one in the middle, the King.'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 50, 74))
    sky(w, ('8a4a7a', 'c86a6a', '6a3a78', 'e8906a'), 52, 70, 22, (38, 62))
    light(w, 52, -4, 96, 34, 6, ('fff6d8', 'ffe08a', 'fff0b8'))
    w.add(under((-4, 104), (24, 92), (52, 82), (80, 92), (108, 104)), ['4a3a5e', '3e3052', '56446a'], shards(60, 6))
    cross(w, 52, 84, .72, True, '3a2428')
    cross(w, 25, 93, .5, False, '3a2428')
    cross(w, 79, 93, .5, False, '3a2428')
    w.add(under((-4, 122), (40, 114), (108, 124)), ['35294a', '2c213e', '403256'], shards(50, 3))
    w.add(blob((40, 152), (46, 134), (62, 122), (50, 110), (51, 96), (54, 96), (57, 109), (72, 122), (62, 136), (66, 152)), ['b88a8a', 'a87a80'], Y // 12)
    return w
