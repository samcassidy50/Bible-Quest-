"""gen-137 Ten Brothers Go to Egypt, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Jacob sends ten sons to buy grain, but keeps Benjamin safe at home.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 60, 90))
    day(w, 78, 40, ('ffd88a', 'f0b86a', 'fff0b8', 'e8a05a'), (36, 60))
    hills(w, 92, ['d8b070', 'c8a060', 'e4c084'], 7, 60, 3)
    tent(w, 26, 108, 1.15)
    figure(w, 24, 66, 'jacob', .78, 'sad', arms=(None, (24, 14)), look=2)
    arm(w, At(24, 66, .78), CAST['jacob'], 11, (34, 52), 1, True)
    figure(w, 41, 94, 'benjamin', .62, 'sad', arms=((-5, 44), (5, 44)), look=2)
    w.add(ell(51.5, 109, 3.2, 3.2), CAST['jacob']['skin'], fine=1.0)
    for x, y, a in ((66, 62, 'dan'), (80, 60, 'levi'), (94, 64, 'gad'), (72, 80, 'simeon'), (88, 82, 'judah')):
        back(w, x, y, a, .42)
    back(w, 76, 102, 'reuben', .5)
    donkey(w, 88, 144, .56, 1, ('c8a068', 'b89058'))
    return w
