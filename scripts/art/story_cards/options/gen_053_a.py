"""gen-053 Run to the Hills, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'God is kind: the angels take the family by the hand and lead them out.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 100))
    day(w, 52, 22, DAWN, (32, 56), 24)
    hills(w, 76, ['8a6a9c', '7a5c8c', '9a7aac'], 5, 50, 3)
    for x in (12, 92):
        house(w, x, 98, 24, 34, ('8a6a7c', '7a5c6e', '9a7a8c'), 'ffd86a')
    w.add(under((-4, 98), (52, 92), (108, 98)), ['e8c078', 'd8b068', 'f0cc88'], shards(70, 9))
    for a, b, c, x, y, s, d in (('daughter-1', 'angel-2', 'daughter-2', 27, 54, .46, -4), ('lot', 'angel-1', 'lot-wife', 32, 96, .62, -6)):
        # The angel stands in the middle and holds a hand on each side.
        left, right = 52 - x * .5, 52 + x * .5
        hy = y + 34 * s
        ax, ay = 52, y + d
        hand = lambda px, py, hx: ((hx - px) / s, (hy - py) / s)
        figure(w, 52 - x, y, a, s, arms=((-5, 46), hand(52 - x, y, left)), look=2)
        figure(w, 52 + x, y, c, s, arms=(hand(52 + x, y, right), (5, 46)), look=-2)
        figure(w, ax, ay, b, s * 1.05, arms=(hand(ax, ay, left), hand(ax, ay, right)))
        for hx in (left, right):
            w.add(ell(hx, hy, 5 * s, 4.6 * s), CAST[b]['skin'], fine=1.0)
    return w
