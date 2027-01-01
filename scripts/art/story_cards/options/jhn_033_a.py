"""jhn-033 A Hard Teaching, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'Close up: the bread and the cup, in the light. “Whoever eats this bread will live forever.”'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 84, 80))
    w.add(arch(), ['6a1f3a', '7c2a46', '5a1830', '8c3450'], rays(52, 78, 24, (42, 66)))
    light(w, 52, -6, 122, 84, 8)
    w.add(under((-4, 118), (108, 118)), ['f4ecd8', 'e6dcc2', 'fffaf0'], X // 15)
    w.add(under((-4, 136), (108, 136)), ['c8963c', 'b8842e'], X // 9)
    cup(w, 74, 128, 1.5, ('d8a040', 'f0c050', 'f8d878'), '8a1f34')
    for k in (-1, 1):
        t = At(34 + k * 2, 114, 1.15, k)
        w.add(t.blob((0, -14), (9, -12), (19, -4), (21, 6), (15, 12), (0, 12), (3, 5), (-1, -1), (3, -7)), ['e0a050', 'd49040'], t.across(11), fine=True)
        w.add(t.blob((0, -12), (4, -9), (4, 10), (0, 10), (3, 5), (-1, -1), (3, -7)), 'fff0cc', fine=1.0)
        for q in (9, 14):
            w.dot(t.stroke(1.2, (q - 1, 0), (q + 2, -6)), '9a5f28')
    return w
