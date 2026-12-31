"""gen-133 Seven Good Years, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Seven years with plenty to eat, then seven years with nothing.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 90))
    w.add(X < 52, ['8fd3ec', 'fff3cf', 'bfe9f5', 'ffe9a0'], rays(52, 50, 26, (40, 62)), pick=lambda c: c % 1000 + c // 1000)
    w.add(X >= 52, ['e8a05a', 'c8705a', 'f0b86a', 'a85a5a'], rays(52, 50, 26, (40, 62)), pick=lambda c: c % 1000 + c // 1000)
    w.add((Y > 100) & (X < 52), ['6db442', '86c74a', '5fa83c'], shards(90, 6))
    w.add((Y > 100) & (X >= 52), ['c89a58', 'b88a4a', 'd8aa68'], shards(90, 6))
    for x, y, a in ((10, 116, -4), (22, 112, 0), (32, 118, 4), (8, 146, -4), (18, 148, 0), (28, 150, 0), (38, 150, 3)):
        ear(w, x, y, .56, a, rows=4, long=12)
    for x, y, a in ((72, 118, 10), (84, 112, 14), (95, 116, 14), (66, 150, 10), (76, 148, 14), (86, 150, 12), (96, 146, 16)):
        ear(w, x, y, .46, a, ('a89468', '988458'), '8a7a50', 3, 12)
    figure(w, 52, 56, 'joseph-egypt', .9, 'open', arms=((-24, 24), (24, 24)))
    return w
