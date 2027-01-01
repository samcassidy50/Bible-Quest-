"""jhn-090 Pilate Decides, option C"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Pilate wants to let Jesus go, but he listens to the shouting and turns away from the light.'
STATUS = 'option'


def scene() -> Win:
    w = Win((14, 40, 82))
    w.add(arch(), ['5a5470', '4c4662', '68627e'], bricks(13, 24))
    beam(w, 14, -6, 12, 156, 44, 7)
    for x, y, a in ((94, 52, 'temple-guard'), (84, 78, 'pharisee'), (95, 106, 'high-priest')):
        figure(w, x, y, a, .6, 'open', arms=((-24, 14), None), look=-3)
    figure(w, 44, 62, 'pilate', 1.02, 'sad', arms=((-20, 42), (4, 44)), look=3)
    return w
