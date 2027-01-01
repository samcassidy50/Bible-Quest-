"""jhn-046 Before Abraham, I Am, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = '“Abraham was full of joy that he would see My day. He saw it and was glad.”'
STATUS = 'option'


def scene() -> Win:
    w = Win((84, 34, 100))
    w.add(arch(), ['f8a86a', 'ffcf80', 'f48a6a', 'ffe6a8'], rays(112, 4, 28, (50, 80, 112)), pick=lambda c: c % 1000 + c // 1000)
    beam(w, (76, -8), (110, 14), (28, 156), (120, 156))
    bust(w, 42, 66, 'abraham', 1.5, 'smile', look=3)
    p = CAST['abraham']
    w.add(stroke(20, (72, 150), (92, 126), (86, 100)), p['robe'][1])
    for x0, x1, y in ((80, 76.5, 70), (84, 83, 65.5), (88, 89.3, 66), (91.5, 95, 71)):
        w.add(stroke(5.8, (x0, 84), (x1, y)), p['skin'], var=.02, fine=1.0)
    w.add(stroke(5.4, (80, 94), (72.5, 84)), p['skin'], var=.02, fine=1.0)
    w.add(blob((77, 84), (86, 81), (95, 84), (95, 95), (92, 103), (80, 103), (76, 94)), p['skin'], var=.02, fine=1.0)
    return w
