"""jhn-005 The Lamb of God"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Look! The Lamb of God!” The Spirit comes down like a dove.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 50, 90))
    w.add(arch(), ['2fa8a0', '3fb8b0', '259088', '58c8be'], rays(52, -10, 30, (60, 86)))
    light(w, 52, -2, 112, 56, 9)
    bird(w, 52, 42, .95, -1, turn=14)
    w.add(under((-4, 112), (52, 104), (108, 112)), ['86c74a', '6db442', 'a3d656'], shards(55, 9))
    sheep(w, 50, 121, 1.15, 1)
    sea(w, 126, high=8)
    return w
