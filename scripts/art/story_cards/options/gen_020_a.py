"""gen-020 Two of Every Kind, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Two of every kind come to be kept alive.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    w.add(arch(), ['fff0b8', 'bfe9f5', 'ffe08a', '8fd3ec'], rays(52, -8, 26, (50, 80)), pick=lambda c: c % 1000 + c // 1000)
    for y, cols in ((60, ['a3d656', '86c74a']), (88, ['6db442', '5fa83c']), (116, ['4c9a3f', '3d8540']), (143, ['8a5a2e', '7a4a26'])):
        w.add(under((-4, y), (30, y - 2), (74, y - 2), (108, y)), cols, X // 26)
    for k, f in ((-1, 1), (1, -1)):
        c = lambda q: 52 + k * q
        bird(w, c(18), 30, .5, f, *((('ffffff', 'e6eef8', 'd3e0f0'),) if k < 0 else (('e8f0fb', 'cfdcec', 'ffffff'),)))
        giraffe(w, c(35), 86, .56, f)
        sheep(w, c(13), 62, .5, f)
        elephant(w, c(25), 115, .62, f)
        lion(w, c(26), 142, .66, f, mane=k < 0)
    return w
