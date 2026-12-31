"""gen-132 Seven Fat Cows, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Seven full heads of grain on one stalk, and seven dried up by the east wind.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 50, 95))
    w.add(arch(), ['ffe9b0', 'ffd88a', 'e8b878', 'fff3cf'], rays(34, -8, 24, (54, 86)), pick=lambda c: c % 1000 + c // 1000)
    w.add(under((-4, 130), (52, 126), (108, 130)), ['8a5a2e', '7a4a26', '9a6636'], shards(60, 9))
    G, D = ('f7c04a', 'ffd86a'), ('a89468', '988458')
    for x, cols, st, s in ((31, G, 'b9962e', 1.0), (80, D, '8a7a50', .72)):
        w.add(stroke(3.4, (x, 142), (x, 60)), st, fine=True)
        for k in (0, 1, 2):
            for sd in (-1, 1):
                y = 118 - k * 20
                w.add(stroke(2.6, (x, y + 8), (x + sd * 7 * s, y - 2)), st, fine=1.0)
                ear(w, x + sd * 5 * s, y + 4, .78 * s, sd * 30, cols, st, 4, 4)
        ear(w, x, 64, .95 * s, 0, cols, st, 5, 6)
    for y, x in ((36, 74), (50, 66)):
        w.dot(stroke(1.5, (x + 24, y), (x + 12, y - 4), (x, y), (x - 8, y + 4)), 'ffffff')
    return w
