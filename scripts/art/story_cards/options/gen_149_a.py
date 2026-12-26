"""gen-149 “I Am Joseph!”, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“I am Joseph!” His brothers cannot say a word.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 95))
    palace(w, 112)
    light(w, 52, -4, 140, 76)
    figure(w, 52, 52, 'joseph-egypt', .92, 'open', arms=((-26, 22), (26, 22)))
    for x, a in ((13, 'levi'), (91, 'dan')):
        figure(w, x, 84, a, .56, 'open', arms=((-14, 20), (14, 20)), look=3 if x < 50 else -3)
    for x, a in ((29, 'judah'), (75, 'reuben')):
        figure(w, x, 100, a, .6, 'open', arms=((-14, 20), (14, 20)), look=2 if x < 50 else -2)
    figure(w, 52, 110, 'benjamin', .56, 'open', arms=((-14, 24), (14, 24)))
    return w
