"""gen-053 Run to the Hills, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Run for your lives! Don’t look back!” The path leads to a little town called Zoar.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((60, 40, 95))
    day(w, 66, 58, DAWN, (30, 52), 24)
    w.add(poly([(-8, 100), (10, 40), (26, 66), (44, 34), (62, 72), (78, 100)]), ['8a94b8', '9aa4c8', '7a84a8'], shards(80, 4))
    hills(w, 82, ['a3b856', '8fa84a', 'b4c866'], 17, 60, 4)
    for x, a, b in ((68, 10, 12), (88, 10, 14), (78, 12, 18)):
        house(w, x, 84, a, b, window='5a3a2c')
    w.add(blob((74, 84), (84, 84), (80, 98), (62, 108), (74, 126), (98, 154), (18, 154), (30, 126), (44, 106), (70, 96)), ['f0d8a0', 'e4c88c', 'f7e4b4'], Y // 9)
    back(w, 60, 90, 'lot', .4)
    back(w, 45, 98, 'daughter-1', .42)
    back(w, 62, 108, 'daughter-2', .44)
    back(w, 46, 118, 'lot-wife', .48)
    figure(w, 17, 84, 'angel-1', .66, 'open', arms=((-6, 46), (28, 10)), look=2)
    return w
