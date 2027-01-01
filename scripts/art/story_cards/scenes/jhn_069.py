"""jhn-069 Do As I Have Done"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The towel, the jug and the bowl are left in the light: now it is their turn to serve.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 84, 84))
    w.add(arch(), ['2f4f8a', '28447a', '3a5c9a', '243c6c'], rays(52, -10, 20, (60, 90)))
    light(w, 52, -5, 128, 88, 12)
    w.add(under((-4, 118), (52, 113), (108, 118)), ['8a5a3a', '7a4c30', '9a6844'], rays(52, 20, 54))
    jug(w, 26, 124, 1.32, 1)
    basin(w, 60, 143, 1.36, ('d8a04a', 'c88c3c', 'e8b460'))
    towel(w, 84, 115, .78)
    return w
