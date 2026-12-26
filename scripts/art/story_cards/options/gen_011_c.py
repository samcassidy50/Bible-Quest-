"""gen-011 Thorns and Thistles, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Hard work, side by side: thorns to pull up, and bread at the end of it.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((76, 40, 95))
    w.add(arch(), ['f7c06a', 'f0a050', 'ffd88a', 'e8804a'], rays(78, 34, 22, (30, 56)), pick=lambda c: c % 1000 + c // 1000)
    w.add(ell(78, 34, 9, 9), 'fff0a8')
    hills(w, 80, ['a87a4a', '946a3e', 'bc8c58'], 7, 50)
    w.add(under((-4, 98), (30, 94), (64, 98), (108, 94)), ['7a4a2a', '8a5630', '6a3e24'], bricks(9, 26, -.08))
    figure(w, 30, 64, 'adam-leaf', .78, 'sad', arms=((12, 50), (24, 30)), look=1)
    w.add(stroke(3.6, (56, 78), (38, 116), (32, 134)), 'c98d4a', fine=True)
    w.add(blob((52, 72), (62, 74), (70, 84), (64, 85), (57, 80), (52, 79)), ['8a92a4'], fine=True)
    w.add(ell(48.5, 88, 3.6, 3.6) | ell(39.5, 105, 3.6, 3.6), 'b9774a', fine=1.0)
    figure(w, 76, 72, 'eve-leaf', .74, 'flat', arms=((-14, 48), (14, 48)))
    basket(w, 76, 113, 1.0)
    for x in (12, 46, 92):
        w.add(stroke(3.2, (x, 150), (x + 1, 140), (x, 130)), '7f9a4a', fine=1.0)
        w.add(star(x, 127, 7, 7, .55), 'b45ad0', fine=1.0)
        leaf(w, x, 142, -9, -5, '7f9a4a')
        leaf(w, x, 142, 9, -5, '7f9a4a')
    for x in (62, 70, 30):
        ear(w, x, 152, .5, 0, rows=4, long=16)
    return w
