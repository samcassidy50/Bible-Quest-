"""gen-027 The Rainbow Promise, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Noah lifts his hands to the rainbow, with every living creature around him.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 105))
    w.add(arch(), ['7a94c4', '94aad0', '8aa4cc', 'a8bcdc'], shards(34, 14))
    rainbow(w, 14, 116, 100, 6.4)
    hills(w, 104, ['86c74a', '6db442', 'a3d656'], 17, 60, 4)
    figure(w, 40, 78, 'noah', .82, arms=((-24, -12), (24, -12)))
    lion(w, 82, 122, .6, -1)
    sheep(w, 16, 142, .6)
    sheep(w, 84, 144, .56, -1)
    bird(w, 30, 30, .56, 1)
    hills(w, 146, ['4c9a3f', '3d8540'], 3, 60, 2)
    return w
