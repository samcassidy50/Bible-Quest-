"""jhn-041 The First Stone, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'She stands alone and safe in the light, with the stones at her feet. “I do not condemn you either.”'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 46, 96))
    w.add(arch(), ['7a5aa0', '8c6cb0', '6a4a90', 'a080c0'], rays(52, 170, 28, (70, 104, 136)))
    w.add(under((-4, 122), (108, 122)), ['a88ab0', '987aa4', 'b89ac0'], bricks(10, 26))
    light(w, 52, -6, 150, 84, 13)
    figure(w, 52, 60, 'c-accused', .98, 'smile', 84, arms=((-9, 36), (9, 36)))
    for x, y, r in ((12, 138, 10), (30, 146, 9), (74, 146, 10), (93, 137, 11)):
        rock(w, x, y, r)
    return w
