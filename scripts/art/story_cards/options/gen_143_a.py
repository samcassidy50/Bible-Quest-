"""gen-143 Don’t Be Afraid, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Peace be with you. Don’t be afraid. Your God has given you treasure.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 50, 92))
    palace(w, 120)
    glory(w, 50, 90, 22, 18)
    figure(w, 24, 64, 'steward', .84, 'smile', arms=((-20, 8), (22, 34)), look=2)
    figure(w, 80, 66, 'reuben', .76, 'open', arms=((-24, 34), (6, 46)), look=-2)
    figure(w, 94, 90, 'benjamin', .6, 'smile', arms=(None, (5, 44)), look=-2)
    bag(w, 52, 100, 1.35)
    return w
