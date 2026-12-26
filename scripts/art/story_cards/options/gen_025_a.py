"""gen-025 Out of the Ark, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Noah thanks God at an altar, and God is pleased.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 16, 105))
    w.add(arch(), ['fff0b8', 'bfe9f5', 'ffe08a', '8fd3ec'], rays(52, -8, 26, (50, 80)), pick=lambda c: c % 1000 + c // 1000)
    hills(w, 100, ['a3d656', '86c74a', '6db442'], 17, 60)
    w.add(under((-4, 116), (52, 112), (108, 116)), ['6db442', '5fa83c', '86c74a'], shards(70, 9))
    altar(w, 52, 128, 1.1)
    figure(w, 21, 68, 'noah', .76, arms=((-16, -8), (20, 0)), look=2)
    figure(w, 84, 74, 'noah-wife', .7, arms=((-14, 20), (10, 40)), look=-2)
    flower(w, 14, 142, 'f08fc0')
    flower(w, 90, 142, 'ffd447')
    return w
