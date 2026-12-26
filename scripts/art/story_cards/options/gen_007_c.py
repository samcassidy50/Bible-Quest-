"""gen-007 The Garden of Eden, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Every tree is his to eat from, all but the one in the middle.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 48, 86))
    w.add(arch(), ['ffd88a', 'ffe9b0', 'f7c06a', 'fff3cf'], rays(52, 56, 24, (46,)), pick=lambda c: c % 1000 + c // 1000)
    hills(w, 100, ['86c74a', '6db442', 'a3d656'], 17, 60)
    for x, y, f, sd in ((14, 92, 'f7a823', 2), (90, 92, 'ffd447', 7), (30, 112, 'e86aa0', 4), (75, 112, 'f7a823', 9)):
        trunk(w, x, y, y + 24, 2.4)
        crown(w, x, y - 5, 11, fruit=None, seed=sd, panes=200)
        for dx, dy in ((-6, 1), (1, -5), (7, 2)):
            berry(w, x + dx, y - 5 + dy, f, 2.4)
    w.add(blob((40, 132), (46, 118), (45, 96), (36, 78), (42, 76), (50, 88), (52, 72), (57, 88), (64, 74), (69, 77), (60, 96), (59, 118), (66, 132)), ['5a3a5a', '6a466a', '4a304c'], Y // 12)
    w.add(ell(52, 46, 32, 26) | ell(30, 62, 16, 12) | ell(75, 62, 16, 12), ['5a3a8a', '7a4a9c', '4a2f7a', '8a5aac', '3f6a7a'], shards(130, 14))
    for x, y in ((38, 40), (54, 32), (68, 42), (46, 54), (62, 58), (30, 62), (76, 63)):
        berry(w, x, y, 'f04a3a', 4.4)
    return w
