"""gen-133 Seven Good Years, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Two dreams with one meaning: God is showing Pharaoh what He is about to do.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 90))
    w.add(arch(), ['3a2f86', '2b2f86', '4a3f9a', '24409a'], rays(52, -8, 22, (50, 80)))
    light(w, 52, -4, 156, 74, 9)
    bubble(w, 24, 48, 18, 18, (40, 72), ['bfe4a0', 'd4eeb8'])
    cow(w, 22, 57, .42)
    bubble(w, 80, 48, 18, 18, (64, 72), ['ffe9b0', 'f7d98a'])
    ear(w, 75, 62, .46, -6, rows=4, long=12)
    ear(w, 85, 62, .46, 6, rows=4, long=12)
    figure(w, 52, 82, 'joseph-egypt', .86, 'open', arms=((-20, 4), (20, 4)))
    return w
