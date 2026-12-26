"""gen-019 Build the Ark, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'God’s plan for the ark: three decks, many rooms, a roof and a door in its side.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 30, 105))
    w.add(arch(), ['24508a', '2b5fa0', '1f4478', '3470b4'], bricks(14, 17) , var=.06)
    light(w, 52, -4, 46, 60)
    w.add(poly([(6, 56), (20, 36), (84, 36), (98, 56)]), ['b8402f', 'd0523a', 'a03428'], bricks(7, 13))
    hull = blob((3, 58), (14, 56), (52, 56), (90, 56), (101, 58), (98, 92), (88, 122), (70, 132), (34, 132), (16, 122), (6, 92))
    w.add(hull, ['8a4e26', '9a5a2c'], bricks(9, 24))
    for y0, y1, x0, x1 in ((62, 80, 12, 92), (84, 102, 13, 91), (106, 124, 21, 83)):
        w.add(poly([(x0, y0), (x1, y0), (x1 - 1.5, y1), (x0 + 1.5, y1)]), ['ffe0a0', 'ffd488', 'ffeab8'], (X - 52 + 200) // 20, fine=True)
    for x, y, f in ((22, 79, 1), (82, 79, -1)):
        bird(w, x, y - 7, .3, f, ('e8372f', 'f25c54', 'c42a28') if f > 0 else ('3d8ad6', '5aa6e4', '2b6fc2'))
    sheep(w, 42, 79.5, .4)
    sheep(w, 62, 79.5, .4, -1)
    lion(w, 24, 101.5, .36)
    elephant(w, 80, 101.5, .33, -1)
    w.add(poly([(44, 84), (60, 84), (60, 102), (44, 102)]), '4a2a18', fine=True)
    sack(w, 32, 123.5, .55)
    sack(w, 42, 123.5, .55, full=True)
    basket(w, 56, 123.5, .6)
    jar(w, 72, 123.5, .55)
    return w
