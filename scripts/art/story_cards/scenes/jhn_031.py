"""jhn-031 The Bread of Life"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'The bread of life shines over hungry people, and they reach up for it.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 46, 88))
    w.add(arch(), ['1f4488', '24509a', '2a3f8c', '2f5fae'], rays(52, 46, 22, (40, 66)))
    glory(w, 52, 46, 36, 20)
    loaf(w, 52, 48, 21, ('e8a848', 'f4bc60', 'dc9838'))
    figure(w, 20, 108, 'c-old-man', .74, 'smile', 88, arms=((-9, -18), (20, -16)), look=2)
    figure(w, 84, 108, 'c-woman', .74, 'smile', 88, arms=((-20, -16), (9, -18)), look=-2)
    figure(w, 52, 116, 'c-girl', .66, 'open', 88, arms=((-17, -20), (17, -20)))
    return w
