"""gen-022 The Flood Begins, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Then the Lord shut him in, safe behind the great door.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 76, 80))
    w.add(arch(), ['8a4e26', '9a5a2c', '7a4420', 'b06c36'], bricks(12, 30))
    w.add(poly([(20, 38), (84, 38), (84, 132), (20, 132)]), ['fff3c0', 'ffe98a', 'fffdf0'], rays(52, 84, 30))
    w.add(poly([(27, 45), (77, 45), (77, 132), (27, 132)]), ['c98d4a', 'b87a3c', 'd69c58'], (X - 27) // 10)
    for y in (58, 116):
        w.add(poly([(27, y), (77, y), (77, y + 7), (27, y + 7)]), '7a4420', fine=True)
        for x in (32, 72):
            w.dot(ell(x, y + 3.5, 1.7, 1.7), 'f0d0a0')
    w.add(poly([(20, 84), (84, 84), (84, 94), (20, 94)]), ['a86c32', '9a5a2c'], X // 22)
    for x in (24, 80):
        w.add(poly([(x - 5, 79), (x + 5, 79), (x + 5, 99), (x - 5, 99)]), '5a6484', fine=True)
    sea(w, 134, high=8)
    rain(w, 4, 100, 12, 110, 24, 5)
    return w
