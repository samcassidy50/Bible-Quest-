"""jhn-083 Keep Them Safe"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Father, keep them safe.” All eleven friends stand inside God’s light while the dark stays out.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 78, 74))
    w.add(arch(), ['3a1f4a', '2c183c', '48285a', '241436'], rays(52, 88, 26, (60,)))
    w.add(ell(52, 98, 47, 58), 'f7c04a')
    w.add(ell(52, 98, 43.5, 54.5), ['ffe9a0', 'fff3c8', 'ffdc88'], rays(52, 94, 22, (30,)), pick=lambda c: c)
    w.add(under((-4, 138), (52, 133), (108, 138)), ['4a3a5a', '3c2e4c'], X // 20)
    for y, row in ((73, ('nathanael', 'gad', 'japheth', 'zebulun')), (89, ('andrew', 'philip', 'thomas', 'dan')), (106, ('john', 'peter', 'james'))):
        for k, who in enumerate(row):
            figure(w, 52 + (k - (len(row) - 1) / 2) * (20.5 if y == 73 else 18), y, who, .47, 'smile', 84, arms=((-5, 46), (5, 46)))
    return w
