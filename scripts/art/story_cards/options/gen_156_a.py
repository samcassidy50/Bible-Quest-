"""gen-156 Jacob Blesses Pharaoh, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Old Jacob blesses Pharaoh, the king of Egypt.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 50, 92))
    palace(w, 120)
    light(w, 32, -4, 140, 56)
    throne(w, 78, 64, .8)
    figure(w, 78, 64, 'pharaoh', .8, 'smile', arms=((-10, 44), (12, 44)), look=-2)
    figure(w, 32, 64, 'jacob', .88, 'open', arms=((-10, 44), (26, 2)), look=2)
    return w
