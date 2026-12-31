"""gen-160 Jacob Meets Joseph’s Sons, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph bows down with his face to the ground before his father.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 92))
    palace(w, 104)
    light(w, 52, -4, 140, 70)
    figure(w, 52, 50, 'jacob', .84, 'smile', arms=((-26, 36), (26, 36)))
    figure(w, 25, 72, 'manasseh', .58, arms=((-5, 44), (5, 44)), look=2)
    figure(w, 80, 76, 'ephraim', .54, arms=((-5, 44), (5, 44)), look=-2)
    bowing(w, 52, 146, 'joseph-egypt', .8, 1)
    return w
