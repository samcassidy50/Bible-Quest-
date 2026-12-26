"""gen-126 Joseph in Prison, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Even in prison, the Lord is with Joseph.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 78))
    prison(w, 60, 32, beam=46)
    figure(w, 44, 72, 'joseph-servant', .82, 'smile', arms=((-7, 38), (7, 38)))
    w.add(under((-4, 144), (30, 141), (70, 144), (108, 141)), ['c8a050', 'b89040', 'd8b060'], X // 9)
    return w
