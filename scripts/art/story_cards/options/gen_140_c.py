"""gen-140 Jacob’s Sorrow, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Joseph is gone, Simeon is gone, and now you want to take Benjamin.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 90))
    w.add(arch(), ['5a4a80', '4a4070', '6a5a90', '3a3a68'], rays(52, 70, 22, (42, 64)))
    for x, a in ((21, 'joseph'), (83, 'simeon')):
        w.add(blob((x - 17, 100), (x - 17, 52), (x, 34), (x + 17, 52), (x + 17, 100)), ['7a8ab8', '8a9ac8'], rays(x, 66, 12), fine=True)
        head(w, x, 68, a, 'flat', .72)
    hills(w, 100, ['8a6a4a', '7a5c40', '9a7a56'], 7, 50, 3)
    figure(w, 44, 74, 'jacob', .8, 'sad', arms=((-6, 46), None), shut=True)
    arm(w, At(44, 74, .8), CAST['jacob'], 11, (34, 50), 1, False)
    figure(w, 63, 98, 'benjamin', .64, 'sad', arms=((-6, 40), (6, 44)))
    w.add(ell(74, 114, 3.4, 3.4), CAST['jacob']['skin'], fine=1.0)
    return w
