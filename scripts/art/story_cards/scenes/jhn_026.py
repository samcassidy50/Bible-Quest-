"""jhn-026 The Scriptures Speak"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“You study the Scriptures, and those Scriptures are about Me!”'
STATUS = 'draft'


def scene() -> Win:
    w = Win((66, 20, 110))
    w.add(arch(), ['2f7a6a', '3a8a78', '266a5c', '4a9c88'], rays(84, -8, 24, (54, 86)))
    light(w, 84, -4, 130, 60, 7)
    figure(w, 46, 52, 'pharisee', .98, 'flat', arms=(None, None), look=0, tall=70)
    w.add(blob((18, 100), (52, 105), (86, 100), (86, 134), (52, 139), (18, 134)), ['fff3cf', 'f7e6b4'], X // 17)
    for y in (108, 115, 122, 129):
        for a, b in ((27, 48), (56, 77)):
            w.dot(stroke(1.3, (a, y + (b > 50) * 1.5), ((a + b) / 2, y + 1), (b, y + (b < 50) * 1.5)), '8a6a4a')
    for x in (16, 88):
        w.add(stroke(8, (x, 94), (x, 140)), 'd8a860')
    for k, x in ((-1, 20), (1, 84)):
        arm(w, At(46, 52, .98), CAST['pharisee'], k * 12.5, (((x - 46) / .98), 58), k, False)
    return w
