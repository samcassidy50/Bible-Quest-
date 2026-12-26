"""gen-025 Out of the Ark, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Come out of the ark!” Everyone steps onto dry ground.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 40, 100))
    w.add(arch(), ['8fd3ec', 'fff0b8', 'bfe9f5', '6fbfe4'], rays(52, 48, 24, (40,)), pick=lambda c: c % 1000 + c // 1000)
    hills(w, 78, ['8a94b8', '9aa4c8', 'a4aed0'], 5, 60, 8)
    hills(w, 88, ['a3d656', '86c74a', '6db442'], 17, 70, 3)
    ark(w, 52, 88, .8, True)
    figure(w, 40, 80, 'noah', .42, arms=((-24, 2), (12, 10)))
    figure(w, 62, 82, 'noah-wife', .4, arms=((-5, 46), (22, 4)))
    elephant(w, 24, 122, .5, -1)
    giraffe(w, 82, 124, .46)
    lion(w, 24, 145, .56, -1)
    sheep(w, 54, 132, .5)
    sheep(w, 80, 146, .56)
    bird(w, 22, 42, .46, -1)
    bird(w, 80, 30, .46, 1, ('3d8ad6', '5aa6e4', '2b6fc2'))
    return w
