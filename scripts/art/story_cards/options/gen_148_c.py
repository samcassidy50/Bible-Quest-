"""gen-148 “Take Me Instead”, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“How can I go back to my father if the boy is not with me?”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 92))
    w.add(arch(), ['5a4a80', '4a4070', '6a5a90', '3a3a68'], rays(52, 100, 22, (50, 76)))
    bubble(w, 52, 46, 33, 30, (52, 84), ['8a9ac8', '9aaad4', '7a8ab8'])
    tent(w, 64, 68, .56)
    figure(w, 40, 44, 'jacob', .5, 'sad', arms=((-5, 46), (5, 46)), shut=True, tall=50)
    figure(w, 52, 98, 'judah', .8, 'sad', arms=((-13, 16), (13, 16)), shut=True)
    return w
