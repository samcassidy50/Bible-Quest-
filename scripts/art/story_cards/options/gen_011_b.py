"""gen-011 Thorns and Thistles, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The serpent will crawl on its belly in the dust, and one day its head will be crushed.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 20, 100))
    w.add(arch(), ['e8804a', 'f0a050', 'c8604a', 'f7c06a'], rays(52, 6, 22, (40, 66)), pick=lambda c: c % 1000 + c // 1000)
    light(w, 52, -4, 96, 44)
    hills(w, 86, ['946a3e', 'a87a4a', '7a5230'], 7, 60)
    w.add(under((-4, 104), (30, 98), (64, 102), (108, 98)), ['c89a62', 'b88a52', 'd8aa72'], shards(80, 19))
    skin = ['8aac3c', 'b0c04a', '5f8a34']
    body = stroke(14, (112, 132), (92, 142), (74, 130), (58, 118), (42, 130), (30, 136))
    w.add(body, skin, X // 8)
    w.add(blob((36, 128), (26, 124), (12, 130), (9, 137), (18, 143), (32, 144), (40, 137)), 'b0c04a', var=.02)
    w.dot(stroke(1.1, (18, 134), (21, 135.5), (24, 134)), '3a2a14')
    w.dot(stroke(1, (11, 139), (18, 140), (26, 139)), '3a4a1a')
    for x, y in ((18, 112), (84, 114)):
        for a, b in ((-8, -13), (0, -18), (8, -12)):
            w.add(stroke(3.4, (x, y), (x + a * .6, y + b * .6), (x + a, y + b)), '7f9a4a', fine=1.0)
            w.dot(poly([(x + a * .7 - 3, y + b * .6 - 2), (x + a * .7 + 1, y + b * .6 - 1), (x + a * .7, y + b * .6 + 2)]), 'e8f0a8')
            w.add(star(x + a, y + b, 5, 7, .55), 'b45ad0', fine=1.0)
    return w
