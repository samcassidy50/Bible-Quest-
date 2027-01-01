"""jhn-016 Living Water"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'At the hot noon hour, someone asks the Samaritan woman for a drink.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((26, 50, 110))
    w.add(arch(), ['8fd3ec', 'bfe9f5', 'fff3cf', '6fbfe4'], rays(36, 22, 30, (44, 70)), pick=lambda c: c % 1000 + c // 1000)
    w.add(ell(36, 24, 9, 9), 'fffdf0')
    w.add(under((-4, 90), (30, 80), (70, 86), (108, 78)), ['f0cf8a', 'e6c076', 'f7dc9e'], shards(50, 5))
    figure(w, 64, 56, 'samaritan', .96, 'open', arms=((-14, 44), (22, 44)), look=-3)
    well(w, 48, 146, 1.35)
    jar(w, 84, 118, 1.15, 'c8643a')
    return w
