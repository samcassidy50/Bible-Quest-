"""gen-026 A New Beginning, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Every life matters to God, because He made people in His own image.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 58, 85))
    w.add(arch(), ['3d6fb8', '4a80c8', '2f5a9c', '5a90d4'], rays(52, 64, 20, (50,)))
    glory(w, 52, 56, 40, 20)
    figure(w, 28, 74, 'noah', .95, arms=((-6, 50), None), look=2)
    figure(w, 77, 78, 'noah-wife', .9, arms=(None, (6, 50)), look=-2)
    figure(w, 52, 94, 'child-2', .62, arms=((-20, 20), (20, 20)))
    w.add(under((-4, 138), (30, 134), (52, 137), (74, 134), (108, 138)), LEAVES, shards(110, 6))
    return w
