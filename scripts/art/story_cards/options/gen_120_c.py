"""gen-120 Sold to Egypt, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Jacob knows the robe, and he cries for his son.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 88))
    w.add(arch(), ['3a4470', '4a5484', '5a4a80', '2e3660'], rays(52, 60, 20, (40, 62)))
    w.add(blob((-4, 150), (-4, 60), (20, 30), (52, 16), (84, 30), (108, 60), (108, 150), (84, 150), (78, 80), (52, 44), (26, 80), (20, 150)), ['8a6a4a', '7a5c40', '9a7a56'], rays(52, 2, 26))
    figure(w, 52, 64, 'jacob', .96, 'sad', arms=(None, None), shut=True)
    empty_coat(w, 52, 98, .8)
    arm(w, At(52, 64, .96), CAST['jacob'], -13, (-16, 46), -1, False)
    arm(w, At(52, 64, .96), CAST['jacob'], 13, (16, 46), 1, False)
    for x, y in ((46, 70), (59, 72), (45, 77)):
        w.dot(ell(x, y, 1.3, 2.1), '7ac8f0')
    return w
