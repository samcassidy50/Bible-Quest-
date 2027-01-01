"""jhn-017 The Woman at the Well, option B"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“The water I give will become a spring, bubbling up to eternal life.”'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 60, 85))
    w.add(arch(), ['f7c8d8', 'ffe0d0', 'f0b0c8', 'fff0d8'], rays(52, 92, 24, (46, 72)))
    w.add(under((-4, 104), (30, 96), (74, 96), (108, 104)), ['86c74a', '6db442', 'a3d656'], shards(60, 9))
    for k in (-1, 1):
        w.add(stroke(8, (52 + k * 3, 112), (52 + k * 8, 72), (52 + k * 22, 52), (52 + k * 33, 66), (52 + k * 35, 116)), ['3aa0cf', '68c4e8', '8ad8f4'], Y // 14)
        w.add(stroke(7, (52 + k * 2, 112), (52 + k * 6, 84), (52 + k * 14, 76), (52 + k * 20, 90), (52 + k * 20, 114)), ['8ad8f4', 'b8ecfa'], Y // 15, fine=True)
    w.add(blob((44, 116), (48, 76), (52, 32), (56, 76), (60, 116)), ['e4fafe', 'b8ecfa', 'ffffff'], Y // 15)
    w.add(ell(52, 116, 42, 13), ['2486c2', '3aa0cf', '68c4e8'], waves(7, 1.5, 34, 18))
    for x, y, c in ((12, 132, 'f05a7a'), (30, 139, 'ffd447'), (52, 141, 'ffffff'), (74, 139, 'f05a7a'), (92, 132, 'ffd447')):
        leaf(w, x - 1, y + 4, -8, 4, '3f9b4a')
        flower(w, x, y, c)
    return w
