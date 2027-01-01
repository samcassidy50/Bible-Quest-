"""jhn-061 The Plot, option A"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The leaders put their heads together in the dark and make their plan.'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 108, 74))
    w.add(arch(), ['4a2030', '3c1826', '5a2a3a', '32141f'], bricks(16, 27))
    figure(w, 23, 68, 'pharisee', .92, 'flat', arms=(None, None), look=3)
    figure(w, 81, 68, 'pharisee-2', .92, 'open', arms=(None, None), look=-3)
    figure(w, 52, 56, 'high-priest', .98, 'flat', arms=((-24, 42), (22, 30)))
    w.add(blob((-6, 124), (52, 116), (110, 124), (110, 156), (-6, 156)), ['6a4028', '7c4c32', '5a3420'], rays(52, 60, 40))
    arm(w, At(23, 68, .92), CAST['pharisee'], 10, (15, 54), 1, False)
    arm(w, At(81, 68, .92), CAST['pharisee-2'], -10, (-6, 54), -1, False)
    oil_lamp(w, 46, 146, 1)
    return w
