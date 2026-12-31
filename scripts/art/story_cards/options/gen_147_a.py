"""gen-147 Judah Speaks Up, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Judah comes close: “Please, my lord, let your servant say a word to you.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 50, 92))
    palace(w, 122)
    throne(w, 76, 56, .84)
    figure(w, 76, 56, 'joseph-egypt', .84, 'flat', arms=((-10, 44), (13, 44)), look=-2)
    figure(w, 32, 78, 'judah', .82, 'open', arms=((-16, 24), (20, 24)), look=2)
    return w
