"""gen-142 Back to Egypt, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Honey and nuts, spices and money: gifts for the man in Egypt.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 80, 95))
    w.add(arch(), ['a83c34', 'c04a40', '8a2c2a', 'd05a48'], rays(52, 66, 22, (44, 64)))
    w.add(ell(52, 66, 43, 43), ['ffe9b0', 'ffd88a', 'fff3cf'], rays(52, 66, 22))
    jar(w, 30, 100, 1.8, 'f0a828', 'fff0c0')
    jar(w, 78, 98, 1.5, '3f8f7a', 'f0d0a0')
    sack(w, 54, 100, 1.25, ('d8b078', 'c8a068'), full=True)
    for x, y in ((46, 70), (54, 67), (62, 70)):
        w.add(blob((x, y - 6), (x + 4, y), (x, y + 5), (x - 4, y)), 'b8743c', fine=1.0)
    w.add(under((-4, 100), (108, 100)), ['b06c36', 'c07c40', '9a5a2c'], X // 20)
    bag(w, 20, 134, 1.4)
    bag(w, 46, 138, 1.4)
    for x, y in ((66, 130), (76, 126), (86, 131), (71, 139), (82, 140), (93, 138)):
        coin(w, x, y, 4.4)
    return w
