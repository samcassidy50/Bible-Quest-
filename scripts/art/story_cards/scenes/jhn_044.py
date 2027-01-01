"""jhn-044 The Truth Sets You Free"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'The chains break and fall: “If the Son sets you free, you will be truly free.”'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 46, 100))
    w.add(arch(), ['2a9a98', '3ab0aa', '1f8488', '5ac4b8'], rays(52, 62, 22, (48, 76)))
    light(w, 52, -6, 156, 96, 12)
    w.add(under((-4, 130), (108, 130)), ['8a7a6a', '7a6c5e', '9a8a78'], bricks(10, 26))
    figure(w, 52, 62, 'freed', .96, 'smile', 84, arms=((-31, -14), (31, -14)))
    t = At(52, 62, .96)
    for k in (-1, 1):
        w.add(ell(52 + k * 10, 144, 7, 4), CAST['freed']['skin'], fine=True)
        x, y = t.p(k * 30.6, -6.5)
        w.add(At(x, y, 1, k, -10).stroke(4.6, (-5, 0), (5, 0)), '6a7082', fine=1.0)
        chain(w, [(x + k * 1, y + 6), (x + k * 3, y + 14), (x + k * 1, y + 22)], k)
        chain(w, [(52 + k * 20, 141), (52 + k * 28, 137), (52 + k * 36, 142), (52 + k * 44, 139)], k)
    return w
