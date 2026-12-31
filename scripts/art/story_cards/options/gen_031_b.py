"""gen-031 The Tower of Babel, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'All at once, nobody understands anybody else!'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 90))
    w.add(arch(), ['4a3f8a', '5a4a9a', '3a3070', '6a5aa8'], rays(52, 70, 24, (40, 60)))
    tower(w, 52, 104, 18, 20, 9, 7)
    hills(w, 98, ['e8c078', 'd8b068', 'f0cc88'], 7, 50, 2)
    for x, y, tx, col, k in ((20, 48, (17, 71), 'ffe27a', 0), (84, 48, (87, 71), 'bfe9f5', 1), (38, 74, (38, 97), 'd4eeb8', 2), (67, 74, (67, 97), 'f7c0c8', 3)):
        bubble(w, x, y, 13, 11, tx, col)
        if k == 0:
            for d in (-5, 1, 7):
                w.dot(stroke(1.8, (x + d - 3, y + 4), (x + d, y - 5)), 'c2502c')
        if k == 1:
            for d in (-6, 0, 6):
                w.dot(ell(x + d, y, 2.2, 2.2), '2b5fa8')
        if k == 2:
            w.dot(stroke(1.8, (x - 8, y + 2), (x - 4, y - 3), (x, y + 2), (x + 4, y - 3), (x + 8, y + 2)), '2f7f3f')
        if k == 3:
            for d in (-5, 5):
                w.dot(poly([(x + d, y - 5), (x + d + 4, y + 4), (x + d - 4, y + 4)]), '8a3a8c')
    figure(w, 17, 84, 'builder-3', .54, 'open', arms=((-5, 46), (20, 24)))
    figure(w, 87, 84, 'builder-4', .54, 'open', arms=((-20, 24), (5, 46)))
    figure(w, 38, 109, 'builder-1', .54, 'open', arms=((-20, 14), (18, 32)))
    figure(w, 67, 109, 'builder-2', .54, 'open', arms=((-18, 32), (20, 14)))
    return w
