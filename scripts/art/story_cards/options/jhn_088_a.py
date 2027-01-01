"""jhn-088 What Is Truth?, option A"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“What is truth?” Pilate asks, and the truth is right there in front of him.'
STATUS = 'option'


def scene() -> Win:
    w = Win((84, 40, 88))
    sky(w, ('e8b890', 'f4d0a8', 'd8a480', 'fae0c0'), 52, -10)
    w.add(under((-4, 112), (108, 112)), ['a86a58', '985c4e', 'b87a66'], rays(52, 60, 30))
    marble(w, 11, 24, 116, 13)
    beam(w, 88, -6, 84, 156, 52, 8)
    figure(w, 44, 62, 'pilate', .98, 'flat', arms=((-4, 20), (24, 34)), look=3)
    return w
