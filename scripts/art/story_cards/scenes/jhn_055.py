"""jhn-055 Stones in Their Hands"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'They hold stones, but He has slipped away: only light is left on the road to the Jordan.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 50, 90))
    w.add(arch(), ['f7c98a', 'ffdca0', 'f0b070', 'ffe9c0'], rays(52, 80, 26, (62,)), pick=lambda c: c % 1000 + c // 1000)
    hills(w, 66, ['d8945a', 'c8824c', 'e4a66a'], 6, 46, 4)
    w.add(blob((8, 78), (40, 73), (70, 76), (100, 72), (100, 84), (66, 86), (36, 84), (8, 89)), ['3aa0cf', '2486c2', '6fc4e4'], waves(5, 1, 30, 18), fine=True)
    w.add(under((-4, 88), (52, 84), (108, 88)), ['e4b878', 'd8a868', 'f0c88a'], shards(60, 9))
    w.add(poly([(48, 84), (57, 84), (74, 156), (30, 156)]), ['fffdf0', 'fff3c0', 'ffe98a'], rays(52, 50, 60), pick=lambda c: c)
    figure(w, 23, 66, 'pharisee', .86, 'open', arms=((-10, 46), (22, 16)), look=2)
    figure(w, 82, 68, 'pharisee-2', .86, 'flat', arms=((-18, 24), (8, 46)), look=-2)
    stone(w, 44, 74, 6.5)
    stone(w, 65, 83, 6.5)
    for x, y in ((45, 138), (60, 129), (52, 145)):
        stone(w, x, y, 4.6)
    return w
