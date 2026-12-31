"""gen-131 Remember Joseph!, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“I can’t do it myself, but God will give Pharaoh a good answer.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((36, 40, 95))
    palace(w, 122)
    light(w, 34, -4, 146, 66)
    throne(w, 80, 66, .76)
    figure(w, 80, 66, 'pharaoh', .76, 'flat', arms=((-12, 44), (12, 44)), look=-2)
    figure(w, 34, 66, 'joseph-egypt', .84, 'open', arms=((-18, -12), (17, 36)), look=1)
    return w
