"""gen-153 Don’t Be Afraid to Go, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Jacob and all his family set out for Egypt in Pharaoh’s carts.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 50, 95))
    day(w, 80, 34, DAWN, (34, 58), 24)
    hills(w, 78, ['a3b856', '8fa84a', 'b4c866'], 17, 60, 3)
    hills(w, 98, SAND, 7, 60, 3)
    figure(w, 23, 62, 'jacob', .62, tall=61, arms=((-5, 46), (5, 46)))
    figure(w, 42, 68, 'wife-1', .52, tall=61)
    figure(w, 57, 72, 'child-2', .46, tall=60)
    cart(w, 38, 114, 1.12)
    donkey(w, 80, 116, .62, 1)
    sheep(w, 20, 148, .62)
    sheep(w, 42, 148, .56)
    goat(w, 88, 148, .62)
    return w
