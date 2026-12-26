"""gen-156 Jacob Blesses Pharaoh, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'A home in Goshen, with green grass and enough food for everyone.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    day(w, 52, 26, ('bfe9f5', 'fff3cf', '8fd3ec', 'ffe9a0'), (32, 56))
    hills(w, 72, ['a3d656', '86c74a', 'b8dc78'], 17, 60, 3)
    for x, a, b in ((20, 24, 24), (84, 24, 24), (52, 28, 28)):
        house(w, x, 88, a, b, door=True)
    palm(w, 36, 86, .7, -3)
    palm(w, 68, 86, .7, 3)
    hills(w, 88, ['6db442', '86c74a', '5fa83c'], 5, 60, 3)
    figure(w, 38, 82, 'jacob', .58, arms=((-5, 46), (14, 40)), look=2)
    figure(w, 66, 82, 'joseph-egypt', .58, arms=((-14, 40), (5, 46)), look=-2)
    basket(w, 52, 110, .9)
    figure(w, 14, 100, 'child-2', .42, arms=((-5, 44), (15, 10)))
    figure(w, 90, 100, 'child-1', .42, arms=((-15, 10), (5, 44)))
    sheep(w, 28, 146, .62)
    cow(w, 58, 146, .56)
    sheep(w, 88, 146, .56, -1)
    return w
