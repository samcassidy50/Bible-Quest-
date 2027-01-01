"""jhn-093 Blood and Water, option A"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'A soldier puts his spear down and looks up. Jesus has died, and not one of His bones is broken.'
STATUS = 'option'


def scene() -> Win:
    w = Win((70, 20, 92))
    sky(w, ('6a6a9a', '8a80aa', '5c5c8c', 'b8a0b8'), 80, -10)
    hills(w, 96, ['7a6a5a', '6c5c4e', '8a7a68'], 5, 50, 4)
    beam(w, 84, -6, 52, 156, 84, 7, ('fff3d8', 'f8e0b0', 'ffeac4'))
    figure(w, 46, 60, 'soldier', 1, 'sad', arms=((-4, 34), None), look=3)
    spear(w, 78, 146, 78, 62)
    arm(w, At(46, 60, 1), CAST['soldier'], 12.5, (32, 40), 1, False)
    return w
