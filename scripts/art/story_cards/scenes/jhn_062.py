"""jhn-062 Mary’s Perfume"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Mary pours out all her costly perfume, and its sweet smell fills the whole house.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((76, 70, 92))
    w.add(arch(), ['8a3a5a', '9c4868', '7a304e', 'a8567a'], shards(38, 14))
    slant(w, 84, -6, 80, 160, 9, 52)
    w.add(under((-4, 134), (52, 132), (108, 134)) & (X < 56), ['6a4430', '5a3826', '7a5038'], X // 18)
    for pts in (((60, 84), (50, 62), (62, 48), (52, 32), (60, 24), (66, 31), (61, 36)), ((32, 54), (20, 44), (30, 32), (40, 36), (36, 44), (31, 41))):
        w.add(stroke(3.6, *pts), 'ffc8b0', fine=1.0)
    for x, y in ((14, 62), (44, 22), (70, 58), (88, 48), (74, 34)):
        w.add(star(x, y, 4.6), 'ffe9b0', fine=1.0)
    kneeling(w, 36, 80, 'mary-bethany', .98, 1, 'smile', arms=(None, None), look=2, shut=True)
    t = At(70, 93, 1.3, 1, 118)
    w.add(stroke(5.5, (80, 106), (82, 124), (82, 156)), ['f0a030', 'f7b733'], Y // 13, fine=True)
    w.add(t.blob((-6, 9), (-11, -3), (-6, -11), (-4, -17), (4, -17), (6, -11), (11, -3), (6, 9)), ['e4d4f0', 'd0bce4'], t.across(8), fine=True)
    w.add(t.stroke(3.4, (-5.5, -18), (5.5, -18)), 'f7c04a', fine=1.0)
    arm(w, At(36, 80, .98), CAST['mary-bethany'], -9, (24, 24), -1, False)
    arm(w, At(36, 80, .98), CAST['mary-bethany'], 11, (30, 29), 1, False)
    return w
