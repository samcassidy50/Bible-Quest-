"""jhn-012 Lifted Up"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Moses lifted up the snake in the wilderness, and the people look up.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 40, 95))
    w.add(arch(), ['f08a44', 'f7a84a', 'e07038', 'ffc86a'], rays(52, 34, 24, (36, 62)))
    w.add(under((-4, 102), (26, 88), (52, 98), (80, 86), (108, 100)), ['b85a34', 'a84e2c', 'c86a40'], shards(55, 6))
    w.add(under((-4, 116), (52, 110), (108, 116)), ['e8b86a', 'd8a458', 'f0c67c'], shards(50, 2))
    w.add(box(49, 22, 55, 146), ['7a4a26', '8f5a2e'], Y // 16)
    w.add(stroke(7, (50, 88), (64, 82), (52, 73), (40, 66), (52, 57), (66, 50), (54, 41), (40, 36), (40, 26), (50, 22)), ['f7c04a', 'e8a83c'], Y // 7, pick=lambda c: c, fine=True)
    w.add(blob((46, 22), (52, 15), (62, 16), (66, 21), (60, 26), (52, 26)), 'f7c04a', fine=True)
    w.dot(ell(59, 20, 1.5, 1.5), '17121f')
    back(w, 20, 104, 'wife-3', .72)
    back(w, 84, 100, 'builder-1', .76)
    return w
