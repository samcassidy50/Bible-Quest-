"""jhn-047 Mud on His Eyes"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'With mud on his eyes, the blind man washes in the pool of Siloam.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((34, 40, 98))
    w.add(arch(), ['d8c49c', 'c8b288', 'e6d6b0', 'bca67c'], bricks(14, 26))
    beam(w, (6, -2), (40, -8), (-8, 130), (74, 130))
    bust(w, 52, 58, 'blind-man', 1.5, 'smile', shut=True)
    patches(w, 52, 58, 1.5, ((21, 27), (-19, 30)))
    for k, turn in ((-1, 12), (1, -6)):
        t = At(52 + k * 7.4, 55.6, 1.0, k, turn)
        w.add(t.blob((-5, -2), (-1, -5), (5, -4), (7.5, 0), (5, 4), (5, 10), (2, 11), (1, 5), (-3, 6), (-5.5, 2)), '7c6444', var=.03, fine=True)
        for q in ((-2, -1.6, 1.3), (3, 1, 1.1), (3.4, 6.6, 1)):
            w.dot(t.ell(q[0], q[1], q[2], q[2] * .7), 'a48a64')
    for x, y, r in ((45, 66, 1.6), (60, 67, 1.2)):
        w.dot(ell(x, y, r, r), '7c6444')
    sea(w, 122, ('2fb0d0', '4cc4e0', '1f98c0', '7ad8ec'), 9, 0, 2)
    p = CAST['blind-man']
    for k in (-1, 1):
        t = At(52, 104, 1, k)
        w.add(t.stroke(15, (40, 14), (27, 12), (19, 7)), p['robe'][1], fine=True)
        w.add(t.blob((20, 13), (23, 3), (20, -4), (15, -7), (11, -3), (1, 1), (0, 10), (8, 15)), p['skin'], var=.02, fine=True)
        for q in (4, 8):
            w.dot(t.stroke(.9, (2, q), (9, q + 2), (14, q)), '7a4a2c')
    w.add(ell(52, 103.5, 12, 4), '9ae8f8', fine=True)
    for x, y in ((44, 121), (52, 124), (60, 120)):
        w.add(blob((x, y - 5), (x + 2.6, y + 1), (x, y + 3.4), (x - 2.6, y + 1)), '9ae8f8', fine=1.0)
    return w
