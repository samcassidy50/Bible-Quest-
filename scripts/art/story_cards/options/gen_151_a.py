"""gen-151 Carts from Pharaoh, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Carts and donkeys, loaded with good things from Egypt for Jacob.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    day(w, 26, 36, GOLDEN, (34, 58))
    pyramid(w, 20, 78, 16)
    palm(w, 88, 88, .95, -5)
    hills(w, 78, SAND, 7, 60, 3)
    cart(w, 38, 112, 1.05, ('c23a3a', 'f7c04a', '2f8a7a'))
    donkey(w, 88, 112, .74, 1)
    w.add(under((-4, 114), (52, 112), (108, 114)), ['e0b468', 'd4a458', 'ecc47c'], shards(70, 12))
    donkey(w, 24, 146, .68, 1, ('3d8ad6', '8abce0'))
    donkey(w, 72, 146, .68, 1, ('d8b078', 'c8a068'))
    return w
