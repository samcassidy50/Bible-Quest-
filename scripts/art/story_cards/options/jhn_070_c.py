"""jhn-070 And It Was Night, option C"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“One of you will hand Me over.” The friends look at each other: who can it be?'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 104, 84))
    room(w, ('4a5a4a', '3e4c40', '566856'), 128)
    window(w, 52, 26, 11, 14)
    figure(w, 29, 54, 'thomas', .72, 'flat', arms=(None, None), look=3)
    figure(w, 76, 54, 'philip', .72, 'flat', arms=(None, None), look=-3)
    figure(w, 17, 84, 'peter', .84, 'open', arms=(None, (19, 10)), look=3)
    figure(w, 86, 84, 'andrew', .84, 'sad', arms=(None, None), look=-3)
    figure(w, 54, 80, 'john', .84, 'sad', arms=(None, None), look=-3)
    w.add(box(-4, 116, 108, 156), ['b06c36', 'c07c40', 'a06030'], X // 17)
    w.add(box(-4, 112, 108, 120), 'd8965a', X // 30)
    bread(w, 30, 110, 8)
    cup(w, 78, 114, .55, ('c8864a', 'b8763c', 'd8965a'))
    oil_lamp(w, 50, 113, .55)
    return w
