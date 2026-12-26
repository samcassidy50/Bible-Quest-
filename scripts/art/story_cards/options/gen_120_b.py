"""gen-120 Sold to Egypt, option B"""

import numpy as np

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Sold for twenty pieces of silver.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 90, 85))
    w.add(arch(), ['e8a05a', 'c8705a', 'f0b86a', 'd88a5a'], rays(52, 100, 24, (50, 74)), pick=lambda c: c % 1000 + c // 1000)
    camel(w, 88, 96, .7, -1, ('c23a3a', 'f7c04a'))
    hills(w, 94, ['e0b468', 'd4a458', 'ecc47c'], 17, 50, 2)
    figure(w, 21, 62, 'judah', .78, 'flat', arms=((-6, 46), (22, 38)), look=2)
    figure(w, 82, 64, 'trader', .78, 'smile', arms=((-24, 34), (6, 46)), look=-2)
    figure(w, 52, 78, 'joseph-tunic', .62, 'sad', arms=((-3, 44), (3, 44)))
    w.dot(stroke(1.6, (47, 105.5), (57, 105.5)), 'fff0d0')
    w.dot(stroke(1.6, (47, 107.8), (57, 107.8)), 'fff0d0')
    w.add(under((-4, 128), (52, 125), (108, 128)), ['a8683c', '985a32', 'b87848'], shards(80, 19))
    r = np.random.default_rng(5)
    for k in range(20):
        coin(w, 22 + (k % 7) * 10 + (k // 7 % 2) * 5, 131 + (k // 7) * 7, 3.6)
    return w
