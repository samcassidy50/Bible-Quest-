"""gen-138 “You Are Spies!”, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph remembers his dreams: his brothers’ bundles bowed down to his.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    w.add(arch(), ['24509a', '1f4488', '2f5fae', '35308a'], rays(52, 100, 22, (50, 76)))
    bubble(w, 52, 42, 36, 27, (52, 80), ['3a2f86', '2b2f86', '4a3f9a'])
    for x, y, s, a in ((52, 66, 1.15, 0), (27, 62, .68, 34), (77, 62, .68, -34), (38, 65, .5, 28), (66, 65, .5, -28)):
        sheaf(w, x, y, s, a)
    figure(w, 52, 90, 'joseph-egypt', .84, 'flat', arms=((-7, 46), (9, 15)))
    bowing(w, 14, 146, 'dan', .5, 1)
    bowing(w, 90, 146, 'levi', .5, -1)
    return w
