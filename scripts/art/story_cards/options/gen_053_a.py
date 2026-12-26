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
    day(w, 52, 66, DAWN, (34, 56), 24)
    hills(w, 80, ['8a6a9c', '7a5c8c', '9a7aac'], 5, 50, 3)
    for x, a, b in ((14, 26, 34), (36, 20, 28), (90, 26, 34), (68, 20, 28)):
        house(w, x, 94, a, b, ('8a6a7c', '7a5c6e', '9a7a8c'), 'ffd86a')
    w.add(under((-4, 96), (52, 92), (108, 96)), ['e8c078', 'd8b068', 'f0cc88'], shards(70, 9))
    figure(w, 30, 74, 'angel-1', .56, arms=((-14, 48), (14, 48)))
    figure(w, 74, 74, 'angel-2', .56, arms=((-14, 48), (14, 48)))
    figure(w, 16, 92, 'daughter-1', .52, arms=((-5, 46), (12, 30)))
    figure(w, 44, 84, 'lot', .58, arms=((-12, 34), (5, 46)))
    figure(w, 60, 88, 'lot-wife', .54, arms=((-5, 46), (12, 34)))
    figure(w, 88, 92, 'daughter-2', .52, arms=((-12, 30), (5, 46)))
    return w
