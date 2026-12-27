"""gen-031 The Tower of Babel, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The unfinished tower is left behind as the people scatter over the whole earth.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 100))
    day(w, 52, 70, DAWN, (34, 56), 24)
    hills(w, 84, ['c8a0a0', 'b89098', 'd8b0a8'], 5, 50, 3)
    tower(w, 52, 96, 34, 23, 13, 5)
    w.add(under((-4, 96), (52, 92), (108, 96)), ['e8c078', 'd8b068', 'f0cc88'], rays(52, 70, 22, (44, 60)))
    donkey(w, 24, 116, .5, -1, ('c8643a', 'e8a050'))
    donkey(w, 80, 116, .5, 1, ('3d8ad6', '8abce0'))
    figure(w, 17, 116, 'builder-1', .42, 'flat', look=-2)
    figure(w, 87, 116, 'builder-2', .42, 'flat', look=2)
    back(w, 45, 116, 'young-man-1', .42)
    back(w, 60, 116, 'wife-1', .42)
    return w
