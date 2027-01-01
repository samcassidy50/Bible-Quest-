"""jhn-027 Five Loaves and Two Fish"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'A boy holds out his lunch, five loaves and two fish, with a huge crowd behind him.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 84, 95))
    day(w, 52, -30, rings=(66, 96))
    hills(w, 50, ['86c74a', '6db442', '9ad65a', '78bc46'], 11, 46, 5)
    throng(w, [(x, y) for y in (62, 73, 84, 95, 106) for x in range(6 + y % 2 * 5, 104, 10) if abs(x - 52) > (22 if y < 75 else 31 if y < 90 else 42)], 1.45)
    figure(w, 52, 52, 'bread-boy', 1.02, 'smile', 104, arms=(None, None))
    t, p = At(52, 52, 1.02), CAST['bread-boy']
    arm(w, t, p, -12.5, (-33, 62), -1, False)
    arm(w, t, p, 12.5, (33, 62), 1, False)
    w.add(poly([(20, 106), (84, 106), (78, 131), (26, 131)]), ['8a5426', '7a4820'], X // 9, fine=True)
    for x in (29, 40.5, 52, 63.5, 75):
        loaf(w, x, 103, 6.8)
    fish(w, 38, 113, .92, -1)
    fish(w, 66, 113, .92, 1)
    w.add(poly([(20, 118), (84, 118), (78, 136), (26, 136)]), ['c98d4a', 'b87a3c'], bricks(6, 8), fine=True)
    for k in (-1, 1):
        w.add(ell(52 + k * 33, 117, 4.6, 4.8), p['skin'], var=.02, fine=True)
    return w
