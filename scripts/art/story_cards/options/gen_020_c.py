"""gen-020 Two of Every Kind, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“I will make My promise with you”: Noah, his wife, his sons and their wives.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 10, 105))
    w.add(arch(), ['3d6fb8', '2f5a9c', '4a80c8', '264a86'], shards(40, 6))
    light(w, 52, -6, 118, 120, 8)
    hills(w, 104, ['86c74a', '6db442', 'a3d656'], 17, 60)
    for x, y, a in ((14, 76, 'japheth'), (90, 76, 'wife-3'), (32, 70, 'shem'), (72, 70, 'wife-1')):
        figure(w, x, y, a, .5)
    for x, y, a in ((16, 101, 'ham'), (88, 101, 'wife-2')):
        figure(w, x, y, a, .5)
    figure(w, 41, 84, 'noah', .66, arms=((-20, 12), (4, 48)))
    figure(w, 64, 87, 'noah-wife', .62, arms=((-5, 46), (6, 46)))
    return w
