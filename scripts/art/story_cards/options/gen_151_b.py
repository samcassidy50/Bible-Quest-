"""gen-151 Carts from Pharaoh, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Pharaoh is pleased: “Bring your father and your families. The best of all Egypt will be yours.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((44, 50, 92))
    palace(w, 118)
    throne(w, 38, 54, .84)
    figure(w, 38, 54, 'pharaoh', .84, 'open', arms=((-20, 24), (24, 24)), look=2)
    figure(w, 82, 72, 'joseph-egypt', .7, arms=((-6, 44), (6, 44)), look=-2)
    cart(w, 54, 148, .92, ('f7c94a', '4fb04a', 'e8372f'))
    return w
