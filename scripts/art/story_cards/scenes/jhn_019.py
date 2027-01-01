"""jhn-019 Fields Ready for Harvest"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Look up! The fields are ready to harvest.”'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 60, 100))
    w.add(arch(), ['8fd3ec', '6fbfe4', 'bfe9f5'], rays(52, 74, 22, (48,)))
    w.add(under((-4, 78), (30, 70), (70, 74), (108, 68)), ['f7c04a', 'ffd86a', 'e8a83c'], rays(52, 40, 40, (50,)))
    figure(w, 31, 66, 'philip', .8, 'open', arms=((-20, 0), (12, 44)), look=2, tall=50)
    figure(w, 73, 64, 'john', .8, 'smile', arms=((-12, 44), (22, -2)), look=-2, tall=54)
    w.add(under((-4, 114), (52, 108), (108, 114)), ['e8a83c', 'd8962e', 'f0b44c'], X // 7)
    for k, (x, a) in enumerate(((9, -6), (22, 4), (35, -4), (48, 3), (61, -3), (74, 5), (87, -4), (98, 4))):
        ear(w, x, 152, .86 + .08 * (k % 2), a, rows=4)
    return w
