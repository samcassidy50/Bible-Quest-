"""gen-136 Grain Like the Sand, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Two sons, Manasseh and Ephraim: “God has made me forget my troubles.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 92))
    day(w, 52, 30, GOLDEN, (34, 58))
    palm(w, 10, 104, 1.05, 3)
    palm(w, 94, 104, 1.05, -3)
    hills(w, 104, ['a3d656', '86c74a', '6db442'], 17, 60, 3)
    figure(w, 34, 62, 'joseph-egypt', .8, arms=((-6, 46), (12, 44)), look=2)
    figure(w, 70, 66, 'asenath', .76, arms=((-12, 44), (6, 46)), look=-2)
    figure(w, 40, 106, 'manasseh', .5, arms=((-18, 10), (5, 44)))
    figure(w, 63, 112, 'ephraim', .44, arms=((-5, 44), (18, 10)))
    return w
