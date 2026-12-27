"""gen-153 Don’t Be Afraid to Go, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'At Beersheba, Jacob worships the God of his father Isaac.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    day(w, 52, -8, GOLDEN, (52, 80))
    hills(w, 94, ['d8b070', 'c8a060', 'e4c084'], 7, 60, 3)
    trunk(w, 88, 56, 104, 3.6)
    crown(w, 88, 46, 15, seed=5)
    altar(w, 58, 124, 1.2)
    figure(w, 24, 74, 'jacob', .8, 'smile', arms=((-20, -4), (20, 4)), look=2)
    bowing(w, 88, 146, 'judah', .5, -1)
    return w
