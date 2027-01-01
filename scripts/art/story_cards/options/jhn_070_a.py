"""jhn-070 And It Was Night, option A"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Judas leaves the warm, bright room and goes out alone into the night.'
STATUS = 'option'


def scene() -> Win:
    w = Win((14, 90, 84))
    w.add(arch(), ['d8904a', 'c8803e', 'e8a45a', 'b87034'], bricks(17, 28))
    w.add(under((-4, 130), (108, 130)), ['8a5a3a', '7a4c30', '9a6844'], rays(52, 70, 34))
    w.add(box(36, 32, 94, 136), ['7a4a2a', '8f5a34'], Y // 22)
    w.add(box(43, 39, 87, 136), NIGHT, rays(65, 130, 24, (40, 66)))
    for x, y, r in ((52, 52, 2.8), (76, 48, 3.2), (82, 66, 2.2), (49, 74, 2)):
        w.dot(star(x, y, r), 'fff0a0')
    w.add(under((-4, 126), (108, 122)) & box(43, 39, 87, 136), ['2a2a4c', '34345a'], X // 16)
    back(w, 64, 78, 'judas', .76, 78)
    arm(w, At(64, 78, .76), CAST['judas'], 11, (20, 44), 1, False)
    bag(w, 79, 126, .8, '8a4a5a')
    w.add(box(-4, 108, 30, 114), 'a06a3e', fine=True)
    w.add(box(2, 114, 9, 150) | box(22, 114, 29, 150), '8f5a34', fine=True)
    oil_lamp(w, 13, 108, .8)
    return w
