"""gen-130 Pharaoh’s Dreams, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Pharaoh is worried, and not one of his wise men can explain his dreams.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    palace(w, 122, ('d8c0b0', 'c8b0a0', 'e4d0c0'))
    throne(w, 52, 56, .84)
    figure(w, 52, 56, 'pharaoh', .84, 'sad', arms=((-8, 26), (14, 46)))
    figure(w, 18, 82, 'wise-man-1', .72, 'flat', arms=((-20, 16), (18, 16)), look=2)
    figure(w, 87, 84, 'wise-man-2', .72, 'flat', arms=((-18, 16), (20, 16)), look=-2)
    scroll(w, 52, 142, 1.2)
    return w
