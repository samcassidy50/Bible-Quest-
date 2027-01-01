"""jhn-057 Let Us Go to Him"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Let us go too.” Thomas tells the others, on the road to Lazarus.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((80, 30, 110))
    day(w, 84, 52, DAWN, (36, 62), 24)
    hills(w, 64, ['8aa84a', '7a9840', '9ab858'], 5, 46, 6, 2)
    house(w, 76, 66, 13, 12)
    house(w, 90, 68, 12, 15)
    w.add(under((-4, 90), (40, 82), (108, 76)), ['a8bc58', '94ac4a', 'bccc68'], shards(60, 9))
    w.add(blob((78, 70), (86, 70), (84, 92), (72, 110), (76, 156), (0, 156), (16, 122), (58, 92)), ['f4dca0', 'ecd090', 'fbe8b8'], shards(90, 5))
    figure(w, 83, 88, 'john', .74, 'flat', look=-3)
    figure(w, 57, 80, 'peter', .82, 'sad', look=-2)
    figure(w, 25, 74, 'thomas', .9, 'open', arms=((-6, 46), (19, 0)), look=3)
    return w
