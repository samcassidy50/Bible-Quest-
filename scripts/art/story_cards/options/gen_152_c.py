"""gen-152 Joseph Is Alive!, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“That is enough! My son Joseph is still alive.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 85))
    w.add(arch(), ['7a4a8c', '8a5a9c', '6a3c7a', '9a6aac'], rays(52, 74, 22, (54,)))
    light(w, 52, -4, 156, 100, 9)
    figure(w, 52, 70, 'jacob', 1.35, 'smile', arms=((-8, 38), (8, 38)), shut=True)
    for x, y in ((41, 76), (63, 76)):
        w.dot(ell(x, y, 1.5, 2.6), '4aa8e0')
    return w
