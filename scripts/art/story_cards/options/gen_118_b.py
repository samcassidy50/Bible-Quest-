"""gen-118 Joseph’s Dreams, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Jacob gives Joseph, the son he loves most, a robe of many colours.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 80, 95))
    day(w, 52, 60, GOLDEN, (34, 56))
    hills(w, 96, ['a3d656', '86c74a', '6db442'], 17, 60)
    tent(w, 22, 104, .9)
    figure(w, 25, 66, 'jacob', .84, arms=(None, (24, 26)), look=2)
    figure(w, 82, 72, 'joseph-tunic', .8, 'open', arms=((-20, 22), None), look=-2)
    empty_coat(w, 54, 84, .74)
    for x in (31.5, 76.5):
        w.add(ell(x, 101, 4, 4), 'c98757', fine=1.0)
    return w
