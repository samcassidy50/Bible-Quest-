"""gen-139 Simeon Stays Behind, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“My money has been given back!” There it is, at the top of the sack.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 100, 90))
    night(w, 52, 100, 12, 6, 44)
    hills(w, 104, ['5a4a6c', '4a3c5c', '6a5a7c'], 7, 50, 3)
    donkey(w, 82, 112, .8, -1)
    figure(w, 24, 74, 'levi', .7, 'open', arms=((-20, 14), (18, 40)), look=2)
    glory(w, 54, 112, 24, 18)
    sack(w, 54, 146, 1.45, ('d8b078', 'c8a068'), full=True)
    bag(w, 54, 116, 1.05)
    for x, y in ((42, 114), (66, 114), (46, 107), (62, 107)):
        coin(w, x, y, 3.4)
    return w
