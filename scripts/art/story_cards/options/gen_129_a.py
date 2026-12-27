"""gen-129 The Baker’s Dream, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The baker dreams of three baskets on his head, and the birds eat the bread.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 92))
    w.add(arch(), ['3a4f9a', '4a5fac', '2f4288', '5a70bc'], rays(52, 92, 22, (40, 62)))
    figure(w, 52, 90, 'baker', .92, 'sad', arms=((-24, -4), (24, -4)))
    for y in (72, 58, 44):
        basket(w, 52, y, 1.16, y == 44)
    R, K = ('8a7a94', 'a090ac', '70627c'), RAVEN
    bird(w, 24, 32, .62, 1, K, '5a5a6c')
    bird(w, 82, 30, .62, -1, K, '5a5a6c')
    bird(w, 86, 62, .5, -1, R)
    return w
