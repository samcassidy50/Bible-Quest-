"""jhn-064 A Grain of Wheat"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'One grain falls into the ground, and many more grow from it.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((62, 46, 95))
    w.add(arch(), ['7cc8ea', 'a4dcf2', '5ab4e0', 'c8ecf8'], rays(52, 150, 40, (90, 116)), pick=lambda c: c % 1000 + c // 1000)
    w.add(under((-4, 92), (30, 89), (60, 92), (108, 88)), ['6a4430', '5a3826', '7a5038', '4e3020'], shards(60, 15))
    w.add(under((-4, 92), (30, 89), (60, 92), (108, 88)) & (Y < 97), ['6db442', '86c74a'], X // 15, fine=True)
    w.add(ell(28, 122, 17, 17), ['ffe98a', 'fff3c0'], rays(28, 122, 12), pick=lambda c: c, fine=True)
    w.add(blob((28, 110), (35, 119), (33, 131), (28, 134), (23, 131), (21, 119)), ['f0a93a', 'f7c04a'], X // 28)
    for pts in (((66, 118), (58, 128), (54, 140)), ((66, 118), (68, 132), (66, 144)), ((66, 118), (78, 128), (84, 138))):
        w.add(stroke(3, *pts), 'e8d0a0', fine=1.0)
    w.add(blob((66, 108), (71, 115), (69, 122), (66, 124), (63, 122), (61, 115)), 'c8923a', fine=True)
    w.add(stroke(4, (66, 110), (65, 90), (66, 60)), '7ab648', Y // 19, fine=True)
    for a, x, y, q in ((-26, 64, 84, 1), (26, 67, 84, 1), (0, 66, 80, 1.12)):
        ear(w, x, y, 1.02 * q, a, ('f7c04a', 'ffd86a'), '8ab648', 5, 20)
    leaf(w, 65, 92, -17, -12, '5fb648')
    leaf(w, 66, 90, 18, -10, '78c24f')
    return w
