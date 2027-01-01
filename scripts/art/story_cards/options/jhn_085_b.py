"""jhn-085 Torches in the Garden, option B"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Put your sword away!” Peter lowers his sword and listens.'
STATUS = 'option'


def scene() -> Win:
    w = Win((20, 40, 85))
    sky(w, ('1f4a5a', '285a66', '183e4e', '2f6a70'), 20, -10)
    olive(w, 88, 116, 1.3, bark=('3a2a30', '4a3638'))
    w.add(under((-4, 112), (108, 108)), ['2a5a40', '24503a', '34684a'], shards(60, 5))
    beam(w, 14, -6, 12, 156, 44, 8)
    figure(w, 54, 60, 'peter', 1, 'sad', arms=((-9, 40), None), look=-3)
    sword(w, 82, 98, 1, 172)
    arm(w, At(54, 60, 1), CAST['peter'], 12.5, (28, 37), 1, False)
    return w
