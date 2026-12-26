"""gen-009 The Tricky Serpent, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Did God really say…?” The serpent whispers to the woman from the tree.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((38, 60, 85))
    w.add(arch(), ['c9a4d8', '9a6ab0', 'f0b8a8', '7a5aa8'], rays(30, 84, 20, (40, 62)), pick=lambda c: c % 1000 + c // 1000)
    w.add(ell(52, 14, 50, 18) | ell(90, 30, 20, 14), DARK_LEAVES, shards(120, 21))
    w.add(blob((92, 150), (90, 100), (92, 60), (84, 36), (110, 30), (110, 150)), BARK, Y // 13)
    w.add(poly(smooth([(110, 46), (84, 42), (52, 38), (30, 26)], False) + smooth([(28, 20), (52, 31), (84, 33), (110, 34)], False)), BARK, X // 15)
    for x, y in ((32, 38), (56, 47)):
        w.dot(stroke(1.2, (x, y - 13), (x, y - 5)), '7a4a26')
        berry(w, x, y, 'f04a3a', 5.5)
    skin = ['9ccc3c', 'c8dc4a', '6faa34']
    w.add(blob((86, 30), (80, 40), (84, 56), (92, 70), (88, 80), (78, 78), (76, 70), (69, 72), (70, 84), (84, 89), (98, 82), (100, 66), (92, 52), (92, 38), (96, 28)), skin, Y // 8)
    w.add(blob((82, 82), (74, 90), (64, 90), (58, 84), (60, 77), (70, 71), (80, 73)), 'c8dc4a', var=.02)
    w.dot(ell(69, 78, 2.3, 2.3), 'fff6c8')
    w.dot(ell(68.4, 78, .8, 2), '7a1f1f')
    for y in (83, 87):
        w.dot(stroke(1, (60, 85), (55, 85.4), (52, y)), 'e8372f')
    figure(w, 30, 80, 'eve', 1.05, 'flat', arms=(None, None), look=3)
    w.add(under((-4, 122), (14, 117), (32, 124), (52, 119), (72, 125), (90, 119), (108, 124)), DARK_LEAVES, shards(120, 6))
    return w
