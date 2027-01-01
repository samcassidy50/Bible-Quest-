"""jhn-041 The First Stone, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = '“Whoever has never sinned, let him throw the first stone.” The oldest lets his stone fall.'
STATUS = 'option'


def scene() -> Win:
    w = Win((20, 40, 96))
    w.add(arch(), ['d8a070', 'e8b884', 'c88c60', 'f4cc9c'], rays(-10, -10, 26, (74, 108, 144)), pick=lambda c: c % 1000 + c // 1000)
    w.add(under((-4, 124), (108, 124)), ['9a6a4a', '8a5c40', 'aa7a58'], bricks(10, 26))
    walker(w, 86, 62, 'pharisee', .5, 110)
    figure(w, 46, 56, 'pharisee-2', 1.02, 'sad', 92, arms=(None, (7, 36)), look=-2, shut=True)
    arm(w, At(46, 56, 1.02), CAST['pharisee-2'], -12.5, (-28, 42), -1, False)
    for q in (-4, 0, 4):
        w.dot(stroke(1.1, (18 + q, 108), (18 + q, 114), (18 + q, 119)), 'fff3cf')
    rock(w, 18, 138, 10)
    return w
