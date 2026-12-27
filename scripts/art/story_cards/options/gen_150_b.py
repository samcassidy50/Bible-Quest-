"""gen-150 “Bring My Father Here”, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Hurry back to my father and tell him: God has made me lord of all Egypt.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 50, 92))
    day(w, 74, 30, DAWN, (34, 58), 24)
    hills(w, 74, ['a3d656', '86c74a', 'b8dc78'], 17, 60, 3)
    w.add(blob((78, 72), (90, 74), (72, 92), (84, 112), (96, 156), (40, 156), (56, 114), (54, 92)), ['fff0c8', 'f7e4b4', 'e8d09c'], Y // 10)
    tent(w, 90, 80, .36)
    sheep(w, 60, 84, .3)
    figure(w, 27, 62, 'joseph-egypt', .9, 'open', arms=((-8, 46), (28, 6)), look=2)
    back(w, 74, 90, 'judah', .5)
    back(w, 60, 100, 'reuben', .56)
    back(w, 82, 104, 'benjamin', .52)
    return w
