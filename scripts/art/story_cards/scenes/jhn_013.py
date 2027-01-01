"""jhn-013 God So Loved the World"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'God loved the whole world so much.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 70, 90))
    w.add(arch(), ['3a2468', '4a2f7c', '2f1d58', '5a3a8c'], rays(52, 74, 22, (54,)))
    w.add(heart(52, 77, 45), ['f05a6a', 'e8485c', 'f7707c'], rays(52, 72, 16))
    w.add(heart(52, 75, 34), ['ffd86a', 'ffe98a'], rays(52, 72, 16))
    w.add(ell(52, 70, 21, 21), ['2f86d8', '3a98e4', '2678c4'], shards(160, 9))
    g = ell(52, 70, 21, 21)
    w.add(blob((36, 56), (46, 52), (54, 58), (48, 66), (50, 74), (42, 80), (36, 70), (30, 64)) & g, '5fb648', fine=True)
    w.add(blob((60, 54), (70, 56), (76, 68), (68, 76), (60, 70)) & g, '78c24f', fine=True)
    w.add(blob((52, 80), (62, 79), (66, 86), (54, 94), (46, 88)) & g, '5fb648', fine=True)
    return w
