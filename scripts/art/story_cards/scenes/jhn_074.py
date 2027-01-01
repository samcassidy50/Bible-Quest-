"""jhn-074 Another Helper"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“I will not leave you.” Light comes down like a breath and wraps round the friends.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 60, 88))
    w.add(arch(), ['1f6a72', '2a7a80', '185a64', '34888c'], rays(52, -12, 22, (56, 84, 112)))
    w.add(ell(52, 76, 48, 72), ['fffdf0', 'fff3c0', 'ffe98a', 'ffe08a'], rays(52, 40, 22, (34, 58)), pick=lambda c: c % 1000 + c // 1000)
    w.add(ell(52, 88, 43, 60), ['2f8a90', '3a9a9e', '287c84'], rays(52, 20, 22, (70, 100)))
    figure(w, 24, 80, 'james', .78, 'smile', arms=(None, (16, 44)), look=2)
    figure(w, 80, 80, 'andrew', .78, 'smile', arms=((-16, 44), None), look=-2)
    figure(w, 52, 70, 'john', .86, 'open', arms=((-22, 14), (22, 14)))
    return w
