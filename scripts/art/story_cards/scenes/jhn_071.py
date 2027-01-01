"""jhn-071 A New Commandment"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“I will give up my life for You!” Peter promises with his hand on his heart, but a rooster sits at the window.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((40, 60, 90))
    w.add(arch(), ['b8503c', 'a84434', 'c86048', '983c30'], bricks(17, 30))
    window(w, 76, 48, 17, 25, stars=False)
    rooster(w, 75, 71, .5, -1)
    w.add(box(58, 71, 99, 77), 'd8b078', fine=True)
    slant(w, 10, 10, 20, 160, 7, 44)
    bust(w, 43, 76, 'peter', 1.3, 'open', arms=((-18, 2), (-3, 33)), look=0)
    return w
