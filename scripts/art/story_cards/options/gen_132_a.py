"""gen-132 Seven Fat Cows, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Pharaoh tells Joseph about the cows.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    palace(w, 124)
    bubble(w, 48, 38, 31, 25, (74, 74), ['bfe4a0', 'd4eeb8', 'cfeaf4'])
    w.add(ell(48, 38, 31, 25) & (Y > 48), ['3aa0cf', '5bbbe0'], waves(6, 1.4, 22, 16), fine=True)
    cow(w, 38, 52, .62)
    cow(w, 64, 54, .46, -1, ('a89a94', 'b8aaa4', '988a84'), thin=True)
    throne(w, 78, 84, .7)
    figure(w, 78, 84, 'pharaoh', .7, 'open', arms=((-20, 14), (12, 44)), look=-2)
    figure(w, 25, 86, 'joseph-egypt', .72, 'flat', arms=((-5, 44), (8, 26)), look=2)
    return w
