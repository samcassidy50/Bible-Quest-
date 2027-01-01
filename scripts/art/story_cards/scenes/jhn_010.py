"""jhn-010 Three Days"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Torn down, and raised up again in three days.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 70, 75))
    w.add(arch(), ['2b2f7a', '343a8c', '24286a'], rays(52, 104, 20, (200,)))
    w.add(ell(52, 104, 66, 76), ['7a4a9c', '8c58ac', '6c408c'], rays(52, 104, 20, (200,), .02))
    w.add(ell(52, 104, 50, 60), ['e8808c', 'f0949c', 'd87080'], rays(52, 104, 20))
    w.add(ell(52, 104, 37, 46), ['ffe08a', 'fff0b8', 'ffd470'], rays(52, 104, 20, (), .02))
    temple(w, 52, 110, .9, ('fffdf0', 'fff3cf', 'fff8de'), 'f7b733', 'f0a840')
    w.add(under((-4, 118), (20, 108), (52, 112), (84, 108), (108, 118)), ['5a4a6a', '6a587a', '4c3e5c'], shards(40, 3))
    for x, y, a in ((18, 124, -20), (52, 126, 8), (86, 124, 24), (34, 138, 12), (70, 140, -14), (12, 144, 10), (94, 143, -8), (50, 147, 0)):
        w.add(At(x, y, 1, 1, a).poly((-9, -6), (9, -6), (9, 6), (-9, 6)), '9a8aa0' if x % 4 else 'b0a0b4', fine=True)
    return w
