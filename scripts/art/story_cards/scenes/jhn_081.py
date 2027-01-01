"""jhn-081 I Have Overcome the World"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Be brave! I have beaten the world.” Light breaks through the storm, and the friends turn their faces to it.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((84, 50, 92))
    w.add(arch(), ['3a3a5a', '2f2f4c', '46466a', '525278'], shards(40, 12))
    slant(w, 88, -6, 72, 160, 14, 84, ('fffdf0', 'ffe98a', 'ffd05a', 'fff3c0'))
    for x, y, s in ((20, 50, 1.2), (48, 30, 1), (14, 74, .9)):
        cloud(w, x, y, s)
    bolt(w, 10, 50, .7)
    w.add(under((-4, 136), (30, 130), (74, 132), (108, 138)), ['8a5a4a', '7a4c3e', '9a6a58'], shards(60, 7))
    figure(w, 17, 94, 'philip', .72, 'smile', look=3)
    figure(w, 73, 98, 'thomas', .72, 'smile', look=2)
    figure(w, 43, 84, 'peter', .92, 'smile', arms=((-7, 46), (24, -2)), look=3)
    return w
