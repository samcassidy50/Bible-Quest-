"""jhn-068 Washing Their Feet"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Wash my feet, Lord?” Peter cannot believe who has knelt down at his bowl of water.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 96, 88))
    w.add(arch(), ['c8803c', 'b87034', 'd8904a', 'a86430'], bricks(17, 30))
    slant(w, 30, -6, 42, 160, 9, 56)
    w.add(under((-4, 134), (108, 134)), ['7a4a34', '6a3e2a', '8a5840'], rays(52, 70, 34))
    w.add(box(46, 100, 80, 142), ['8f5a34', 'a06a3e'], X // 17)
    sitting(w, 62, 46, 'peter', .95, 'open', arms=((-23, 14), (23, 14)), look=-1)
    basin(w, 62, 147, 1.08)
    for x in (54.5, 69.5):
        w.add(stroke(7, (x, 112), (x, 128)), CAST['peter']['skin'], var=.02)
    for x in (46, 78):
        w.dot(ell(x, 131, 2.4, 1), 'ffffff')
    towel(w, 34, 123, .56)
    return w
