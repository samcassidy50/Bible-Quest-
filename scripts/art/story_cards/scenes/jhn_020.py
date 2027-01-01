"""jhn-020 The Town Believes"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The whole town comes: “Now we have heard Him ourselves!”'
STATUS = 'draft'


def scene() -> Win:
    w = Win((20, 60, 110))
    w.add(arch(), ['bfe9f5', 'fff3cf', '8fd3ec', 'ffe9a0'], rays(-12, 40, 36, (52, 84)), pick=lambda c: c % 1000 + c // 1000)
    town(w, 84, 8, ('fffaf0', 'f0e6d4', 'ffffff'), 4, 100, 5, 42, '7a6a8c')
    w.add(under((-4, 84), (52, 80), (108, 84)), ['e8c88a', 'dcb878', 'f0d49c'], shards(45, 3))
    figure(w, 22, 68, 'builder-3', .7, 'smile', arms=((-9, 46), (9, 46)), look=2)
    figure(w, 82, 68, 'wife-1', .7, 'smile', arms=((-9, 46), (9, 46)), look=-2)
    figure(w, 52, 66, 'samaritan', .86, 'smile', arms=(None, None))
    figure(w, 27, 106, 'child-1', .56, 'smile', arms=((-20, -2), (12, 44)))
    figure(w, 77, 106, 'child-2', .56, 'smile', arms=((-12, 44), (20, -2)))
    for k in (-1, 1):
        arm(w, At(52, 66, .86), CAST['samaritan'], k * 12.5, (k * 7, 42), k, False)
    return w
