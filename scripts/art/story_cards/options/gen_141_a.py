"""gen-141 Judah’s Promise, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Judah makes a promise: “I will keep him safe.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 92))
    day(w, 52, 34, GOLDEN, (34, 58))
    hills(w, 98, ['d8b070', 'c8a060', 'e4c084'], 7, 60, 3)
    figure(w, 84, 68, 'jacob', .78, 'sad', arms=((-12, 44), (6, 46)), look=-2)
    figure(w, 26, 62, 'judah', .86, 'open', arms=((-7, 48), None), look=2)
    arm(w, At(26, 62, .86), CAST['judah'], 11, (38, 56), 1, False)
    figure(w, 53, 94, 'benjamin', .62, arms=((-5, 44), (5, 44)), look=2)
    w.add(ell(63.5, 109, 3.5, 3.5), CAST['judah']['skin'], fine=1.0)
    return w
