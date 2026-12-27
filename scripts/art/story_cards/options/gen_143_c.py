"""gen-143 Don’t Be Afraid, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Water for their tired feet, and food for the donkeys.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 95))
    palace(w, 104)
    donkey(w, 76, 112, .84, 1)
    sheaf(w, 96, 126, .8)
    figure(w, 28, 58, 'dan', .72, arms=((-14, 42), (14, 42)), tall=62)
    w.add(poly([(8, 98), (48, 98), (48, 106), (8, 106)]), 'b06c36', fine=True)
    for x in (22, 34):
        w.add(stroke(6, (x, 104), (x, 126)), 'c98757', fine=True)
    w.add(ell(28, 124, 20, 6), ['5bbbe0', 'bfe9f5'], X // 9, fine=True)
    w.add(blob((7, 125), (28, 131), (49, 125), (44, 140), (28, 143), (12, 140)), 'c8643a')
    figure(w, 60, 96, 'steward', .56, arms=((-22, 42), (5, 44)), look=-2)
    jar(w, 72, 146, .95)
    return w
