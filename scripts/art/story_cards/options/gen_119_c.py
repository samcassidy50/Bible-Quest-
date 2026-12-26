"""gen-119 Into the Pit, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Reuben steps in: “Don’t hurt him!”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((60, 60, 90))
    w.add(arch(), ['e8a05a', 'c8705a', 'f0b86a', 'a85a5a'], rays(52, 130, 24, (74, 98)), pick=lambda c: c % 1000 + c // 1000)
    hills(w, 96, ['c8a068', 'b89058', 'd8b078'], 7, 60, 3)
    figure(w, 12, 68, 'simeon', .64, 'flat', arms=(None, (18, 16)), look=2)
    figure(w, 28, 78, 'gad', .64, 'flat', arms=((-5, 46), (14, 28)), look=2)
    figure(w, 86, 74, 'joseph', .72, 'sad', arms=((-6, 40), (6, 40)), look=-2)
    figure(w, 58, 64, 'reuben', .86, 'open', arms=((-23, 24), (24, 30)), look=-2)
    w.add(ell(84, 146, 30, 9), 'd8b078', fine=True)
    w.add(ell(84, 146, 24, 5.6), '2a1a24', fine=True)
    return w
