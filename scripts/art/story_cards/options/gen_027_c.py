"""gen-027 The Rainbow Promise, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The bow in the clouds goes all the way round: a promise with every living thing, for ever.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 74, 85))
    w.add(arch(), ['fff3cf', 'bfe9f5', 'ffe9a0', '8fd3ec'], rays(52, 74, 28, (58,)), pick=lambda c: c % 1000 + c // 1000)
    rainbow(w, 52, 74, 49, 3.8, below=True)
    w.add(ell(52, 74, 26.2, 26.2), ['fffdf0', 'fff3c0'], rays(52, 74, 14))
    w.add(ell(52, 74, 26.2, 26.2) & under((-4, 84), (30, 80), (52, 82), (74, 79), (108, 84)), ['86c74a', '6db442'], X // 12, fine=True)
    ark(w, 52, 88, .38)
    bird(w, 52, 137, .5)
    return w
