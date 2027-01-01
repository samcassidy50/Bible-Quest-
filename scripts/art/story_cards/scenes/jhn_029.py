"""jhn-029 Walking on the Water"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'In the storm and the dark, a light comes to the boat across the waves.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((84, 84, 70))
    w.add(arch(), ['1c2450', '242e62', '161c44', '2e3a74'], shards(40, 8))
    cloud(w, 24, 32, 1.1, ('3c4668', '4a5478', '323c5c'))
    cloud(w, 52, 20, .9, ('4a5478', '3c4668', '56628a'))
    rain(w, 8, 64, 38, 46, 9)
    beam(w, (76, -4), (90, -4), (67, 112), (103, 112))
    sea(w, 101, ('1d5a8e', '246ea6', '174a78', '2f86b8'), 8, 0, 3.5)
    for x, y, s, who, m in ((20, 74, .5, 'andrew', 'open'), (37, 69, .54, 'john', 'open'), (54, 75, .5, 'peter', 'open')):
        figure(w, x, y, who, s, m, 74, arms=((-7, 44), (22, 30)) if who == 'peter' else ((-6, 42), (8, 40)), look=3)
    boat(w, 37, 121, .86)
    for x, y, rx in ((85, 112, 17), (85, 112, 9)):
        w.add(ell(x, y, rx, rx * .26), 'ffe98a' if rx > 10 else 'fffdf0', fine=1.0)
    sea(w, 120, ('246ea6', '2f86b8', '1d5a8e', '3a9cc8'), 9, 2, 4)
    for x, y, rx in ((78, 127, 9), (66, 137, 11), (84, 142, 8)):
        w.add(ell(x, y, rx, 2.7), 'ffe98a', fine=1.0)
    return w
