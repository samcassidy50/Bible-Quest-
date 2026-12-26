"""gen-167 The Journey Home, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph remembers his father and does just what he promised.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 92))
    night(w, 52, 50, 0)
    hills(w, 96, ['5a5a8c', '4c4c7c', '68689c'], 7, 50, 3)
    bubble(w, 52, 46, 33, 28, (52, 82), ['ffe9b0'])
    hug(w, 45, 40, 'jacob', 'joseph-tunic', .52, 1, drop=3, tall=46)
    figure(w, 52, 98, 'joseph-egypt', .7, 'smile', arms=((-7, 38), (7, 38)), shut=True)
    for x, y in ((13, 72), (22, 86), (82, 86), (91, 72)):
        w.add(star(x, y, 4.4), 'fff0a0', fine=1.0)
    for x in (14, 28, 76, 90):
        flower(w, x, 138 + (x % 4) * 2, 'fff3cf')
    return w
