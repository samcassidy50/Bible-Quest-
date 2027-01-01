"""jhn-045 Whose Children?, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = "“If you were Abraham's children, you would do what Abraham did.” Abraham lifts his hands to God."
STATUS = 'option'


def scene() -> Win:
    w = Win((30, 40, 96))
    w.add(arch(), ['1f2468', '2b2f86', '3a2f86', '24409a'], rays(52, 170, 18, (100, 130)))
    for x, y, r in ((17, 46, 3), (70, 30, 2.6), (78, 48, 3.2), (90, 58, 2.4), (82, 70, 2.6), (66, 46, 2), (94, 78, 2.8), (75, 84, 2.2)):
        w.dot(star(x, y, r), 'fff0a0')
    light(w, 40, -6, 150, 70, 11)
    hills(w, 112, ['5a4a7a', '4e406c', '66568a'], 4, 40, 3)
    tent(w, 88, 128, .8, ('c88a5a', 'b87a4c', 'd89a6a'))
    figure(w, 40, 64, 'abraham', .96, 'smile', 90, arms=((-27, 0), (27, 0)))
    return w
