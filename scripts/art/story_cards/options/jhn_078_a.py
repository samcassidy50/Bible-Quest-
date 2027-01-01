"""jhn-078 When the World Hates You, option A"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'People point and shout at Jesus’ friends, but they stay close together in the light.'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 80, 70))
    w.add(arch(), ['6a2f3a', '5a2632', '7a3a46', '4c1f2a'], rays(52, 40, 20, (50, 76)))
    light(w, 52, -5, 156, 64, 12)
    figure(w, 12, 72, 'pharisee', .82, 'open', arms=(None, (16, -5)), look=3)
    figure(w, 93, 72, 'pharisee-2', .82, 'open', arms=((-16, -5), None), look=-3)
    figure(w, 41, 88, 'peter', .78, 'flat', arms=((-6, 46), None), look=1)
    figure(w, 64, 90, 'john', .78, 'flat', arms=(None, (6, 46)), look=-1)
    arm(w, At(41, 88, .78), CAST['peter'], 9, (20, 36), 1, False)
    return w
