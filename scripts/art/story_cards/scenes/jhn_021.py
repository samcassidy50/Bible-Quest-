"""jhn-021 Your Son Lives"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Your child is alive!” The servant meets the father on the road.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 40, 100))
    w.add(arch(), ['f7c8a0', 'ffdcb4', 'f0b48c'], rays(52, 40, 26, (50, 80)))
    w.add(under((-4, 96), (30, 88), (74, 92), (108, 84)), ['8ab85a', '78a84c', '9cc86a'], shards(50, 3))
    w.add(poly([(46, 90), (58, 90), (92, 154), (12, 154)]), ['f0d8a0', 'e4c888'], rays(52, 60, 30), pick=lambda c: c)
    bubble(w, 50, 37, 29, 24, (70, 80), '7ab8e8')
    w.add(blob((36, 72), (38, 54), (50, 48), (62, 54), (64, 72)) & ell(50, 37, 28, 23), CAST['child-1']['robe'], fine=True)
    head(w, 50, 33, 'child-1', 'smile', .74)
    w.add(ell(50, 37, 28, 23) & (Y > 52), ['c23a5a', 'd4506c'], X // 10, fine=True)
    for k in (-1, 1):
        arm(w, At(50, 33, .74), CAST['child-1'], k * 12.5, (k * 21, 4), k, True)
    figure(w, 77, 87, 'servant', .7, 'open', arms=((-20, 2), (14, 40)), look=-3)
    figure(w, 28, 85, 'official', .76, 'smile', arms=((-20, 4), (20, 4)), look=3)
    return w
