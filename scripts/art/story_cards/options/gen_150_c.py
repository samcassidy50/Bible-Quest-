"""gen-150 “Bring My Father Here”, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph hugs all his brothers, every one.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 64, 92))
    day(w, 52, 28, GOLDEN, (32, 56))
    for x, y, a in ((14, 64, 'gad'), (34, 56, 'levi'), (70, 56, 'dan'), (90, 64, 'asher'), (12, 86, 'zebulun'), (92, 86, 'issachar')):
        figure(w, x, y, a, .56, look=2 if x < 50 else -2)
    figure(w, 30, 82, 'judah', .68, look=3, shut=True, arms=(None, None))
    figure(w, 74, 82, 'reuben', .68, look=-3, shut=True, arms=(None, None))
    figure(w, 52, 72, 'joseph-egypt', .84, shut=True, arms=((-36, 34), (36, 34)))
    figure(w, 40, 114, 'simeon', .5, look=2)
    figure(w, 64, 114, 'benjamin', .5, look=-2, arms=((-5, 44), (5, 44)))
    return w
