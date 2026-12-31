"""gen-126 Joseph in Prison, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The jailer puts Joseph in charge of everyone in the prison.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 88))
    prison(w, 52, 30)
    figure(w, 26, 66, 'jailer', .82, arms=((-6, 46), (24, 34)), look=2)
    figure(w, 78, 68, 'joseph-servant', .8, 'open', arms=((-22, 32), (6, 46)), look=-2)
    w.add(ell(52, 92, 9, 9) & ~ell(52, 92, 6.4, 6.4), '9aa0b4', fine=1.0)
    key(w, 47, 103, .85, 14)
    key(w, 53, 104, .85, -2)
    key(w, 59, 102, .85, -18, 'dfe4ee')
    return w
