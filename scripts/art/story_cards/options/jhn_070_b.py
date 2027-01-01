"""jhn-070 And It Was Night, option B"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The bread dipped in the dish, and the money box: Jesus knows who will hand Him over.'
STATUS = 'option'


def scene() -> Win:
    w = Win((40, 100, 80))
    w.add(arch(), ['3a2f5a', '2f264c', '463a6a'], bricks(17, 30))
    window(w, 52, 44, 19, 25)
    w.add(under((-4, 92), (108, 92)), ['a0683a', '8f5a30', 'b07444'], rays(52, 20, 44, (104,)))
    slant(w, 8, -6, 34, 156, 6, 44)
    w.add(ell(36, 124, 27, 12), ['c8643a', 'd87848'], X // 14)
    w.add(ell(36, 121, 21, 7.5), '8a2a2a')
    w.add(At(42, 110, 1, 1, -28).blob((-13, 4), (-12, -6), (0, -10), (12, -6), (13, 4), (0, 8)), ['f0c070', 'e0a850'], X // 12)
    w.add(box(66, 104, 96, 128), ['6a4428', '7c5232'], X // 11)
    w.add(box(63, 97, 99, 106), '8f6238')
    w.add(ell(81, 109, 4, 4.4), 'f7c04a', fine=1.0)
    for x, y in ((66, 137), (77, 141), (88, 136)):
        coin(w, x, y, 4.6)
    return w
