"""gen-130 Pharaoh’s Dreams, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Pharaoh dreams twice in one night.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 110, 85))
    night(w, 52, 120, 10, 3, 40)
    bubble(w, 29, 58, 21, 21, (44, 100), ['bfe4a0', 'd4eeb8'])
    cow(w, 27, 61, .46)
    cow(w, 31, 75, .34, -1, ('a89a94', 'b8aaa4', '988a84'), thin=True)
    bubble(w, 76, 58, 21, 21, (62, 100), ['ffe9b0', 'f7d98a'])
    ear(w, 69, 73, .5, -6, rows=4, long=12)
    ear(w, 78, 73, .5, 6, rows=4, long=12)
    ear(w, 86, 71, .4, 14, ('a89468', '988458'), '8a7a50', 4, 12)
    figure(w, 52, 110, 'pharaoh', .86, 'flat', arms=(None, None), shut=True)
    w.add(poly([(-4, 130), (108, 130), (108, 154), (-4, 154)]), ['c23a3a', 'a82e30', 'd8504a'], X // 14)
    w.add(poly([(-4, 127), (108, 127), (108, 133), (-4, 133)]), ['f7c04a', 'e8a83c'], X // 11, fine=True)
    return w
