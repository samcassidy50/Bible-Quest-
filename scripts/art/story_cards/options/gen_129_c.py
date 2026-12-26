"""gen-129 The Baker’s Dream, option C"""

import numpy as np

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The cupbearer forgets all about Joseph, who waits in prison.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 75))
    w.add(np.ones_like(X, bool), ['4a4860', '3e3c54', '565470'], bricks(13, 24))
    w.add(poly([(26, 18), (78, 18), (78, 62), (26, 62)]), ['ffd86a', 'ffe98a', 'f7c04a'], rays(52, 70, 22))
    figure(w, 41, 38, 'pharaoh', .46, arms=(None, (12, 34)))
    figure(w, 64, 38, 'cupbearer', .46, arms=((-12, 34), None))
    cup(w, 52, 57, .3, (GOLD, 'd8982c', 'ffe27a'), '8a2a5a')
    w.add(poly([(22, 60), (82, 60), (82, 156), (22, 156)]) | (Y > 60), ['4a4860', '3e3c54', '565470'], bricks(13, 24))
    w.add(poly([(20, 12), (84, 12), (84, 19), (20, 19)]) | poly([(20, 58), (84, 58), (84, 65), (20, 65)]), '7a7890', fine=True)
    w.add(under((-4, 130), (108, 130)), ['c8a050', 'b89040', 'd8b060'], X // 9)
    figure(w, 52, 92, 'joseph-servant', .72, 'sad', arms=((-4, 42), (4, 42)))
    return w
