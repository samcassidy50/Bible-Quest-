"""gen-128 The Cupbearer’s Dream, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'A vine with three branches, and Pharaoh’s cup waiting below.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    w.add(arch(), ['3a2f86', '2b2f86', '4a3f9a', '24409a'], rays(52, 130, 22, (70, 94)))
    glory(w, 52, 126, 30, 18)
    for pts in (((52, 24), (40, 34), (24, 38)), ((52, 24), (52, 36), (52, 46)), ((52, 24), (64, 34), (80, 38)), ((52, 4), (50, 14), (52, 26))):
        w.add(stroke(4.6, *pts), '7a4a26', fine=True)
    for x, y in ((24, 44), (52, 50), (80, 44)):
        grapes(w, x, y, 1.3)
        leaf(w, x, y, -15, -5, '3f9b4a')
        leaf(w, x, y, 15, -5, '5fb648')
    cup(w, 52, 144, 1.25, (GOLD, 'd8982c', 'ffe27a'), '8a2a5a')
    return w
