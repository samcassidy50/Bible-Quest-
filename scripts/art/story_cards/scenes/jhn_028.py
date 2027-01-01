"""jhn-028 Twelve Baskets Left"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'Everyone is full, and twelve baskets of bread are left over.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 40, 100))
    w.add(arch(), ['f7b04a', 'ffd070', 'f0943c', 'ffe29a'], rays(52, -20, 30, (52, 74)), pick=lambda c: c % 1000 + c // 1000)
    light(w, 52, -6, 92, 60, 9)
    hills(w, 58, ['4f9a44', '3f8a3c', '62ac4e'], 4, 40, 3)
    for n, y, off in ((2, 78, 0), (3, 99, 0), (3, 120, 0), (4, 142, 0)):
        for k in range(n):
            x = 52 + (k - (n - 1) / 2) * (24.6 if n == 4 else 29)
            w.add(ell(x, y, 13, 2.8), '2f6a34', fine=1.0)
            basket(w, x, y, .87 if n == 4 else .98, cols=('a8642c', '96561f'))
    return w
