"""gen-168 God Meant It for Good, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“You meant to hurt me, but God meant it for good.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    w.add(arch(), ['24509a', '1f4488', '2f5fae', '35308a'], rays(52, 48, 22, (54,)))
    light(w, 52, -4, 156, 92, 9)
    figure(w, 52, 54, 'joseph-egypt', .98, 'smile', arms=((-27, 24), (27, 24)))
    bowing(w, 24, 118, 'judah', .54, 1)
    bowing(w, 80, 118, 'reuben', .54, -1)
    bowing(w, 26, 146, 'levi', .54, 1)
    bowing(w, 78, 146, 'dan', .54, -1)
    return w
