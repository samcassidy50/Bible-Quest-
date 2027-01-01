"""jhn-102 Follow Me"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“You follow Me.” John writes it down, and the whole world has no room for all the books about Jesus.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((72, 40, 90))
    wall(w, ('8a4a5a', '7a3e50', '9a5668'), 13, 24)
    hole = blob((54, 84), (53, 46), (71, 24), (89, 46), (88, 84)) & (Y + .5 < 84)
    w.add(hole, ['bfe9f5', 'fff3cf', '9ad8ee', 'ffe9a0'], rays(71, 0, 24, (48,)), pick=lambda c: c % 1000 + c // 1000)
    w.add(hole & under((40, 64), (62, 58), (78, 60), (108, 64)), ['6db442', '86c74a'], X // 13)
    w.add(hole & blob((60, 88), (68, 76), (79, 69), (72, 60), (76, 59), (88, 69), (80, 78), (80, 88)), 'fff3c0', fine=True)
    for x, y in ((66, 113), (93, 113), (80, 103), (68, 93), (94, 93), (10, 113), (9, 102), (12, 91)):
        roll(w, x, y, 1.05, 0, tie=('c23a3a', '2b6fc2', '3f9b4a')[int(x + y) % 3])
    figure(w, 34, 64, 'john', .94, 'smile', arms=(None, None), look=1)
    table(w, 52, 120, 112, 40)
    w.add(poly([(12, 121), (17, 106), (49, 106), (55, 121)]), 'fff6dc')
    for k in (110, 113.5, 117):
        w.dot(stroke(.9, (22, k), (29, k + .6), (37, k)), '8a6a4a')
    t = At(34, 64, .94)
    arm(w, t, CAST['john'], -12.5, (-15, 50), -1, False)
    arm(w, t, CAST['john'], 12.5, (14, 51), 1, False)
    w.add(blob((45, 115), (49, 101), (57, 92), (57, 101), (49, 110)), 'ffffff', fine=1.0)
    for x, y in ((14, 133), (40, 137), (68, 134), (92, 137), (26, 145), (54, 146), (80, 145)):
        roll(w, x, y, 1.05, 0, tie=('c23a3a', '2b6fc2', '3f9b4a')[int(x + y) % 3])
    return w
