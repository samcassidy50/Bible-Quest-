"""gen-134 A Wise Plan, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“There is no one as wise as you.” Pharaoh puts Joseph in charge of his palace.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 40, 95))
    palace(w, 122)
    column(w, 8, 34, 126, 11)
    throne(w, 72, 58, .86)
    figure(w, 72, 58, 'pharaoh', .86, 'open', arms=((-26, 28), (13, 44)), look=-2)
    figure(w, 31, 78, 'joseph-egypt', .78, 'smile', arms=((-6, 42), (6, 42)), look=2)
    return w
