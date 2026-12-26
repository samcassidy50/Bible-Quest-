"""gen-022 The Flood Begins, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Springs burst open below, and the sky opens above.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((76, 34, 85))
    w.add(arch(), ['3a4470', '4a5484', '2e3660', '5a6494'], shards(38, 14))
    cloud(w, 20, 34, 1.2)
    cloud(w, 84, 32, 1.2)
    cloud(w, 52, 20, 1.3)
    bolt(w, 80, 42, .95)
    bolt(w, 20, 46, .8, -1)
    rain(w, 6, 98, 46, 100, 18, 6)
    hills(w, 112, ['5a7a4a', '4a6a40', '6a8a54'], 17, 50, 3)
    ark(w, 52, 116, .78)
    sea(w, 122, high=9)
    for x, h in ((13, 34), (92, 38), (34, 18), (72, 16)):
        for k in (-1, 1):
            w.add(stroke(4.5, (x + k * 1.5, 138), (x + k * 2, 138 - h * .7), (x + k * 5, 137 - h), (x + k * 10, 141 - h), (x + k * 12, 150 - h)), 'bfe9f5' if k > 0 else '8ad4ee', fine=1.0)
        w.add(stroke(5, (x, 140), (x, 128 - h)), ['5bbbe0', 'd8f3f4'], Y // 9, fine=1.0)
        for a, b in ((-13, 158), (13, 157), (0, 119)):
            w.dot(ell(x + a, b - h, 1.7, 2.4), 'd8f3f4')
    return w
