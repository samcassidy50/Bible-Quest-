"""gen-159 Bury Me with My Fathers, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“If you love me, please make me a promise.” “I will do as you ask.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 50, 92))
    palace(w, 118)
    light(w, 30, -4, 150, 60)
    figure(w, 28, 64, 'jacob', .84, 'open', arms=((-8, 46), (26, 32)), look=2)
    w.add(blob((-4, 122), (8, 117), (50, 117), (57, 126), (57, 156), (-4, 156)), ['3f7a5a', 'e8b040', '35684c'], X // 9)
    figure(w, 78, 60, 'joseph-egypt', .84, 'smile', arms=((-30, 38), (4, 34)), look=-2)
    return w
