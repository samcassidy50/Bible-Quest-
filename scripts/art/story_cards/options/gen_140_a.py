"""gen-140 Jacob’s Sorrow, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“My son will not go down with you.” Jacob holds on to Benjamin.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 88))
    w.add(arch(), ['8a6a4a', '7a5c40', '9a7a56'], rays(52, -6, 26))
    w.add(poly([(52, 24), (80, 66), (84, 130), (20, 130), (24, 66)]), ['ffd88a', 'f7c06a', 'ffe9b0'], rays(52, 74, 20))
    w.add(under((-4, 126), (108, 126)), ['a83c34', 'b84a40', '98302c'], X // 12)
    hug(w, 40, 64, 'jacob', 'benjamin', .96, 1, 'sad', 'sad', drop=10)
    return w
