"""gen-139 Simeon Stays Behind, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph turns away from his brothers and cries.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((34, 60, 90))
    palace(w, 122, ('d8c0b0', 'c8b0a0', 'e4d0c0'))
    column(w, 60, 30, 132, 13)
    figure(w, 30, 62, 'joseph-egypt', .92, 'sad', arms=((-8, 44), (10, 16)), shut=True)
    for x, y in ((26, 68), (35, 68), (25, 74)):
        w.dot(ell(x, y, 1.2, 2), '4aa8e0')
    for x, y, a in ((76, 82, 'levi'), (94, 84, 'dan'), (84, 98, 'reuben')):
        figure(w, x, y, a, .5, 'sad', look=2)
    return w
