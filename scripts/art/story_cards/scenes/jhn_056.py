"""jhn-056 Lazarus Is Sick"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Lazarus lies sick, and his sisters Martha and Mary watch over him.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 84, 80))
    w.add(arch(), ['2f6a78', '275c6a', '3a7a88', '24505e'], bricks(16, 28))
    window(w, 52, 30, 12, 15)
    figure(w, 25, 66, 'martha', .84, 'sad', arms=(None, None), look=3)
    figure(w, 80, 64, 'mary-bethany', .84, 'sad', arms=(None, None), look=-3)
    w.add(box(4, 122, 100, 148), ['7a4a2a', '8f5a34'], X // 20)
    w.add(blob((22, 92), (36, 89), (68, 89), (82, 92), (81, 114), (52, 117), (23, 114)), ['fffaf0', 'ece4f0'], X // 17)
    head(w, 52, 92, 'lazarus', 'sad', .84, shut=True)
    w.add(blob((8, 122), (26, 112), (52, 115), (78, 112), (96, 122), (99, 142), (52, 146), (5, 142)), ['c8603c', 'd8784c', 'b85034', 'e8a05c'], (X + Y * .2) // 15)
    arm(w, At(25, 66, .84), CAST['martha'], 12, (13, 64), 1, False)
    arm(w, At(80, 64, .84), CAST['mary-bethany'], -12, (-13, 66), -1, False)
    tears(w, (84, 69))
    return w
