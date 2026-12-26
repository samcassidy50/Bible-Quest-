"""gen-052 Angels in Sodom, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Lot meets two visitors at the city gate and bows down to the ground.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((62, 40, 90))
    w.add(arch(), ['5a3a7a', 'c8607a', '7a4a8c', 'e88a6a'], rays(56, 100, 22, (52, 76)), pick=lambda c: c // 1000 * 2 + c % 2)
    w.add((Y > 26) & ~blob((28, 150), (28, 70), (38, 50), (54, 42), (70, 50), (82, 70), (82, 150)), ['a8785a', '98684c', 'b8886a'], bricks(12, 20))
    for x in (8, 24, 40, 56, 72, 88, 104):
        w.add(poly([(x - 5, 18), (x + 5, 18), (x + 5, 28), (x - 5, 28)]), 'a8785a', fine=True)
    w.add(under((-4, 122), (108, 122)), ['c89a68', 'b88a5a', 'd8aa78'], shards(80, 9))
    figure(w, 46, 66, 'angel-1', .66, arms=((-5, 46), (16, 30)), look=2)
    figure(w, 72, 66, 'angel-2', .66, arms=((-5, 46), (6, 46)), look=-1)
    bowing(w, 34, 142, 'lot', .78, 1)
    return w
