"""jhn-030 Food That Lasts"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'He leaves the bread that spoils and reaches for the food that lasts forever.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((84, 30, 105))
    w.add(arch(), ['7a4a8c', '8c5a9c', 'a06aa8', '6a3f7c'], rays(100, -6, 26, (60, 92, 124)))
    beam(w, (78, -4), (108, 20), (34, 124), (108, 150))
    w.add(under((-4, 122), (40, 118), (108, 124)), ['5a3a4a', '6a4656', '4c3040'], shards(50, 6))
    figure(w, 57, 58, 'c-young-man', .88, 'smile', 92, arms=((-18, 44), (25, -6)), look=3)
    glory(w, 82, 31, 14, 14)
    loaf(w, 82, 32, 8.5, ('f0b050', 'f8c468'))
    for x, y in ((14, 119), (30, 119), (22, 112)):
        loaf(w, x, y, 9, ('8a7a5a', '988860'), True)
    w.add(poly([(2, 122), (43, 122), (37, 143), (8, 143)]), ['7a5a3a', '6a4c30'], bricks(7, 9), fine=True)
    return w
