"""gen-023 Water Everywhere, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The waves are huge, but they lift the ark up instead of pulling it down.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 40, 95))
    w.add(arch(), ['3a4470', '4a5484', '2e3660', '5a6494'], shards(38, 14))
    cloud(w, 80, 26, 1)
    rain(w, 40, 98, 34, 60, 10, 5)
    light(w, 34, -4, 80, 56)
    w.add(under((-6, 112), (16, 96), (36, 88), (58, 92), (76, 104), (92, 104), (108, 90)), ['2486c2', '3aa0cf', '1d6fae'], waves(9, 3, 40, 24))
    ark(w, 40, 92, .66, turn=-6)
    w.add(under((-6, 116), (10, 102), (34, 92), (56, 95), (74, 110), (92, 110), (108, 96)), ['2486c2', '3aa0cf', '1d6fae'], waves(9, 3, 40, 24))
    w.add(blob((112, 60), (92, 58), (76, 68), (72, 82), (78, 90), (86, 86), (84, 78), (92, 74), (100, 80), (104, 100), (112, 104)), ['5bbbe0', 'bfe9f5', '3aa0cf'], (X + Y) // 11)
    w.add(under((-6, 128), (20, 118), (44, 128), (70, 134), (108, 122)), ['185a96', '1d6fae', '154a80'], waves(9, 3, 40, 24, 2))
    for x, y in ((66, 76), (70, 66), (78, 58)):
        w.add(ell(x, y, 2.8, 2.8), 'bfe9f5', fine=1.0)
    return w
