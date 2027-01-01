"""jhn-059 Jesus Wept"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Mary falls down crying, and tears of light fall beside her: Jesus cries too.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((74, 70, 90))
    w.add(arch(), ['4a5a9a', '5a6aaa', '3f4c88', '6a78b4'], shards(44, 6))
    figure(w, 20, 56, 'builder-4', .62, 'sad', shut=True)
    figure(w, 45, 42, 'noah-wife', .62, 'sad', look=-1)
    w.add(under((-4, 104), (52, 98), (108, 102)), ['6a8a6a', '5a7a5e', '7a9a78'], shards(60, 9))
    light(w, 80, -4, 156, 46, 9)
    for x, y, s in ((74, 42, 1), (86, 60, 1.2), (76, 80, 1.3), (88, 100, 1.2), (77, 120, 1.3)):
        w.add(At(x, y, s).blob((0, -7), (3.4, 0), (0, 4), (-3.4, 0)), '5ab8f0', fine=1.0)
    kneeling(w, 40, 88, 'mary-bethany', .86, 1, 'sad', arms=((8, 30), (18, 34)), shut=True)
    tears(w, (38, 94), (47, 95), s=1.2)
    return w
