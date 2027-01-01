"""jhn-043 From Above, Not Below"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'He is from above. People down below look up, and many of them believe.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 20, 90))
    w.add(arch(), ['ffd88a', 'f8b8c0', 'fff0b8', 'f4a4b8'], rays(52, -8, 24, (36, 62)), pick=lambda c: c % 1000 + c // 1000)
    light(w, 52, -6, 92, 80, 12)
    w.add(under((-4, 80), (20, 72), (52, 78), (84, 72), (108, 80)), ['5a6080', '4e5472', '666c8e'], shards(40, 9))
    for x, h in ((13, 13), (30, 17), (74, 17), (91, 13)):
        house(w, x, 82, 15, h, ('6e7494', '626888'), None)
        w.add(ell(x, 82 - h / 2, 2.8, 3.2), 'f8d878', fine=1.0)
    w.add(under((-4, 82), (108, 82)), ['4a506e', '424864', '545a7c'], shards(44, 4))
    for x, y, c, wd in ((10, 50, 1, 0), (94, 50, 1, 0)):
        cloud(w, x, y, c * .9, ('fff6f0', 'fde4e4', 'ffffff'))
    figure(w, 19, 102, 'c-old-man', .84, 'smile', 88, arms=(None, None), look=2)
    figure(w, 85, 102, 'c-woman', .84, 'smile', 88, arms=(None, None), look=-2)
    figure(w, 52, 110, 'c-young-man', .9, 'smile', 88, arms=((-7, 32), (7, 32)))
    return w
