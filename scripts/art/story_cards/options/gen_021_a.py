"""gen-021 Into the Ark, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Two by two, up the ramp and into the ark.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 80, 90))
    w.add(arch(), ['5a7ab0', '7a94c4', '4a689c', '94aad0'], shards(34, 4))
    cloud(w, 22, 34, .9)
    cloud(w, 80, 30, 1)
    hull = blob((-10, 50), (20, 57), (52, 60), (84, 57), (114, 50), (104, 118), (52, 126), (0, 118))
    w.add(hull, ['9a5a2c', 'b06c36', '8a4e26', 'c07c40'], bricks(10, 25))
    w.add(poly([(32, 66), (72, 66), (72, 122), (32, 122)]), ['ffd86a', 'ffe98a'], rays(52, 62, 18))
    w.add(under((-4, 122), (52, 126), (108, 122)), ['86a04a', '768f40', '98b058'], shards(80, 17))
    w.add(poly([(34, 112), (70, 112), (92, 152), (12, 152)]), ['c98d4a', 'b87a3c', 'd69c58'], Y // 7)
    giraffe(w, 43, 113, .42)
    giraffe(w, 61, 113, .42, -1)
    elephant(w, 33, 131, .52)
    elephant(w, 71, 131, .52, -1)
    sheep(w, 38, 147, .56)
    sheep(w, 66, 147, .56, -1)
    return w
