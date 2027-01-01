"""jhn-084 That They May Be One"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'People from everywhere, hand in hand across the whole world: all of them one.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 40, 92))
    w.add(arch(), ['f7c8e0', 'ffe0b8', 'd8b8f0', 'ffd0c0'], rays(52, 34, 22, (40, 62)), pick=lambda c: c % 1000 + c // 1000)
    glory(w, 52, 34, 20, 16)
    w.add(ell(52, 168, 82, 62), ['2486c2', '3aa0cf', '1d6fae'], waves(9, 1.5, 40, 22))
    w.add(blob((8, 156), (16, 130), (34, 118), (48, 124), (44, 140), (54, 156)) | blob((62, 156), (60, 138), (70, 122), (88, 124), (98, 140), (96, 156)), ['6db442', '86c74a', '5a9e3c'], shards(90, 11))
    P = ('arimathea', 'child-1', 'mary-bethany', 'peter', 'samaritan', 'child-2', 'noah')
    spots = [(10 + k * 14, 88 - 11 * (1 - ((k - 3) / 3) ** 2) + (9 if k in (1, 5) else 0)) for k in range(7)]
    for k, (x, y) in enumerate(spots):
        figure(w, x, y, P[k], .5, 'smile', 84 if k not in (1, 5) else 68, arms=(None, None))
    for k, (x, y) in enumerate(spots):
        for q in (-1, 1):
            if 0 <= k + q < 7:
                x2, y2 = spots[k + q]
                arm(w, At(x, y, .5), CAST[P[k]], q * 11, (q * 13, ((y + y2) / 2 + 19 - y) / .5), q, 1.0)
    return w
