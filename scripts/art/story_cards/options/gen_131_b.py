"""gen-131 Remember Joseph!, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Quick! Joseph is brought up out of the dungeon into the light.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((62, 40, 85))
    wall(w, ('4a4860', '3e3c54', '565470'), 13, 24)
    w.add(blob((36, 100), (36, 40), (46, 22), (62, 14), (78, 22), (90, 40), (90, 100)), ['ffe98a', 'fff3c0', 'ffd86a', 'fffdf0'], rays(63, 0, 30))
    for k in range(5):
        y = 92 + k * 12
        w.add(poly([(28 - k * 7, y), (94 + k * 5, y), (94 + k * 5, y + 13), (28 - k * 7, y + 13)]), ['8a88a0', '7a7890', '9a98b0'], (X + k * 9) // 24)
    figure(w, 72, 42, 'steward', .58, arms=((-14, 44), (18, 4)))
    figure(w, 46, 66, 'joseph-servant', .74, 'open', arms=((-14, 40), (22, 14)), look=2)
    figure(w, 86, 84, 'jailer', .66, arms=((-20, 26), (6, 46)), look=-2)
    return w
