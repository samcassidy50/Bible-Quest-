"""jhn-098 Thomas Believes"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Jesus comes back for Thomas, who could not believe. “My Lord and my God!”'
STATUS = 'draft'


def scene() -> Win:
    w = Win((84, 40, 90))
    sky(w, ('1f6a78', '2a7c88', '185a6a', '348c94'), 110, 20, 18, (44, 84))
    bolted(w, 24, 112, 30, 66, ('b0703a', 'a06230', 'c07e46'))
    w.add(under((-4, 112), (108, 112)), ['c89a68', 'b88a5a', 'd8aa78'], bricks(12, 28))
    beam(w, 96, -6, 90, 158, 62, 8)
    kneeling(w, 48, 66, 'thomas', .98, 1, 'open', ((23, -2), (33, 14)))
    return w
