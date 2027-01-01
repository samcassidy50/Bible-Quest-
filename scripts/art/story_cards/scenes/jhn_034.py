"""jhn-034 Words of Eternal Life"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'Many people turn back. Peter stays: “Lord, who would we go to?”'
STATUS = 'draft'


def scene() -> Win:
    w = Win((16, 34, 100))
    w.add(arch(), ['8fb86a', 'b8cc7a', '7aa868', 'd8d88a'], rays(4, -8, 24, (70, 100)), pick=lambda c: c % 1000 + c // 1000)
    w.add(under((-4, 92), (40, 78), (70, 66), (108, 60)), ['5f8a4a', '4f7a42', '6f9a54'], shards(50, 3))
    w.add(blob((104, 58), (86, 66), (80, 82), (88, 104), (76, 128), (60, 160), (112, 160), (112, 56)), ['d8b880', 'c8a66e', 'e4c890'], shards(70, 5))
    beam(w, (-6, 10), (26, -6), (-10, 156), (66, 156))
    walker(w, 92, 45, 'c-old-man', .25)
    walker(w, 83, 64, 'c-woman', .36)
    walker(w, 90, 95, 'c-young-man', .54)
    figure(w, 36, 58, 'peter', 1, 'smile', 100, arms=((-8, 40), (7, 36)), look=-3)
    return w
