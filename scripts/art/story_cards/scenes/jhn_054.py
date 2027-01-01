"""jhn-054 My Sheep Hear My Voice"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'In the cold of winter, the sheep lift their heads to the voice they know.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((30, 30, 110))
    w.add(arch(), ['6fa0d8', '94bce6', '4f86c8', 'b4d2ee'], shards(36, 3))
    for x in (6, 98):
        w.add(box(x - 8, 24, x + 8, 156), ['b4bcd8', 'a4aecc'], Y // 17)
        w.add(box(x - 12, 20, x + 12, 30), 'f4f6fa')
    slant(w, 30, -4, 54, 156, 12, 78, ('fffdf0', 'fff3c0', 'ffeaa0'))
    def face(x, y, s, wool):
        t = At(x, y, s)
        w.add(t.ell(0, 46, 34, 34) | t.ell(-22, 34, 15, 15) | t.ell(22, 34, 15, 15), wool, shards(110, 5))
        for k in (-1, 1):
            w.add(t.blob((k * 11, -6), (k * 22, -10), (k * 29, -2), (k * 22, 4), (k * 11, 4)), '8a6b52', fine=True)
        w.add(t.blob((-12, -10), (0, -15), (12, -10), (11, 8), (7, 22), (0, 25), (-7, 22), (-11, 8)), '6b5240')
        w.add(t.ell(0, -14, 13, 9) | t.ell(-9, -10, 7, 6) | t.ell(9, -10, 7, 6), wool[0], fine=True)
        for k in (-1, 1):
            w.dot(t.ell(k * 6.5, 1, 2.3, 3), '17121f')
            w.dot(t.ell(k * 6.5 - 1, -.8, 1, 1.1), 'ffffff')
        w.dot(t.stroke(1.3, (-3, 15), (0, 17), (3, 15)), 'e8b0a0')
        w.dot(t.stroke(1.3, (0, 17), (0, 19.5)), 'e8b0a0')
        w.dot(t.stroke(1.2, (-3.4, 20), (0, 21.2), (3.4, 20)), 'e8b0a0')
    face(23, 62, .78, ['f0e4cf', 'e4d8c4'])
    face(82, 68, .78, ['f0e4cf', 'e8dcc8'])
    face(52, 94, 1.1, ['fff8ea', 'fffdf6', 'f0e4cf'])
    return w
