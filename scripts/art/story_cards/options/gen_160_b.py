"""gen-160 Jacob Meets Joseph’s Sons, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph brings his two sons to see their grandfather.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 50, 92))
    palace(w, 118)
    light(w, 24, -4, 150, 60)
    figure(w, 24, 74, 'jacob', .76, 'open', arms=((-7, 44), (22, 16)), look=2)
    w.add(blob((-4, 122), (10, 118), (44, 118), (50, 126), (50, 156), (-4, 156)), ['c23a3a', 'e8b040', 'a82e34'], X // 9)
    figure(w, 80, 56, 'joseph-egypt', .86, arms=((-22, 36), (7, 46)), look=-2)
    figure(w, 60, 100, 'manasseh', .58, arms=((-15, 16), (5, 44)), look=-2)
    figure(w, 82, 106, 'ephraim', .52, arms=((-15, 16), (5, 44)), look=-2)
    return w
