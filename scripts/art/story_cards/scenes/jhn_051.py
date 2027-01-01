"""jhn-051 Lord, I Believe"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'The man who can see kneels and believes. Those who say “We can see” keep their eyes shut.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((34, 40, 84))
    w.add(arch(), ['3a2a6a', '46347c', '2e2258', '54408c'], rays(112, 150, 30, (60, 104)))
    w.add(under((-4, 128), (108, 128)), ['4a3a5a', '564668', '3e304e'], bricks(9, 26))
    figure(w, 92, 62, 'pharisee-2', .6, 'sad', 108, arms=((-5, 42), (5, 46)), look=3, shut=True)
    figure(w, 81, 80, 'pharisee', .66, 'sad', 88, arms=((-5, 42), (5, 46)), look=3, shut=True)
    light(w, 54, -6, 150, 34, 12)
    kneel(w, 25, 80, 'blind-man', .84, 'smile', arms=((8, 34), (21, 24)), look=3)
    wide_eyes(w, 27.5, 80, .84, look=.6)
    patches(w, 25, 80, .84, ((15, 69), (-14, 70), (-8, 36)))
    return w
