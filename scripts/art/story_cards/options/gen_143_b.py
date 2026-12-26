"""gen-143 Don’t Be Afraid, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Simeon is free, and the brothers are together again.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 50, 92))
    palace(w, 122)
    w.add(poly([(6, 42), (40, 42), (40, 122), (6, 122)]), ['4a4860', '3e3c54'], bricks(13, 20))
    hug(w, 38, 66, 'simeon', 'reuben', .84, 1, 'smile', 'smile')
    figure(w, 86, 80, 'judah', .68, 'open', arms=((-20, 10), (6, 46)), look=-2)
    figure(w, 16, 98, 'benjamin', .56, 'open', arms=((-14, 10), (18, 10)), look=2)
    return w
