"""jhn-078 When the World Hates You, option C"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“I chose you out of the world.” Everyone walks away into the grey, and one friend stands in the light.'
STATUS = 'option'


def scene() -> Win:
    w = Win((66, 70, 72))
    w.add(arch(), ['5a5f7a', '4e536c', '666c88', '444860'], shards(38, 8))
    w.add(under((-4, 108), (52, 104), (108, 108)), ['4a4a60', '3e3e52', '56566e'], shards(60, 9))
    for x, y, who, s in ((16, 60, 'gad', .56), (36, 56, 'asher', .56), (92, 58, 'levi', .56), (14, 86, 'wife-2', .72), (37, 84, 'dan', .72), (96, 86, 'judah', .68)):
        back(w, x, y, dusk(who), s)
    light(w, 66, -5, 142, 50, 7)
    w.add(ell(66, 142, 25, 8), 'fff3c0')
    figure(w, 66, 74, 'john', .8, 'smile', arms=((-5, 40), (5, 40)))
    return w
