"""gen-127 Two Dreams in Prison, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'On the same night, two prisoners each have a dream.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 90))
    prison(w, 52, 20)
    bubble(w, 26, 60, 18, 17, (30, 92), ['bfe4a0', 'd4eeb8'])
    grapes(w, 26, 50, .72)
    leaf(w, 26, 51, -9, -4, '3f9b4a')
    leaf(w, 26, 51, 9, -4, '3f9b4a')
    bubble(w, 78, 60, 18, 17, (74, 92), ['ffe9b0', 'f7d98a'])
    basket(w, 78, 69, .8)
    for x, a, c in ((28, 'cupbearer', '8a3ab0'), (76, 'baker', 'a8642c')):
        figure(w, x, 108, a, .72, 'flat', arms=(None, None), shut=True)
        w.add(blob((x - 20, 152), (x - 19, 130), (x, 125), (x + 19, 130), (x + 20, 152)), [c], var=.05)
        w.add(poly([(x - 19.5, 137), (x + 19.5, 137), (x + 20, 142), (x - 20, 142)]), 'f7c04a', fine=True)
    return w
