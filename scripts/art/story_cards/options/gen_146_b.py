"""gen-146 Found in Benjamin’s Sack, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The brothers throw themselves down on the ground in front of Joseph.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 92))
    palace(w, 96, ('d8c0b0', 'c8b0a0', 'e4d0c0'))
    figure(w, 52, 48, 'joseph-egypt', .84, 'flat', arms=((-20, 30), (8, 46)))
    cup(w, 32, 76, .55)
    bowing(w, 24, 126, 'judah', .68, 1)
    bowing(w, 82, 126, 'reuben', .68, -1)
    bowing(w, 26, 147, 'dan', .68, 1)
    bowing(w, 80, 147, 'levi', .68, -1)
    return w
