"""gen-021 Into the Ark, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Birds of every kind, seven pairs of each, fly to the ark.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 90))
    w.add(arch(), ['8fd3ec', 'fff0b8', 'bfe9f5', '6fbfe4'], rays(52, 100, 24, (52, 78)), pick=lambda c: c % 1000 + c // 1000)
    hills(w, 128, ['86c74a', '6db442', 'a3d656'], 17, 60, 3)
    ark(w, 52, 136, .92)
    R, B, G, Y_ = ('e8372f', 'f25c54', 'c42a28'), ('3d8ad6', '5aa6e4', '2b6fc2'), ('5fb648', '78c24f', '3f9b4a'), ('ffd447', 'ffe27a', 'f7b733')
    W_ = ('ffffff', 'e6eef8', 'd3e0f0')
    for x, y, f, c, s in ((52, 20, 1, W_, .5), (32, 34, 1, R, .46), (72, 36, -1, R, .46), (18, 56, 1, B, .46), (86, 58, -1, B, .46), (44, 48, 1, Y_, .42), (62, 52, -1, Y_, .42), (14, 80, 1, G, .46), (90, 82, -1, G, .46), (32, 68, 1, W_, .42), (74, 72, -1, RAVEN, .42)):
        bird(w, x, y, s, f, c)
    return w
