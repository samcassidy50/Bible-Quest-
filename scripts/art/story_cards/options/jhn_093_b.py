"""jhn-093 Blood and Water, option B"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'John was there and saw it. “What I say is true, so that you may believe too.”'
STATUS = 'option'


def scene() -> Win:
    w = Win((70, 40, 88))
    sky(w, ('d88a6a', 'e8a87a', 'c8746a', 'f4c890'), 80, -10)
    w.add(under((-4, 92), (40, 84), (78, 66), (108, 80)), ['7a5a70', '6c4e64', '8a687e'], shards(60, 6))
    cross(w, 82, 69, .48, True, '3a2428')
    w.add(under((-4, 118), (108, 114)), ['5a4460', '4e3a54', '68506e'], shards(50, 3))
    figure(w, 42, 66, 'john', 1.06, 'sad', arms=((3, 36), (29, 10)), look=1)
    return w
