"""gen-119 Into the Pit, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph at the bottom of the empty pit, looking up at the light.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 80))
    w.add(arch(), ['8fd3ec', 'bfe9f5', '6fbfe4'], rays(52, -20, 24, (46,)))
    figure(w, 20, 24, 'simeon', .5, 'flat', arms=(None, None), look=3)
    figure(w, 84, 24, 'levi', .5, 'flat', arms=(None, None), look=-3)
    figure(w, 38, 18, 'reuben', .5, 'sad', arms=(None, None))
    w.add(under((-4, 42), (52, 38), (108, 42)), ['a87a4a', '946a3e', 'bc8c58'], bricks(12, 22))
    pit = blob((30, 40), (52, 36), (74, 40), (80, 80), (84, 134), (52, 144), (20, 134), (24, 80))
    w.add(pit, ['4a2e3c', '3c2434', '5a3a46'], bricks(12, 16))
    w.add(pit & poly([(38, 34), (66, 34), (80, 146), (24, 146)]), ['ffe98a', 'fff3c0', 'ffd86a'], rays(52, -20, 60), pick=lambda c: c)
    figure(w, 52, 84, 'joseph-tunic', .66, 'sad', arms=((-20, 6), (20, 6)))
    return w
