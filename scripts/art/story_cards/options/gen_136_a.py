"""gen-136 Grain Like the Sand, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'So much grain, like the sand of the sea, that Joseph stops counting.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 80, 95))
    day(w, 52, 40)
    granary(w, 18, 84, .86)
    granary(w, 86, 84, .86)
    w.add(under((-6, 122), (12, 104), (30, 86), (52, 66), (74, 86), (92, 104), (110, 122)), ['f7c94a', 'ffd86a', 'f0b83a', 'ffe27a'], shards(170, 9))
    figure(w, 52, 76, 'joseph-egypt', .74, 'open', arms=((-24, 20), (24, 20)))
    w.add(under((-6, 138), (16, 124), (36, 130), (56, 122), (78, 130), (92, 124), (110, 136)), ['f0b83a', 'f7c94a', 'ffd86a'], shards(170, 12))
    return w
