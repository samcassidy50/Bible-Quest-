"""gen-168 God Meant It for Good, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph forgives his brothers. “Don’t be afraid. I will take care of you.”'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 90))
    day(w, 52, 34, GOLDEN, (36, 60))
    hills(w, 94, ['a3d656', '86c74a', '6db442'], 17, 60, 3)
    figure(w, 14, 80, 'dan', .56, look=2)
    figure(w, 91, 80, 'reuben', .56, look=-2)
    hug(w, 40, 62, 'joseph-egypt', 'judah', .98, 1, drop=4)
    figure(w, 20, 116, 'child-3', .42, arms=((-14, 12), (14, 12)))
    figure(w, 86, 116, 'child-1', .42, arms=((-14, 12), (14, 12)))
    return w
