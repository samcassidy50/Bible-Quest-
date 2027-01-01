"""jhn-061 The Plot, option B"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Will He come to the feast at all?” People in the temple look for Jesus and whisper.'
STATUS = 'option'


def scene() -> Win:
    w = Win((84, 60, 90))
    w.add(arch(), ['c8d8ec', 'b0c8e4', 'dce8f4', '9cb8da'], rays(88, 70, 22, (50,)))
    w.add(under((-4, 122), (108, 122)), ['d8c8a0', 'c8b68c', 'e8dab4'], rays(52, 60, 34, (76,)))
    for x in (12, 52, 92):
        w.add(box(x - 7, 26, x + 7, 124), ['f4ead0', 'e4d8b8'], Y // 18)
        w.add(box(x - 11, 18, x + 11, 28), 'f7c04a')
        w.add(box(x - 10, 120, x + 10, 128), 'e8dcc0', fine=True)
    figure(w, 31, 76, 'asher', .84, 'open', arms=((-6, 46), (14, 10)), look=3)
    figure(w, 72, 80, 'wife-2', .84, 'flat', arms=((-5, 46), (14, -6)), look=-2)
    figure(w, 92, 112, 'child-3', .58, 'flat', arms=((-5, 46), (5, 46)), look=2)
    return w
