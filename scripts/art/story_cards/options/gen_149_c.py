"""gen-149 “I Am Joseph!”, option C"""

import numpy as np

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'From the pit, to the prison, to the palace: God was with Joseph all the way.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 100))
    w.add(arch(), ['24509a', '1f4488', '2f5fae', '35308a'], rays(52, 34, 20, (48, 80)))
    w.add(blob((44, 34), (60, 34), (92, 76), (80, 92), (54, 104), (60, 156), (8, 156), (14, 118), (30, 98), (62, 82), (66, 70)), ['ffe98a', 'fff3c0', 'ffd86a'], (X - Y + 300) // 12)
    def ring(x, y, r, cols, cut):
        w.add(ell(x, y, r + 3, r + 3), 'f7c04a')
        m = ell(x, y, r, r)
        w.add(m, cols, cut)
        return m
    m = ring(26, 122, 20, ['8fd3ec', 'bfe9f5'], rays(26, 80, 20))
    w.add(m & (Y > 112), ['946a3e', 'a87a4a'], bricks(7, 11), fine=True)
    w.add(m & blob((16, 110), (36, 110), (38, 150), (14, 150)), '3c2434', fine=True)
    figure(w, 26, 124, 'joseph-tunic', .42, 'sad', tall=30)
    m = ring(78, 84, 20, ['5a5870', '4e4c64', '68667e'], bricks(9, 13))
    figure(w, 78, 82, 'joseph-servant', .46, 'flat', tall=30)
    for x in (65, 74, 83, 92):
        w.add(m & (np.abs(X + .5 - x) < 1.3), '9aa0b4', fine=1.0)
    m = ring(52, 36, 24, ['ffe9b0', 'ffd88a', 'fff3cf'], rays(52, 36, 18))
    figure(w, 52, 33, 'joseph-egypt', .54, tall=46)
    return w
