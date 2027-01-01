"""jhn-080 Sorrow Turned to Joy"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The same face, twice: crying in the dark for a little while, then full of joy in the light.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((88, 50, 84))
    L = X + .5 < 52 + 5 * np.sin(Y / 17)
    w.add(arch() & L, ['2a3468', '35407c', '222a58', '3f4a8c'], shards(44, 8))
    w.add(arch() & ~L, ['ffd86a', 'fff0b0', 'ffc04a', 'ffe790'], rays(112, 24, 40, (40, 66, 92)), pick=lambda c: c % 1000 + c // 1000)
    bust(w, 27, 84, 'peter', 1.04, 'sad', arms=((-4, 44), (4, 46)), look=-1, shut=True)
    tears(w, (21, 91), (20, 99), (31.5, 92), s=1.2)
    bust(w, 78, 78, 'peter', 1.04, 'smile', arms=((-15, 8), (17, 6)), look=0)
    return w
