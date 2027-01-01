"""jhn-006 Come and See"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“We have found the Messiah!” Andrew runs to fetch his brother Peter.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((88, 34, 110))
    w.add(arch(), ['f7a84a', 'ffc86a', 'f08a44', 'ffdc94'], rays(92, 30, 26, (40, 70)))
    w.add(ell(89, 42, 11, 11), 'fff3c0')
    town(w, 92, 5, ('c8784a', 'b86a40', 'd8885a'), 2, 74, 4, 26, '6a3424')
    w.add(under((-4, 92), (52, 88), (108, 94)), ['e0a858', 'd0984a', 'ecb86a'], shards(40, 10))
    figure(w, 76, 66, 'peter', .86, 'smile', arms=((-22, 42), (12, 46)), look=-3)
    figure(w, 33, 62, 'andrew', .9, 'open', arms=((-20, -2), (27, 44)), look=3)
    return w
