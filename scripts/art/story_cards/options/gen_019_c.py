"""gen-019 Build the Ark, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The world fills up with fighting, but Noah walks with God.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((74, 30, 90))
    w.add(arch(), ['5a2438', '7a2f3c', '4a1f3a', '943c38'], shards(40, 12))
    for x, top in ((8, 74), (24, 62), (39, 80)):
        w.add(poly([(x - 9, top), (x + 9, top), (x + 9, 130), (x - 9, 130)]), ['3a2438', '4a2c40'], bricks(10, 9), fine=True)
    for x, y, s in ((12, 60, .8), (36, 66, .8), (24, 46, .8)):
        flame(w, x, y + 14, s)
    light(w, 74, -6, 150, 74, 9)
    w.add(under((-4, 128), (30, 124), (50, 128), (108, 124)), ['3a2a3c', '4a3444', '2e2234'], shards(80, 9))
    w.add(poly([(62, 126), (88, 126), (106, 152), (44, 152)]), ['ffe98a', 'fff3c0', 'ffd86a'], Y // 8)
    for a, b, k in ((14, 104, 1), (36, 104, -1)):
        t = At(a, b, .5, k)
        w.add(t.blob((-10, 22), (10, 22), (14, 62), (-14, 62)), '6a3a4c', fine=1.0)
        w.add(t.ell(0, 8, 11, 13), '8a4c56', fine=1.0)
        w.add(t.stroke(7, (8, 28), (18, 18), (14, 2)), '8a4c56', fine=1.0)
    figure(w, 75, 62, 'noah', .86, arms=((-6, 48), (17, 40)))
    w.add(stroke(3, (90, 82), (91, 110), (92, 138)), 'c98d4a', fine=True)
    w.add(ell(89.8, 97, 3.8, 3.8), 'c98757', fine=True)
    return w
