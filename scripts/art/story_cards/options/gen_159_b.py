"""gen-159 Bury Me with My Fathers, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Israel’s family grows very large in the green land of Goshen.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 95))
    day(w, 52, 26, ('bfe9f5', 'fff3cf', '8fd3ec', 'ffe9a0'), (32, 56))
    hills(w, 70, ['a3d656', '86c74a', 'b8dc78'], 17, 60, 3)
    w.add(under((-4, 78), (52, 74), (108, 78)), ['2486c2', '3aa0cf', '1d6fae'], waves(7, 1.6, 34, 22))
    hills(w, 88, ['6db442', '86c74a', '5fa83c'], 5, 60, 3)
    house(w, 18, 92, 26, 24, door=True)
    house(w, 86, 92, 26, 24, door=True)
    figure(w, 52, 66, 'jacob', .76, 'smile', arms=((-22, 20), (22, 20)))
    for x, y, a in ((14, 98, 'child-1'), (30, 94, 'wife-1'), (74, 94, 'levi'), (90, 98, 'daughter-2')):
        figure(w, x, y, a, .46, look=1 if x < 50 else -1)
    for x, y, a in ((27, 120, 'child-2'), (43, 116, 'child-3'), (61, 116, 'daughter-1'), (77, 120, 'child-1')):
        figure(w, x, y, a, .36, arms=((-14, 12), (14, 12)))
    return w
