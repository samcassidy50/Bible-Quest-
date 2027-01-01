"""jhn-089 A Crown of Thorns, option B"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Look, I find that He has done nothing wrong!” Pilate tells the crowd the truth.'
STATUS = 'option'


def scene() -> Win:
    w = Win((70, 40, 88))
    sky(w, ('f4c87a', 'f7dca0', 'e8b060', 'fbe8c0'), 52, -10)
    for x in (10, 94):
        marble(w, x, 30, 96, 11)
    light(w, 70, -4, 96, 38, 7)
    figure(w, 36, 50, 'pilate', .8, 'open', arms=((-20, 30), (26, 24)), look=2)
    w.add(under((-4, 94), (108, 94)), ['d8c0a8', 'c8b098', 'e4d0ba'], bricks(12, 24))
    w.add(poly([(-4, 90), (108, 90), (108, 97), (-4, 97)]), ['f4e8d8', 'e4d6c4'], X // 18)
    for x, y, a in ((18, 126, 'pharisee'), (52, 128, 'high-priest'), (86, 126, 'pharisee-2')):
        back(w, x, y, a, .74)
    return w
