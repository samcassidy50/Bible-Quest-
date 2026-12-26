"""gen-008 A Helper for Adam, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'God brings the animals to the man, and he gives each one its name.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((50, 30, 105))
    w.add(arch(), ['bfe9f5', 'fff3cf', '8fd3ec', 'ffe9a0'], rays(52, -8, 26, (56, 86)), pick=lambda c: c % 1000 + c // 1000)
    hills(w, 74, ['a3d656', '86c74a', '6db442'], 17, 60)
    giraffe(w, 78, 112, .85, -1)
    elephant(w, 24, 108, .72)
    figure(w, 52, 66, 'adam', .72, 'open', arms=((-20, 36), (22, 22)))
    w.add(under((-4, 112), (22, 106), (52, 110), (82, 106), (108, 112)), LEAVES, shards(120, 6))
    lion(w, 26, 142, .74)
    sheep(w, 78, 142, .7, -1)
    bird(w, 27, 40, .5, 1, ('e8372f', 'f25c54', 'c42a28'))
    return w
