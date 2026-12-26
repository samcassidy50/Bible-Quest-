"""gen-128 The Cupbearer’s Dream, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The cupbearer tells his dream, and Joseph tells him what it means.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 90))
    prison(w, 14, 58)
    bubble(w, 56, 38, 27, 23, (76, 72), ['d4eeb8', 'bfe4a0', 'e4f7cc'])
    w.add(stroke(3, (36, 24), (56, 20), (76, 25)), '7a4a26', fine=1.0)
    for x in (41, 56, 71):
        grapes(w, x, 27, .74)
        leaf(w, x, 27, -7, -3, '3f9b4a')
        leaf(w, x, 27, 7, -3, '5fb648')
    figure(w, 28, 80, 'joseph-servant', .76, 'smile', arms=((-6, 46), (18, 32)), look=2)
    figure(w, 78, 84, 'cupbearer', .74, 'open', arms=((-20, 14), (6, 46)), look=-2)
    return w
