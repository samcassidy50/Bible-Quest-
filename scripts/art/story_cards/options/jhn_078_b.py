"""jhn-078 When the World Hates You, option B"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“You will tell people about Me.” Peter speaks up bravely with God’s light on him, and people stop to listen.'
STATUS = 'option'


def scene() -> Win:
    w = Win((34, 40, 92))
    day(w, 52, -10, ('8fc8ec', 'b4dcf4', '74b4e0', 'd4ecf8'), (50, 84))
    for x, y, b, h in ((12, 100, 24, 40), (92, 100, 26, 46)):
        house(w, x, y, b, h)
    slant(w, 30, -6, 42, 160, 9, 62)
    w.add(under((-4, 104), (108, 104)), ['e0c088', 'd0b078', 'ecd09c'], shards(60, 9))
    w.add(box(22, 112, 66, 156), ['b0a8bc', 'a098ac'], bricks(11, 18))
    figure(w, 43, 54, 'peter', .86, 'open', arms=((-22, 14), (24, 16)), look=2)
    back(w, 16, 118, 'dan', .66)
    back(w, 48, 126, 'child-2', .66)
    figure(w, 82, 104, 'mary-bethany', .7, 'smile', look=-3)
    return w
