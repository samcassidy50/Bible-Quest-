"""jhn-094 Laid in the Tomb, option B"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'A new tomb in a garden, and the evening light. The story is not over yet.'
STATUS = 'option'


def scene() -> Win:
    w = Win((30, 50, 84))
    sky(w, ('3a3f86', '5a4a96', 'a86a9a', '2f3576'), 52, -10)
    stars(w, ((34, 24, 1.1), (52, 14, 1.3), (68, 26, 1), (82, 46, 1), (20, 46, 1)))
    w.add(under((-4, 86), (52, 80), (108, 86)), ['3a6a5a', '2f5c4e', '467866'], shards(50, 3))
    tomb(w, 52, 116, 1, 'shut', ('a89aac', '988a9e', 'b8aabc'))
    w.add(under((-4, 116), (52, 112), (108, 116)), ['3f7a4a', '356c40', '4c8a56'], shards(60, 5))
    for x, y, c in ((12, 124, 'f4a0c8'), (24, 137, 'ffffff'), (42, 128, 'f7c04a'), (60, 139, 'f4a0c8'), (76, 126, 'ffffff'), (92, 136, 'f7c04a'), (40, 144, 'ffffff')):
        flower(w, x, y, c)
    return w
