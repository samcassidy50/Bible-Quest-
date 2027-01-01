"""jhn-079 The Spirit of Truth, option C"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The Spirit’s light sweeps over the dark city and shows what is true.'
STATUS = 'option'


def scene() -> Win:
    w = Win((40, 70, 84))
    w.add(arch(), ['20203c', '2a2a4c', '18182e', '34345a'], rays(8, -14, 40, (70, 110)))
    B = poly([(4, 8), (22, -4), (110, 84), (110, 150), (38, 150)])
    def part(m, dark, lit, cut):
        w.add(m & ~B, dark, cut, fine=True)
        w.add(m & B, lit, cut, fine=True)
    w.add(B, BEAM, rays(4, -14, 90), pick=lambda c: c)
    D, G = ['343a5e', '3e446a', '2c3152'], ['ffdc90', 'f7c870', 'ffe8b0']
    for x0, y0, x1 in ((6, 82, 26), (30, 66, 50), (54, 74, 76), (80, 60, 99)):
        part(box(x0, y0, x1, 126), D, G, bricks(10, 13))
        part(box(x0 - 2, y0 - 4, x1 + 2, y0), ['3e446a'], ['f0b050'], None)
    part(box(-4, 108, 108, 136), D, G, bricks(9, 17))
    for x, y in ((16, 94), (40, 78), (65, 88), (89, 74)):
        w.add(box(x - 3.5, y - 5, x + 3.5, y + 5), '5a3a3a', fine=1.0)
    part(under((-4, 136), (108, 136)), ['24283f', '2c3050'], ['a8c860', '94b850'], X // 19)
    return w
