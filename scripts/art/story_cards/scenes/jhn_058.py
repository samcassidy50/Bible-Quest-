"""jhn-058 The Resurrection and Life"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Yes, Lord. I believe.” Martha lifts her face to the light.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((70, 20, 105))
    w.add(arch(), ['f7b04a', 'ffc868', 'f09838', 'ffd88a'], rays(96, -14, 40, (70, 110)), pick=lambda c: c % 1000 + c // 1000)
    hills(w, 92, ['c8783c', 'b8682f', 'd88c4c'], 3, 50, 4)
    house(w, 12, 96, 20, 22, door=True)
    slant(w, 92, -6, 56, 160, 9, 74)
    bust(w, 50, 64, 'martha', 1.3, 'smile', arms=((-4, 43), (4, 41)), look=2)
    return w
