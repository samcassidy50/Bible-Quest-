"""gen-118 Joseph’s Dreams, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'In Joseph’s dream his bundle of grain stands tall, and the others bow down to it.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 96))
    night(w, 52, 66, 0)
    for x, y in ((14, 62), (20, 42), (32, 26), (52, 17), (72, 26), (84, 42), (90, 62)):
        w.add(star(x, y, 5), 'fff0a0', fine=1.0)
    glory(w, 52, 66, 38, 20)
    hills(w, 104, ['c98d2f', 'dba53e', 'b87a26'], 9, 60, 3)
    for x, y, s, a in ((52, 116, 1.75, 0), (9, 130, 1, 48), (95, 130, 1, -48), (24, 148, 1, 40), (80, 148, 1, -40)):
        sheaf(w, x, y, s, a)
    return w
