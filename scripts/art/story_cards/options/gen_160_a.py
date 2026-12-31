"""gen-160 Jacob Meets Joseph’s Sons, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“I never thought I would see your face again, and now God has even let me see your children!”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 90))
    w.add(arch(), ['e8a05a', 'f0b86a', 'd88a5a', 'f7c06a'], rays(52, 54, 22, (54,)))
    light(w, 52, -4, 156, 90, 9)
    figure(w, 52, 56, 'jacob', 1.06, 'smile', shut=True, arms=((-30, 48), (30, 48)))
    figure(w, 31, 92, 'manasseh', .66, 'smile', arms=((-5, 44), (5, 44)), look=2)
    figure(w, 73, 96, 'ephraim', .6, 'smile', arms=((-5, 44), (5, 44)), look=-2)
    return w
