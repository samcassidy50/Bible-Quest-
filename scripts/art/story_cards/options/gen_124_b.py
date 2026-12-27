"""gen-124 God Was with Joseph, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The Lord blesses the house and the fields because of Joseph.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 10, 105))
    day(w, 52, -8, GOLDEN, (52, 80))
    light(w, 52, -4, 82, 90, 8)
    house(w, 52, 84, 60, 32, ('fff0d0', 'f0dcb0', 'fff8e4'), '2b6f98', True)
    band(w, 47, 48, ['c23a3a'], 200)
    palm(w, 12, 88, .82, -3)
    palm(w, 92, 88, .82, 3)
    hills(w, 86, ['a3d656', '86c74a', '6db442'], 17, 60, 2)
    cow(w, 26, 114, .62, -1)
    cow(w, 80, 112, .58)
    figure(w, 53, 84, 'joseph-servant', .58, arms=((-16, 34), (16, 34)))
    w.add(under((-4, 128), (52, 126), (108, 128)), ['c98d2f', 'dba53e', 'b87a26'], X // 13)
    for k, x in enumerate((8, 20, 32, 44, 60, 72, 84, 96)):
        ear(w, x, 152, .6, (k % 3 - 1) * 5, rows=4, long=16 + k % 2 * 6)
    return w
