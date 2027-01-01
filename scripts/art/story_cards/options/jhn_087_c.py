"""jhn-087 Before the Rooster Crows, option C"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“I spoke openly to the world.” The high priest asks his questions, and the truth shines.'
STATUS = 'option'


def scene() -> Win:
    w = Win((80, 40, 88))
    wall(w, ('3a4a7a', '33406c', '445688'), 13, 24)
    w.add(under((-4, 118), (108, 118)), ['8a7a8a', '7a6c7c', '9a8a9a'], bricks(11, 26))
    beam(w, 84, -6, 84, 156, 46, 7)
    for x in (9,):
        torch(w, x, 66, .9)
    figure(w, 36, 62, 'high-priest', .96, 'open', arms=((-10, 44), (26, 16)), look=3)
    return w
