"""jhn-007 Under the Fig Tree"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Nathanael under the fig tree: Jesus saw him there.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((20, 40, 110))
    w.add(arch(), ['ffe9a0', 'fff3cf', 'ffdc80'], rays(-10, 30, 26, (70,)))
    w.add(under((-4, 104), (52, 98), (108, 104)), ['a3d656', '86c74a', '6db442'], shards(45, 4))
    trunk(w, 76, 44, 122, 9)
    crown(w, 58, 32, 37, ['3f9b4a', '2f7f3f', '5fb648', '2a6e44'], 6, panes=130)
    for x, y in ((18, 44), (34, 26), (52, 16), (70, 50), (72, 30), (90, 46), (36, 54)):
        w.add(At(x, y, 1).blob((0, -5), (4, 0), (4.5, 5), (0, 8), (-4.5, 5), (-4, 0)), '7a3a7c', fine=True)
    figure(w, 40, 84, 'nathanael', .86, 'smile', arms=((-9, 44), (9, 44)), tall=70, look=-2)
    w.add(under((-4, 140), (30, 136), (60, 138), (108, 134)), ['6db442', '4c9a3f', '5fa83c'], shards(60, 7))
    return w
