"""gen-152 Joseph Is Alive!, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Joseph is still alive! He is ruler over all the land of Egypt!”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 92))
    w.add(arch(), ['8a6a4a', '7a5c40', '9a7a56'], rays(52, -6, 26))
    bubble(w, 58, 38, 30, 25, (80, 72), ['ffe9b0'])
    pyramid(w, 42, 54, 9)
    figure(w, 60, 34, 'joseph-egypt', .54, tall=48)
    figure(w, 28, 80, 'jacob', .78, 'open', arms=((-9, 15), (9, 15)), look=2)
    figure(w, 80, 82, 'judah', .7, 'open', arms=((-20, 14), (6, 46)), look=-2)
    figure(w, 60, 104, 'benjamin', .56, 'smile', arms=((-5, 44), (16, 8)), look=-2)
    return w
