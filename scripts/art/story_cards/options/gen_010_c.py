"""gen-010 Hiding from God, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“She gave it to me.” “The serpent tricked me.” Everyone points at someone else.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 20, 95))
    w.add(arch(), ['ffd88a', 'fff0b0', 'f7a86a', 'ffe27a'], rays(40, -4, 26, (44, 78)), pick=lambda c: c % 1000 + c // 1000)
    hills(w, 92, ['4a8a5a', '3a7a4c', '5a9a68'], 5, 60)
    figure(w, 24, 66, 'adam-leaf', .8, 'sad', arms=((-8, 46), (28, 34)), look=2)
    figure(w, 60, 70, 'eve-leaf', .8, 'sad', arms=((-6, 46), (21, 18)), look=2)
    w.add(blob((94, 150), (92, 110), (95, 60), (108, 40), (112, 150)), BARK, Y // 13)
    skin = ['9ccc3c', 'c8dc4a', '6faa34']
    w.add(stroke(8, (112, 132), (94, 134), (92, 126), (104, 119), (94, 110), (90, 97)), skin, Y // 7, fine=True)
    w.add(blob((93, 101), (84, 103), (76, 98), (78, 91), (88, 89), (95, 94)), 'c8dc4a', var=.02, fine=True)
    w.dot(ell(85, 94.5, 1.7, 1.7), 'fff6c8')
    w.dot(ell(84.6, 94.5, .6, 1.5), '7a1f1f')
    w.add(under((-4, 134), (22, 130), (52, 134), (84, 138), (108, 142)), LEAVES, shards(120, 6))
    return w
