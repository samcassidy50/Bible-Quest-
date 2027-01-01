"""jhn-048 Is This the Same Man?"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = '“Is this not the man who used to sit and beg?” “I am the man!”'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 60, 92))
    w.add(arch(), ['8fd3ec', 'bfe9f5', '6fbfe4', 'd8f2fa'], rays(52, -30, 24, (60, 84)))
    for x, h, wd in ((10, 50, 26), (34, 38, 24), (70, 42, 24), (94, 54, 26)):
        house(w, x, 112, wd, h, ('f0cf8a', 'e6c076', 'f7dc9e'), '7a4a34')
    w.add(under((-4, 110), (108, 110)), ['e4a860', 'd89a52', 'f0b870'], bricks(10, 28))
    figure(w, 17, 78, 'c-old-man', .74, 'open', 88, arms=((-4, 46), (22, 18)), look=3)
    figure(w, 88, 78, 'c-woman', .74, 'open', 88, arms=((-22, 18), (5, 46)), look=-3)
    figure(w, 52, 64, 'blind-man', .88, 'smile', 84, arms=((-6, 36), (6, 36)))
    wide_eyes(w, 52, 64, .88)
    patches(w, 52, 64, .88, ((9, 68), (-9, 74)))
    w.add(poly([(20, 138), (84, 138), (88, 147), (16, 147)]), ['b8503c', 'e8c070', 'b8503c', '4a7a8c'], X // 9, pick=lambda c: c, fine=True)
    w.add(blob((44, 131), (60, 131), (57, 140), (47, 140)), '8a5a34', fine=1.0)
    w.add(ell(52, 131, 9, 2.6), '4a2a1c', fine=1.0)
    return w
