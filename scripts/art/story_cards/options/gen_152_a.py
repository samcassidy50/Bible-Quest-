"""gen-152 Joseph Is Alive!, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'When Jacob sees the carts, his spirit comes back to life.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 60, 92))
    day(w, 82, 30, DAWN, (34, 58), 24)
    hills(w, 86, ['d8b070', 'c8a060', 'e4c084'], 7, 60, 3)
    cart(w, 80, 100, .74, ('c23a3a', 'f7c04a', '2f8a7a'))
    cart(w, 76, 128, .92, ('3d8ad6', 'f7c04a', 'e8504a'))
    figure(w, 28, 62, 'jacob', .96, 'open', arms=((-23, 10), (23, 10)), look=2)
    return w
