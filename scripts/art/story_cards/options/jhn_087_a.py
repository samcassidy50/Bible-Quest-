"""jhn-087 Before the Rooster Crows, option A"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Peter says it three times: “I am not.” And right then, the rooster crows.'
STATUS = 'option'


def scene() -> Win:
    w = Win((70, 40, 90))
    day(w, 86, -8, ('f7a080', 'ffd88a', 'e88aa0', 'fff0b8'), (54, 90))
    hills(w, 82, ['8a6a98', '7a5a8c', '9a7aa6'], 4, 40, 3)
    w.add(under((-4, 98), (108, 98)), ['a8846a', '98745c', 'b8947a'], bricks(12, 24))
    w.add(poly([(-4, 94), (108, 94), (108, 101), (-4, 101)]), ['c8a488', 'b89478'], X // 17)
    rooster(w, 62, 94, 1.02, 1)
    figure(w, 22, 96, 'peter', .74, 'sad', arms=((-5, 46), (9, 44)), look=-2, shut=True)
    return w
