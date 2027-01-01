"""jhn-046 Before Abraham, I Am, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'The light was shining long, long before Abraham and his tent: “Before Abraham was born, I AM.”'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 52, 70))
    w.add(arch(), ['241a5a', '30226e', '1c1448', '40308a'], rays(52, 52, 22, (36, 52, 70)))
    for r, c in ((48, '3a4ab0'), (39, '7a4ac0')):
        w.add(ell(52, 52, r, r) & ~ell(52, 52, r - 6, r - 6), [c, '5a3ab0', '4a6ac8'], rays(52, 52, 16, (), r / 100), fine=True)
    glory(w, 52, 52, 30, 20)
    for x, y, r in ((18, 62, 3), (84, 68, 3.2), (30, 88, 3), (76, 92, 2.8), (52, 96, 3), (80, 30, 2.8), (25, 30, 2.8)):
        w.dot(star(x, y, r + 1), 'fff0a0')
    w.add(under((-4, 124), (30, 116), (60, 120), (108, 114)), ['1a2a4a', '22345a', '142038'], shards(40, 7))
    tent(w, 52, 138, .62, ('e0a060', 'd08c4c', 'f0b878'))
    figure(w, 80, 116, 'abraham', .32, 'smile', 84, arms=((-20, 6), (20, 6)))
    return w
