"""gen-031 The Tower of Babel, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Brick by brick, the people build a tower to reach the sky and make themselves famous.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 30, 105))
    day(w, 52, 24)
    cloud(w, 18, 42, .7, ('ffffff', 'e8f0fa', 'd8e4f4'))
    cloud(w, 88, 36, .7, ('ffffff', 'e8f0fa', 'd8e4f4'))
    hills(w, 112, ['e8c078', 'd8b068', 'f0cc88'], 7, 50, 2)
    tower(w, 52, 122, 22, 34, 15, 7)
    w.add(under((-4, 126), (52, 122), (108, 126)), ['c89a58', 'b88a4a', 'd8aa68'], shards(80, 9))
    figure(w, 17, 92, 'builder-1', .5, arms=((-8, 44), (20, 12)))
    figure(w, 87, 92, 'builder-2', .5, arms=((-20, 12), (8, 44)))
    for x, y in ((28, 97), (75, 97)):
        w.add(poly([(x - 5, y - 3), (x + 5, y - 3), (x + 5, y + 3), (x - 5, y + 3)]), 'd8703c', fine=1.0)
    for x, y in ((44, 146), (56, 146), (68, 146), (50, 139), (62, 139)):
        w.add(poly([(x - 6, y - 3.5), (x + 6, y - 3.5), (x + 6, y + 3.5), (x - 6, y + 3.5)]), ['d8703c', 'c8602c'], X // 6 * 0 + (x + y) % 2, fine=1.0)
    return w
