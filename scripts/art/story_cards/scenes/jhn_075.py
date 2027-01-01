"""jhn-075 My Peace I Give You"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Do not be afraid.” John shuts his eyes, at peace, while the night is still outside.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((46, 60, 92))
    w.add(arch(), ['6aa8c8', '5a98ba', '7cb8d4', '8ac8de'], waves(15, 2.5, 52, 30))
    slant(w, 30, -6, 50, 160, 12, 84, ('fffdf0', 'f0f4d0', 'e0f0e0'))
    window(w, 84, 52, 11, 17)
    bust(w, 46, 72, 'john', 1.46, 'smile', arms=((1, 37), (-1, 44)), look=0, shut=True)
    return w
