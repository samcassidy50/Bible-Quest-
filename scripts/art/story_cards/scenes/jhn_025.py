"""jhn-025 A Greater Witness"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'John was a lamp that burned and shone, and people were glad of his light.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((69, 70, 75))
    w.add(arch(), ['3a2a24', '4a342a', '2e221e', '5a4030'], rays(69, 74, 22, (34, 58)))
    w.add(ell(69, 74, 34, 34), ['c86a24', 'd87c30'], rays(69, 74, 16))
    w.add(ell(69, 74, 23, 23), ['f7b040', 'ffc860'], rays(69, 74, 16, (), .03))
    w.add(box(-4, 118, 108, 154), ['7a4a34', '6a3e2c', '8a563c'], bricks(10, 26))
    w.add(box(14, 108, 90, 119), ['a87850', 'b88860', '98683f'], X // 19)
    lamp(w, 40, 109, 1.25)
    return w
