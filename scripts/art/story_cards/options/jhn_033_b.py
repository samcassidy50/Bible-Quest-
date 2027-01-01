"""jhn-033 A Hard Teaching, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = '“How can this man give us His body to eat?” The people argue, with the light between them.'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 40, 88))
    wall(w, ('3a5a7a', '33506e', '446888'), 13, 24)
    w.add(under((-4, 124), (108, 124)), ['2a405a', '324a66', '243650'], rays(52, 70, 30, (60,)))
    light(w, 52, -6, 130, 34, 8)
    figure(w, 27, 60, 'c-old-man', .92, 'open', 96, arms=((-9, 20), (20, 26)), look=3)
    figure(w, 78, 60, 'c-grumbler', .92, 'open', 96, arms=((-20, 26), (9, 20)), look=-3)
    return w
