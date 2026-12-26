"""gen-007 The Garden of Eden, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The first gardener: God gives the man the garden to work and take care of.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 26, 105))
    w.add(arch(), ['bfe9f5', 'fff3cf', '8fd3ec', 'ffe9a0'], rays(20, 14, 34, (40, 70)), pick=lambda c: c % 1000 + c // 1000)
    hills(w, 78, ['86c74a', '6db442', 'a3d656'], 17, 60)
    trunk(w, 88, 56, 112, 4)
    crown(w, 86, 42, 18, fruit='f7a823')
    trunk(w, 12, 62, 110, 3.4)
    crown(w, 12, 54, 14, cols=['2f7f6a', '3f9b7a', '27685e'], seed=8, fruit='c86ad0')
    figure(w, 50, 60, 'adam', .95, arms=(None, None))
    w.add(under((-4, 106), (22, 101), (52, 104), (82, 101), (108, 106)), LEAVES, shards(130, 6))
    # the sapling between his hands
    w.add(blob((36, 132), (38, 118), (62, 118), (64, 132), (50, 137)), ['7a4a26', '8f5a2e'], X // 10)
    w.dot(stroke(2, (50, 118), (49, 109), (50, 98)), '2f7f3f')
    for a, b, dx, dy in ((50, 106, 13, -7), (50, 108, -13, -7), (50, 100, 9, -11), (50, 100, -8, -11)):
        leaf(w, a, b, dx, dy, '9ad84a')
    for k in (-1, 1):
        arm(w, At(50, 60, .95), CAST['adam'], k * 14, (k * 15, 66), k, False)
    for x, y, c in ((12, 118, 'f08fc0'), (14, 138, 'ffd447'), (90, 118, 'ffd447'), (88, 138, 'e8372f')):
        flower(w, x, y, c)
    return w
