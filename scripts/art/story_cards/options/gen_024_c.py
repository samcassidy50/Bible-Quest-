"""gen-024 The Raven and the Dove, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The ark comes to rest on the mountains, and the water goes down.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    w.add(arch(), ['ffd88a', 'bfe9f5', 'fff0b8', '8fd3ec'], rays(52, 56, 26, (40,)), pick=lambda c: c % 1000 + c // 1000)
    w.add(poly([(-8, 122), (16, 80), (32, 98), (20, 130)]) | poly([(112, 122), (90, 76), (72, 100), (86, 130)]), ['8a94b8', '9aa4c8', '7a84a8'], shards(90, 4))
    w.add(poly([(-10, 136), (30, 82), (40, 76), (66, 76), (76, 84), (114, 136)]), ['8a7a94', '9a8aa4', '7a6a86', 'a898b0'], shards(70, 9))
    ark(w, 52, 80, .74)
    for x, y in ((24, 104), (82, 106), (50, 100)):
        leaf(w, x, y, -6, -11, '5fb648')
        leaf(w, x, y, 7, -10, '78c24f')
    sea(w, 122, high=8)
    bird(w, 19, 60, .5, 1)
    return w
