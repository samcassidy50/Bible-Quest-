"""jhn-004 A Voice in the Wilderness"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Make a straight road for the Lord!” John calls in the wilderness.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((70, 40, 105))
    w.add(arch(), ['6fbfe4', '8fd3ec', 'bfe9f5'], rays(70, 64, 22, (40,)))
    w.add(under((-4, 74), (20, 58), (40, 68), (60, 62), (84, 52), (108, 66)), ['d89a58', 'c88848', 'e4ac6a'], shards(60, 6))
    w.add(under((-4, 78), (52, 74), (108, 78)), ['f0cf8a', 'e6c076', 'f7dc9e'], shards(50, 14))
    w.add(poly([(68, 76), (74, 76), (106, 154), (40, 154)]), ['fff6dc', 'f7e8c0', 'fffaf0'], rays(71, 64, 40), pick=lambda c: c)
    for x, y, r in ((54, 92, 6), (92, 96, 7), (98, 116, 7)):
        stone(w, x, y, r, 'b08050')
    figure(w, 30, 62, 'baptist', .94, 'open', arms=((-20, 46), (31, 22)), look=2)
    return w
