"""gen-022 The Flood Begins, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Forty days and forty nights of rain, but everyone in the ark is warm and dry.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 96, 62))
    w.add(arch(), ['3a4470', '4a5484', '2e3660', '5a6494'], shards(38, 14))
    cloud(w, 26, 30, 1.1)
    cloud(w, 78, 26, 1.1)
    rain(w, 6, 98, 34, 60, 16, 5)
    w.add(poly([(-6, 74), (18, 50), (86, 50), (110, 74)]), ['b8402f', 'd0523a', 'a03428'], bricks(8, 15))
    w.add(poly([(2, 74), (102, 74), (102, 156), (2, 156)]), ['8a4e26', '9a5a2c', 'b06c36'], bricks(10, 28))
    w.add(blob((14, 134), (14, 90), (52, 79), (90, 90), (90, 134), (52, 137)), ['ffd86a', 'ffe98a', 'ffc850'], rays(52, 118, 20))
    for x, y, a in ((31, 103, 'shem'), (73, 103, 'wife-1')):
        figure(w, x, y, a, .5, tall=70)
    figure(w, 44, 106, 'noah', .56, tall=60)
    figure(w, 61, 108, 'noah-wife', .54, tall=60)
    w.add(poly([(8, 128), (96, 128), (96, 135), (8, 135)]), 'c98d4a', fine=True)
    sheep(w, 20, 128, .42)
    bird(w, 85, 121, .36, -1)
    return w
