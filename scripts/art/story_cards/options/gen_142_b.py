"""gen-142 Back to Egypt, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“May God Almighty make the man kind to you.” Jacob lets Benjamin go.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 40, 95))
    day(w, 30, -8, GOLDEN, (52, 80))
    light(w, 30, -4, 116, 56)
    hills(w, 98, ['d8b070', 'c8a060', 'e4c084'], 7, 60, 3)
    figure(w, 30, 62, 'jacob', .88, 'open', arms=((-23, 2), (23, 2)), look=2)
    figure(w, 66, 84, 'benjamin', .7, 'smile', arms=((-5, 44), (17, 8)), look=-2)
    figure(w, 88, 72, 'judah', .74, 'flat', arms=((-20, 42), (6, 46)), look=-2)
    return w
