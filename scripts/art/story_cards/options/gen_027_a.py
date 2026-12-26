"""gen-027 The Rainbow Promise, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'God’s sign in the clouds: never again will a flood cover the earth.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 105))
    w.add(arch(), ['bfe9f5', '8fd3ec', 'd8f3f4', 'fff3cf'], shards(30, 4))
    rainbow(w, 52, 84, 50, 4.6)
    cloud(w, 10, 84, .9, ('ffffff', 'e8f0fa', 'd8e4f4'))
    cloud(w, 95, 84, .9, ('ffffff', 'e8f0fa', 'd8e4f4'))
    hills(w, 92, ['86c74a', '6db442', 'a3d656'], 17, 60, 4)
    ark(w, 52, 98, .42)
    hills(w, 112, ['6db442', '5fa83c', '4c9a3f'], 9, 60, 3)
    figure(w, 40, 96, 'noah', .5, arms=((-22, -4), (5, 44)))
    figure(w, 60, 98, 'noah-wife', .47, arms=((-5, 44), (22, -4)))
    figure(w, 21, 104, 'shem', .42)
    figure(w, 80, 104, 'japheth', .42)
    return w
