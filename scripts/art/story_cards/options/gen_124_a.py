"""gen-124 God Was with Joseph, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'God is with Joseph, and Potiphar trusts him with everything he owns.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    palace(w)
    light(w, 46, -4, 124, 60)
    column(w, 9, 34, 122, 11)
    column(w, 95, 34, 122, 11)
    figure(w, 38, 66, 'joseph-servant', .82, arms=((-6, 46), (20, 24)), look=2)
    figure(w, 74, 68, 'potiphar', .8, arms=((-22, 24), (6, 46)), look=-2)
    key(w, 56, 80, .95, 15)
    return w
