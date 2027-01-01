"""jhn-073 Show Us the Father"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Lord, show us the Father.” Philip asks, and the light is already on his face.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((20, 50, 90))
    w.add(arch(), ['6a3a7a', '7a468c', '5a306a', '8a549c'], shards(40, 21))
    w.add(poly([(-4, 20), (-4, 110), (70, 96), (70, 60)]), BEAM, rays(150, 74, 70), pick=lambda c: c)
    figure(w, 82, 72, 'peter', 1.02, 'flat', arms=(None, (5, 46)), look=-3)
    bust(w, 46, 82, 'philip', 1.1, 'open', arms=((-21, 24), (15, 32)), look=-3)
    return w
