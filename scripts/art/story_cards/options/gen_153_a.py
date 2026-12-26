"""gen-153 Don’t Be Afraid to Go, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“I am God. Don’t be afraid to go down to Egypt.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 34, 88))
    night(w, 52, 34, 0)
    for x, y in ((16, 58), (24, 36), (12, 80), (80, 36), (89, 58), (92, 80), (28, 72), (77, 74)):
        w.add(star(x, y, 4.4), 'fff0a0', fine=1.0)
    hills(w, 100, ['4a4a7c', '3e3e6c', '56568c'], 7, 50, 3)
    light(w, 52, 32, 150, 66, 8)
    glory(w, 52, 32, 24, 20)
    tent(w, 90, 106, .56, ('5a4a6c', '4e405e', '66567a'))
    figure(w, 52, 82, 'jacob', .8, 'open', arms=((-22, 6), (22, 6)))
    return w
