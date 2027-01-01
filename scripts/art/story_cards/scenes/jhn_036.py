"""jhn-036 Teaching at the Feast"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = '“How does this man know so much?” The leaders are amazed at the teaching in the temple.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((12, 40, 100))
    w.add(arch(), ['8fc4e0', 'a8d4ea', '7ab4d6', 'bfe2f0'], rays(6, -10, 24, (64, 98)), pick=lambda c: c % 1000 + c // 1000)
    temple(w, 112, xs=(46, 94), wide=11)
    for k in range(3):
        w.add(poly([(-4, 112 + k * 12), (34 + k * 9, 112 + k * 12), (34 + k * 9, 156), (-4, 156)]), ['e4d8be', 'f0e6d0'], X // 17)
    beam(w, (-4, 6), (30, -6), (-8, 124), (44, 124))
    figure(w, 84, 62, 'pharisee-2', .8, 'open', 94, arms=((-9, 21), (6, 46)), look=-3)
    figure(w, 56, 74, 'pharisee', .88, 'open', 92, arms=(None, None), look=-3)
    t, p = At(56, 74, .88), CAST['pharisee']
    arm(w, t, p, -12.5, (-17, 48), -1, False)
    arm(w, t, p, 12.5, (17, 48), 1, False)
    scroll(w, 56, 118, 1.25)
    for k in (-1, 1):
        w.add(ell(56 + k * 15, 119, 4, 4), p['skin'], var=.02, fine=1.0)
    return w
