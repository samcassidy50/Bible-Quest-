"""jhn-092 It Is Finished, option A"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Here is your mother.” From now on, John will take care of Mary.'
STATUS = 'option'


def scene() -> Win:
    w = Win((40, 40, 86))
    sky(w, ('3a4a78', '4a5a8a', '30406c', '5a6898'), 52, -10)
    light(w, 52, -4, 156, 74, 7, ('e8ecf8', 'c8d4ee', 'f8faff'))
    w.add(under((-4, 118), (52, 112), (108, 118)), ['6a5a5a', '5c4e50', '786868'], shards(50, 3))
    hug(w, 63, 62, 'john', 'mary-mother', .98, -1, 'sad', 'sad', False, 6, 29)
    return w
