"""jhn-072 The Way, Truth and Life"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“There are many homes in My Father’s house.” A shining road leads to a great house with room for all.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 46, 84))
    w.add(arch(), ['7a6ad0', '6a5ac0', '9484e0', 'b4a4f0'], rays(52, 60, 24, (56,)))
    w.add(ell(52, 60, 50, 50), ['ffe9a0', 'fff3c8', 'ffdc88'], rays(52, 60, 24), pick=lambda c: c)
    H = ['fff0c0', 'f8e0a0', 'fff8dc']
    for x0, y0, x1 in ((20, 62, 84), (29, 42, 75), (40, 24, 64)):
        w.add(box(x0, y0, x1, 96), H, bricks(10, 14), fine=True)
        w.add(box(x0 - 2, y0 - 4, x1 + 2, y0), 'f7c04a', fine=1.0)
    def door(x, y, s=1, col='f08a3a'):
        t = At(x, y, s)
        w.add(t.poly((-4, 0), (-4, -8), (4, -8), (4, 0)) | t.ell(0, -8, 4, 4.6), col, fine=1.0)
    for x in (47, 57):
        door(x, 40)
    for x in (36, 47, 57, 68):
        door(x, 59)
    for x in (28, 38, 66, 76):
        door(x, 80)
    w.add(under((-4, 98), (30, 92), (74, 92), (108, 98)), ['5fa86a', '4f985c', '74bc7c'], shards(70, 9))
    w.add(blob((44, 90), (60, 90), (70, 106), (54, 122), (62, 156), (14, 156), (22, 122), (44, 104)), BEAM, rays(52, 60, 30), pick=lambda c: c)
    door(52, 94, 2.1, 'fffdf0')
    figure(w, 91, 100, 'peter', .56, 'smile', arms=(None, (5, 46)), look=-3)
    figure(w, 74, 106, 'thomas', .56, 'open', arms=((-16, 10), (6, 46)), look=-3)
    return w
