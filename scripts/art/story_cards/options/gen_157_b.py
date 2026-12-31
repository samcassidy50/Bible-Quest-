"""gen-157 The Hungry Years, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Our money is gone!” There is nothing left in their purses.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 70, 90))
    w.add(arch(), ['e8a05a', 'c8705a', 'f0b86a', 'a85a5a'], rays(52, 40, 24, (34, 60)), pick=lambda c: c % 1000 + c // 1000)
    w.add(ell(52, 40, 9, 9), 'fff0a8')
    hills(w, 90, ['c89a68', 'b88a5a', 'd8aa78'], 7, 60, 3)
    figure(w, 16, 76, 'egyptian-wife', .62, 'sad', arms=((-5, 44), (8, 40)), look=2)
    figure(w, 88, 76, 'baker', .62, 'sad', arms=((-8, 40), (5, 44)), look=-2, hat=False)
    figure(w, 52, 64, 'egyptian', .86, 'sad', arms=((-20, 28), (20, 28)))
    w.add(blob((30, 88), (40, 88), (42, 102), (35, 110), (28, 102)), '8a4a5a', fine=True)
    w.add(blob((31, 87), (28, 81), (42, 81), (39, 87)), '8a4a5a', fine=1.0)
    w.add(ell(69, 90, 7, 3), 'b9774a', fine=1.0)
    figure(w, 34, 112, 'child-3', .46, 'sad')
    figure(w, 72, 112, 'child-2', .46, 'sad')
    return w
