"""gen-054 Fire from Heaven, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The sun comes up over little Zoar, and Lot is safe, far from the falling fire.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 95))
    x0 = 58
    w.add(X < x0, ['7a2a3c', '943c38', 'b8503a', '5a2438'], shards(70, 12))
    w.add(X >= x0, ['ffd88a', 'ffe9b0', 'f7c06a', 'fff3cf'], rays(84, 62, 24, (24, 44)), pick=lambda c: c % 1000 + c // 1000)
    w.add(ell(84, 62, 9, 9), 'fff0a8')
    for x, y, s in ((14, 50, .7), (30, 34, .7), (42, 58, .7), (24, 72, .6), (48, 24, .5)):
        flame(w, x, y, s)
    for x, a, b in ((8, 14, 20), (36, 14, 18), (22, 14, 28)):
        house(w, x, 98, a, b, ('4a2c40', '3a2438', '5a3448'), 'f7a823')
    hills(w, 94, ['a87a5a', '98684c', 'b88a6a'], 7, 50, 3, 1)
    for x, a, b in ((66, 16, 18), (92, 16, 20), (79, 18, 28)):
        house(w, x, 112, a, b, door=x == 79)
    w.add(under((-4, 114), (40, 112), (108, 112)), ['a3b856', '8fa84a', 'b4c866'], shards(80, 9))
    figure(w, 62, 100, 'lot', .46)
    figure(w, 78, 104, 'daughter-1', .42)
    figure(w, 92, 104, 'daughter-2', .42)
    return w
