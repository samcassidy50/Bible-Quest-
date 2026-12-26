"""gen-148 “Take Me Instead”, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Please let me stay here as your slave instead of the boy.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((60, 50, 92))
    w.add(arch(), ['24509a', '1f4488', '2f5fae', '3a6abc'], rays(52, 62, 22, (44, 64)))
    light(w, 60, -4, 156, 80)
    figure(w, 84, 86, 'benjamin', .7, 'sad', arms=((-5, 44), (5, 44)), look=-2)
    figure(w, 42, 62, 'judah', .96, 'open', arms=((-26, 26), (28, 26)), look=-2)
    return w
