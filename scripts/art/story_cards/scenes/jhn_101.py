"""jhn-101 Do You Love Me?"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Do you love Me?” “You know that I love You.” “Feed My sheep.”'
STATUS = 'draft'


def scene() -> Win:
    w = Win((24, 30, 95))
    day(w, 12, -10, ('fff0b8', 'bfe9f5', 'ffe9a0', '9ad8ee'), (62, 96))
    hills(w, 76, ['86c74a', '9ad84a', '78c24f'], 4, 50, 4)
    sheep(w, 92, 88, .5, -1)
    sheep(w, 72, 84, .46, 1)
    w.add(under((-4, 106), (52, 104), (108, 108)), ['5fa83c', '4c9a3f', '6db442'], shards(50, 8))
    beam(w, 12, -6, 16, 156, 50, 8)
    kneeling(w, 54, 60, 'peter', .94, -1, 'smile', ((6, 38), (29, 20)))
    sheep(w, 86, 136, .9, -1)
    sheep(w, 44, 146, .74, -1, ('ffffff', 'f4ecdc'))
    return w
