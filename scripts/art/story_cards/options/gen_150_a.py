"""gen-150 “Bring My Father Here”, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph throws his arms around his brother Benjamin, and they both cry.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 88))
    w.add(arch(), ['f7a8b0', 'ffd08a', 'f58fa8', 'ffe2a8'], rays(52, 70, 24, (62,)), pick=lambda c: c % 1000 + c // 1000)
    light(w, 52, -4, 156, 96, 9)
    hug(w, 39, 62, 'joseph-egypt', 'benjamin', 1.08, 1, drop=8)
    for x, y in ((37, 67.5), (48, 67.5), (69, 76)):
        w.dot(ell(x, y, 1.2, 2), '4aa8e0')
    return w
