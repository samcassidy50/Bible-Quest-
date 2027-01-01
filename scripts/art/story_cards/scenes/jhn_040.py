"""jhn-040 The Crowd Is Divided"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = '“Does our law judge a man before we listen to him?” Nicodemus asks the others to be fair.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 50, 92))
    wall(w, ('8a3a44', '7a303c', '9a4650', '6e2a36'), 13, 24)
    w.add(under((-4, 122), (108, 122)), ['5a3440', '6a3e4a', '4c2a36'], rays(52, 70, 30, (58,)))
    for x in (20, 84):
        w.add(ell(x, 40, 9, 9), 'ffd070', fine=True)
        flame(w, x, 46, .46)
    figure(w, 18, 78, 'pharisee', .74, 'sad', 90, arms=((-4, 44), (22, 24)), look=3)
    figure(w, 87, 78, 'pharisee-2', .74, 'sad', 90, arms=((-22, 24), (4, 44)), look=-3)
    figure(w, 52, 56, 'nicodemus', .98, 'open', 92, arms=((-22, 50), (22, 50)))
    return w
