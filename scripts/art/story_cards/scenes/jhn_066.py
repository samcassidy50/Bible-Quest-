"""jhn-066 Afraid to Say So"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'One leader does believe, but he covers his mouth, afraid to say so.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((70, 70, 80))
    wall(w, ('8a9a6a', '7a8a5c', '9aaa78'), 15, 26)
    w.add(box(-4, 30, 20, 156), ['c8b890', 'b8a880'], Y // 20)
    w.add(box(-4, 22, 26, 34), 'd8c8a0')
    slant(w, 84, -6, 70, 160, 9, 56, ('f4f0c8', 'f0dc8c', 'f8ecb0'))
    figure(w, 22, 54, 'pharisee', .7, 'flat', arms=(None, None), look=3)
    bust(w, 62, 78, 'pharisee-2', 1.26, 'flat', arms=((-3, 9.5), (8, 46)), look=-3)
    w.dot(ell(58.4, 90, 4.9, 3.4), CAST['pharisee-2']['skin'])
    return w
