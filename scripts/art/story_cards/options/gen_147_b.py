"""gen-147 Judah Speaks Up, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“We have an old father, and he loves his youngest son.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    w.add(arch(), ['2f8a7a', '3f9a8a', '247264', '4aaa98'], rays(54, 46, 22, (52, 78)))
    bubble(w, 54, 46, 32, 30, (40, 84), ['ffe9b0', 'ffd88a', 'fff3cf'])
    hug(w, 46, 42, 'jacob', 'benjamin', .56, 1, drop=5, tall=54)
    figure(w, 32, 98, 'judah', .72, 'open', arms=((-18, 24), (18, 24)), look=2)
    figure(w, 82, 98, 'joseph-egypt', .7, 'sad', arms=((-6, 44), (6, 44)), look=-2)
    return w
