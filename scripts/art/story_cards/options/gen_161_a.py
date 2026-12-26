"""gen-161 Crossed Hands, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Jacob crosses his arms: his right hand is on Ephraim, the younger one.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    w.add(arch(), ['24509a', '1f4488', '2f5fae', '35308a'], rays(52, 48, 22, (54,)))
    light(w, 52, -4, 150, 84, 9)
    figure(w, 52, 48, 'jacob', 1.06, arms=(None, None), look=0)
    figure(w, 28, 100, 'manasseh', .72, arms=((-5, 44), (5, 44)))
    figure(w, 76, 104, 'ephraim', .66, arms=((-5, 44), (5, 44)))
    t = At(52, 48, 1.06)
    arm(w, t, CAST['jacob'], 13, (-20, 36), 1, True)
    arm(w, t, CAST['jacob'], -13, (21, 41), -1, True)
    return w
