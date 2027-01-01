"""jhn-022 Pick Up Your Mat"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Pick up your mat and walk!” After thirty-eight years he can stand.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 60, 90))
    w.add(arch(), ['7ac0e8', '9cd4f4', '68b0dc'], rays(52, -10, 20, (36,)))
    w.add(box(-4, 28, 108, 35), ['c8743c', 'b8642e'], X // 13)
    w.add(box(-4, 35, 108, 76), ['f4ead6', 'e8dcc4', 'fdf6e6'], bricks(9, 15))
    for k in range(5):
        doorway(w, 14 + k * 19, 76, 10, 30, '4a5a94', 'd8b888')
    w.add(box(-4, 75, 108, 154), ['d8c8b0', 'c8b89e', 'e4d6c0'], bricks(9, 26))
    w.add(ell(52, 98, 47, 17), ['2486c2', '3aa0cf', '1d6fae'], waves(7, 1.5, 34, 20))
    figure(w, 48, 89, 'lame-man', .74, 'smile', arms=((-22, 4), None), tall=78)
    m = At(68, 108, 1, 1, 14)
    w.add(m.stroke(13, (0, 0), (0, -28)), ['d8a050', 'c23a3a', 'e8b868'], m.down(7), pick=lambda c: c, fine=True)
    w.add(m.ell(0, -30, 7, 5), 'f0d090', fine=True)
    w.dot(m.stroke(1, (3.5, -30), (0, -27.6), (-3.6, -30), (0, -32.4), (1.5, -30)), '8a5a2c')
    arm(w, At(48, 89, .74), CAST['lame-man'], 12, (28, 24), 1, True)
    return w
