"""jhn-045 Whose Children?, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = '“You cannot bear to listen to My word.” They cover their ears and turn from the light.'
STATUS = 'option'


def scene() -> Win:
    w = Win((92, 30, 100))
    w.add(arch(), ['5a5a6e', '4e4e62', '686880', '444458'], rays(112, -6, 26, (60, 96, 130)))
    beam(w, (78, -6), (104, 10), (88, 156), (136, 156))
    w.add(under((-4, 128), (74, 128), (108, 128)) & (X < 82), ['3c3a4c', '464458', '343244'], bricks(10, 26))
    figure(w, 62, 54, 'pharisee-2', .9, 'sad', 116, arms=((-15, 1), (15, 1)), look=-3, shut=True)
    figure(w, 27, 66, 'pharisee', .94, 'sad', 92, arms=((-15, 1), (15, 1)), look=-3, shut=True)
    return w
