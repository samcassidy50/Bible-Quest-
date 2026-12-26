"""gen-166 Joseph Mourns His Father, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph cries for his father, and his brothers are close beside him.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 90))
    w.add(arch(), ['5a5aa0', '4a4a8c', '6a6ab0', '7a6aac'], rays(52, 52, 22, (54,)))
    light(w, 52, -4, 150, 80, 9)
    figure(w, 17, 72, 'judah', .68, 'sad', arms=((-5, 46), (22, 34)), look=2, shut=True)
    figure(w, 87, 72, 'reuben', .68, 'sad', arms=((-22, 34), (5, 46)), look=-2, shut=True)
    figure(w, 52, 58, 'joseph-egypt', .98, 'sad', arms=((-8, 40), (8, 40)), shut=True)
    for x in (44, 60):
        w.dot(ell(x, 64, 1.3, 2.2), '4aa8e0')
    figure(w, 52, 112, 'benjamin', .54, 'sad', arms=((-5, 44), (5, 44)), shut=True)
    return w
