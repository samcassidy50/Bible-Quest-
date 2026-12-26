"""gen-132 Seven Fat Cows, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The thin, ugly cows eat up the fat ones, and look no fatter.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 75, 95))
    w.add(X < 52, ['86c74a', 'a3d656', '6db442'], rays(52, 75, 22, (40,)))
    w.add(X >= 52, ['c8a060', 'b89050', 'd8b070'], rays(52, 75, 22, (40,)))
    w.add(ell(52, 75, 42, 42), ['2486c2', '1d6fae', '3aa0cf'], rays(52, 75, 30))
    w.add(ell(52, 75, 36, 36), ['d4eeb8', 'bfe4a0'], rays(52, 75, 14))
    w.add(ell(52, 75, 36, 36) & (X >= 52), ['f0dcb0', 'e4cc9c'], rays(52, 75, 14))
    w.add(ell(52, 75, 36, 36) & (Y > 74), ['86c74a', 'a3d656', '6db442'], X // 13, fine=True)
    w.add(ell(52, 75, 36, 36) & (Y > 74) & (X >= 52), ['c8a060', 'b89050', 'd8b070'], X // 13, fine=True)
    cow(w, 32, 88, .6, 1)
    cow(w, 73, 88, .6, -1, ('a89a94', 'b8aaa4', '988a84'), thin=True)
    for x, c in ((14, None), (26, None), (38, None)):
        ear(w, x, 152, .6, 0, rows=3, long=10)
    for x in (66, 78, 90):
        ear(w, x, 152, .5, 8, ('a89468', '988458'), '8a7a50', 3, 12)
    return w
