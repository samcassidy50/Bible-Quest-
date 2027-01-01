"""jhn-088 What Is Truth?, option C"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Pilate goes out to the crowd and in to Jesus. “I find that He has done nothing wrong.”'
STATUS = 'option'


def scene() -> Win:
    w = Win((76, 50, 88))
    sky(w, ('8fb4dc', 'a8c8e8', '7aa4d0', 'f4d8c0'), 20, -10)
    w.add(poly([(40, -2), (108, -2), (108, 124), (40, 124)]), ['d8c8b8', 'c8b8a8', 'e4d6c8'], bricks(13, 22))
    w.add(blob((74, 126), (74, 62), (89, 40), (105, 62), (105, 126)), ['fffdf0', 'ffe98a', 'fff3c0'], rays(89, -20, 46), pick=lambda c: c)
    w.add(under((-4, 124), (108, 124)), ['a8988c', '988a7e', 'b8a89a'], bricks(10, 26))
    figure(w, 59, 62, 'pilate', .84, 'open', arms=((-25, 26), (26, 24)), look=-3)
    figure(w, 13, 86, 'pharisee', .7, 'open', arms=((-10, 44), (14, -8)), look=3)
    figure(w, 30, 104, 'pharisee-2', .7, 'open', arms=((-16, -2), (16, 20)), look=3)
    return w
