"""jhn-092 It Is Finished, option B"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“I am thirsty.” A jar of sour wine, and a sponge on a branch of hyssop.'
STATUS = 'option'


def scene() -> Win:
    w = Win((60, 60, 84))
    sky(w, ('7a3a5a', '9a4a5e', '6a3052', 'b8606a'), 52, -10)
    hills(w, 104, ['4a3a4e', '3e3044', '58465c'], 5, 50, 3)
    jar(w, 34, 138, 2.1, 'b86a3c', 'f0d0a0')
    w.add(stroke(3, (72, 140), (66, 100), (70, 62), (67, 46)), '7a8a3a', fine=1.0)
    for x, y, dx, dy in ((67, 110, -13, -8), (67, 104, 14, -9), (67, 88, -13, -8), (68, 82, 14, -8), (70, 66, 13, -7), (69, 70, -13, -7)):
        leaf(w, x, y, dx, dy, '8ab04a')
    w.add(blob((50, 42), (51, 32), (58, 28), (64, 24), (71, 27), (79, 27), (84, 35), (83, 45), (76, 48), (69, 52), (61, 49), (54, 50)), ['e0a860', 'd09850', 'ecba74'], shards(150, 4))
    for x, y in ((59, 35), (67, 31), (76, 35), (67, 40), (58, 43), (76, 43), (68, 47)):
        w.dot(ell(x, y, 1.9, 1.5), '8a5428')
    for x, y in ((58, 55), (78, 54), (59, 63)):
        w.dot(blob((x, y - 3), (x + 1.7, y + 1), (x, y + 2.8), (x - 1.7, y + 1)), 'dcc0f0')
    return w
