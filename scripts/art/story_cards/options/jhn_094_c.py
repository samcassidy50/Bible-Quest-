"""jhn-094 Laid in the Tomb, option C"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph kept his faith a secret, but now he goes to Pilate and asks for Jesus.'
STATUS = 'option'


def scene() -> Win:
    w = Win((30, 40, 92))
    wall(w, ('a85a4a', '984e42', 'b86a58'), 13, 24)
    w.add(under((-4, 118), (108, 118)), ['d8c0a8', 'c8b098', 'e4d0ba'], rays(52, 60, 28))
    marble(w, 52, 26, 120, 9)
    seat(w, 80, 132, .84)
    figure(w, 80, 76, 'pilate', .66, 'flat', 78, arms=((-20, 30), (6, 46)), look=-2)
    figure(w, 28, 62, 'arimathea', .94, 'open', arms=((1, 38), (24, 26)), look=3)
    return w
