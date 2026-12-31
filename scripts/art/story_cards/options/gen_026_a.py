"""gen-026 A New Beginning, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'God blesses Noah and his sons: “Have many children, and fill the earth.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 10, 105))
    w.add(arch(), ['8fd3ec', 'bfe9f5', '6fbfe4', 'd8f3f4'], rays(52, 60, 22, (44,)))
    light(w, 52, -6, 112, 96, 8)
    hills(w, 100, ['86c74a', '6db442', 'a3d656'], 17, 60)
    figure(w, 18, 72, 'shem', .62, arms=((-5, 46), (6, 44)))
    figure(w, 86, 72, 'ham', .62, arms=((-6, 44), (5, 46)))
    figure(w, 52, 60, 'noah', .8, arms=((-22, 8), (22, 8)))
    figure(w, 33, 98, 'child-1', .42, arms=((-16, 6), (5, 44)))
    figure(w, 72, 98, 'child-2', .42, arms=((-5, 44), (16, 6)))
    figure(w, 52, 106, 'child-3', .4, arms=((-16, 6), (16, 6)))
    return w
