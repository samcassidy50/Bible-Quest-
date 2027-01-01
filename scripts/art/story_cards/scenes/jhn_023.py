"""jhn-023 Healed on the Sabbath"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“It is the Sabbath! You may not carry your mat.”'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 70, 100))
    w.add(arch(), ['c8605a', 'd87068', 'b8504e'], rays(52, 176, 26, (70, 104)))
    for x in (8, 96):
        w.add(box(x - 7, 20, x + 7, 130), ['f0d8a8', 'e0c490'], (X - x + 60) // 7, pick=lambda c: c)
    ground(w, 126, ('8a5a6a', '7a4c5c', '9a6878'))
    figure(w, 22, 62, 'pharisee', .8, 'sad', arms=((-10, 46), (21, 2)), look=3)
    figure(w, 83, 60, 'pharisee-2', .82, 'sad', arms=((-21, 2), (10, 46)), look=-3)
    figure(w, 52, 92, 'lame-man', .72, 'flat', arms=(None, None))
    w.add(stroke(11, (31, 128), (52, 129), (73, 128)), ['d8a050', 'b87a34', 'e8b868'], X // 7, pick=lambda c: c, fine=True)
    for k in (-1, 1):
        arm(w, At(52, 92, .72), CAST['lame-man'], k * 12.5, (k * 15, 47), k, True)
    return w
