"""gen-125 Joseph Says No, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'An open door, an empty cloak, and the light outside.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 70, 85))
    wall(w, ['8a5a70', '7a4c62', '9a6a80'], 14, 26)
    band(w, 22, 28, ['2b8fb8', 'f7c04a', 'c23a3a', 'f7c04a'], 7)
    w.add(poly([(26, 38), (78, 38), (78, 120), (26, 120)]), ['f7c04a', 'e8a83c'], Y // 12)
    w.add(poly([(32, 44), (72, 44), (72, 120), (32, 120)]), ['bfe9f5', 'fff3cf', '8fd3ec', 'ffe9a0'], rays(52, 92, 20))
    w.add(ell(52, 92, 10, 10) & (Y < 104), 'fffdf0', fine=True)
    w.add(poly([(32, 100), (72, 100), (72, 120), (32, 120)]), ['a3d656', '86c74a'], X // 11, fine=True)
    back(w, 52, 84, 'joseph-egypt', .3)
    w.add(under((-4, 120), (108, 120)), ['b8704a', 'a86040', 'c88058'], rays(52, 80, 26, (54,)))
    w.add(poly([(32, 120), (72, 120), (92, 156), (12, 156)]), ['ffe98a', 'fff3c0'], rays(52, 70, 30))
    w.add(blob((28, 130), (40, 122), (54, 126), (68, 121), (80, 130), (76, 140), (62, 138), (52, 144), (38, 139), (26, 141)), ['c23a3a', 'd8504a', 'a82e30'], rays(54, 116, 24))
    return w
