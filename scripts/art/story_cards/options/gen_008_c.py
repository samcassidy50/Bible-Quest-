"""gen-008 A Helper for Adam, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“At last!” The man opens his arms as God brings the woman to him.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((74, 44, 95))
    w.add(arch(), ['f7a8b0', 'ffd08a', 'f58fa8', 'ffe2a8'], rays(74, 50, 24, (30, 56)), pick=lambda c: c % 1000 + c // 1000)
    light(w, 74, -4, 150, 60)
    hills(w, 98, ['86c74a', '6db442', 'a3d656'], 17, 60)
    trunk(w, 8, 20, 124, 6)
    w.add(ell(10, 26, 30, 20) | ell(34, 16, 16, 10), LEAVES, shards(120, 4))
    for x, y in ((12, 32), (26, 24), (30, 38)):
        flower(w, x, y, 'fff0a0')
    figure(w, 30, 72, 'adam', .72, 'open', arms=((-24, 16), (30, 24)), look=2.5)
    figure(w, 74, 68, 'eve', .72, arms=((-14, 44), (8, 48)), look=-2.5)
    w.add(under((-4, 118), (16, 112), (34, 118), (54, 113), (74, 118), (92, 112), (108, 118)), LEAVES, shards(120, 6))
    for x, y, c in ((12, 126, 'f08fc0'), (32, 134, 'ffd447'), (52, 127, 'e8372f'), (72, 135, 'f08fc0'), (92, 126, 'ffd447')):
        flower(w, x, y, c)
    return w
