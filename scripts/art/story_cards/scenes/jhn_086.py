"""jhn-086 Peter by the Fire"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'In the cold courtyard, by the fire, the girl asks Peter if he is a disciple. “I am not.”'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 120, 80))
    sky(w, COOL, 52, 120, 20, (60, 92))
    stars(w, ((40, 22, 1), (58, 15, 1.2), (70, 28, 1), (26, 40, 1)))
    w.add(under((-4, 58), (108, 58)), ['5a5478', '4c4668', '666086'], bricks(13, 22))
    w.add(blob((38, 122), (38, 72), (52, 56), (66, 72), (66, 122)), ['2a2444', '322b50'], Y // 20)
    w.add(under((-4, 118), (108, 118)), ['6a5670', '5c4a62', '7a647e'], rays(52, 70, 26, (62,)))
    figure(w, 27, 64, 'peter', .86, 'sad', arms=((-14, 42), (22, 26)), look=-3)
    figure(w, 80, 68, 'door-girl', .78, 'open', arms=((-23, 22), (6, 46)), look=-3)
    coals(w, 53, 140, 1.25)
    return w
