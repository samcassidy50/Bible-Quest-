"""jhn-038 Where Is He From?"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'They try to grab Him, but no hand can touch Him: God sent Him, and it is not time yet.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 40, 82))
    w.add(arch(), ['5a2f7c', '6a3a8c', '4a2668', '7a4a9c'], rays(52, -24, 26, (70, 104, 138)))
    beam(w, (42, -6), (62, -6), (33, 156), (71, 156))
    hand_in(w, -12, 62, 31, 70, 'b9774a', ['4a5a6a', '5a6a7a'], 12.5)
    hand_in(w, 116, 78, 72, 82, '9a5f3a', ['ece4d0', 'd8cfb8'], 12.5)
    hand_in(w, -12, 120, 28, 106, 'c98757', ['d8752a', 'e8883a'], 12.5)
    hand_in(w, 116, 132, 75, 118, 'b9774a', ['4a5a6a', '5a6a7a'], 12.5)
    return w
