"""jhn-050 Thrown Out"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'The leaders throw him out, because he spoke up bravely for the One who opened his eyes.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((88, 34, 100))
    w.add(arch(), ['f8c87a', 'ffdf9a', 'f2aa78', 'fff0c0'], rays(112, 20, 30, (50, 84)), pick=lambda c: c % 1000 + c // 1000)
    w.add(under((-4, 124), (108, 124)), ['c89a6a', 'b88a5c', 'd8ac7c'], bricks(9, 26))
    w.add(poly([(-4, -4), (48, -4), (48, 128), (-4, 128)]), ['8a86a0', '7a7692', '9a96b0'], bricks(12, 20))
    w.add(poly([(8, 60), (40, 60), (40, 128), (8, 128)]) | ell(24, 60, 16, 16), ['3a2f4a', '2f263e'], Y // 30)
    figure(w, 24, 74, 'pharisee', .68, 'sad', 78, arms=((-4, 46), (30, 24)), look=3)
    w.add(poly([(2, 124), (50, 124), (54, 134), (-2, 134)]), 'b4b0c4', X // 18)
    figure(w, 74, 62, 'blind-man', .92, 'smile', 84, arms=((-9, 46), (15, 48)), look=3)
    wide_eyes(w, 76.5, 62, .92, look=.5)
    patches(w, 74, 62, .92, ((9, 68), (-9, 74)))
    for k in (-1, 1):
        w.add(ell(74 + k * 9, 141, 7, 4.6), CAST['blind-man']['skin'], fine=True)
    return w
