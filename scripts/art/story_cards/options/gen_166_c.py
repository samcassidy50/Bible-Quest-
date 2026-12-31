"""gen-166 Joseph Mourns His Father, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'All of Egypt is sad with Joseph.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((74, 40, 90))
    day(w, 74, 40, ('9a8ac8', 'f0a890', '7a6ab0', 'f7c8a0'), (34, 58), 24)
    pyramid(w, 22, 84, 24)
    pyramid(w, 50, 84, 14)
    w.add(under((-4, 86), (52, 82), (108, 86)), ['2a6a9e', '3a82b4', '245c8c'], waves(7, 1.6, 34, 22))
    hills(w, 98, ['a88a60', '98794f', 'b89a6c'], 7, 60, 3)
    for x, y, a in ((14, 88, 'egyptian-wife'), (34, 80, 'egyptian'), (70, 80, 'baker'), (90, 88, 'steward')):
        figure(w, x, y, a, .56, 'sad', shut=True, look=2 if x < 50 else -2)
    figure(w, 52, 84, 'joseph-egypt', .7, 'sad', shut=True, arms=((-7, 42), (7, 42)))
    return w
