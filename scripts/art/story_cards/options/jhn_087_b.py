"""jhn-087 Before the Rooster Crows, option B"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Peter warms his hands, but he looks away. The rooster is just outside.'
STATUS = 'option'


def scene() -> Win:
    w = Win((56, 120, 88))
    w.add(arch(), ['5a3a5a', '4c304e', '684668'], bricks(13, 24))
    w.add(blob((60, 66), (60, 34), (76, 18), (92, 34), (92, 66)) & (Y + .5 < 66), ['8a9ad0', 'f7c0a0', 'a0a8d8'], rays(76, 90, 30))
    rooster(w, 73, 65, .5, 1)
    w.add(poly([(55, 64), (97, 64), (97, 70), (55, 70)]), 'a8846a', fine=True)
    figure(w, 40, 64, 'peter', 1.1, 'sad', arms=((-2, 52), (23, 42)), look=-4)
    coals(w, 66, 145, 1.3)
    return w
