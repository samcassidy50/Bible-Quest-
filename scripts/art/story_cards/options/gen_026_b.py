"""gen-026 A New Beginning, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'From one family, homes and children spread out over the whole earth.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 34, 100))
    w.add(arch(), ['ffd88a', 'bfe9f5', 'fff0b8', '8fd3ec'], rays(52, 44, 26, (36,)), pick=lambda c: c % 1000 + c // 1000)
    hills(w, 56, ['b0d8a0', '9ccc8c'], 5, 60, 4)
    ark(w, 52, 56, .26)
    tent(w, 24, 70, .3)
    tent(w, 82, 70, .3, ('c86a5a', 'b85a4c', 'd87a68'))
    hills(w, 72, ['a3d656', '86c74a'], 9, 70, 4, 2)
    tent(w, 50, 90, .46, ('7a9ad0', '6a8ac0', '8aaae0'))
    tent(w, 90, 92, .44)
    tent(w, 12, 94, .46, ('b07ac0', 'a06ab0', 'c08ad0'))
    hills(w, 94, ['6db442', '5fa83c', '86c74a'], 17, 70, 4)
    for x, y, a in ((32, 90, 'wife-1'), (70, 90, 'japheth')):
        figure(w, x, y, a, .36)
    hills(w, 122, ['4c9a3f', '3d8540', '5fb648'], 3, 70, 3, 1)
    for x, y, a, s, h in ((18, 108, 'shem', .46, ((-5, 46), (18, 34))), (36, 120, 'child-1', .34, ((-18, 18), (18, 18))), (52, 118, 'child-2', .36, ((-18, 18), (18, 18))), (69, 121, 'child-3', .33, ((-18, 18), (18, 18))), (87, 108, 'wife-2', .46, ((-18, 34), (5, 46)))):
        figure(w, x, y, a, s, arms=h)
    return w
