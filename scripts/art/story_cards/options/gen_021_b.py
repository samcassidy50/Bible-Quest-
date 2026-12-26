"""gen-021 Into the Ark, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The first drops are on the way: Noah brings his family aboard.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((74, 60, 95))
    w.add(arch(), ['6a7494', '7c88aa', '5a6484', '8f9cbc'], shards(34, 14))
    cloud(w, 24, 26, 1.2)
    cloud(w, 62, 16, 1.1)
    w.add(blob((52, 40), (82, 44), (112, 40), (112, 128), (66, 128), (56, 90)), ['9a5a2c', 'b06c36', '8a4e26', 'c07c40'], bricks(10, 25))
    w.add(poly([(74, 58), (100, 58), (100, 112), (74, 112)]), ['ffd86a', 'ffe98a', 'fff3c0'], rays(87, 50, 18))
    hills(w, 124, ['86a04a', '768f40', '98b058'], 17, 60, 3)
    w.add(poly([(74, 110), (100, 110), (70, 152), (-6, 152), (-6, 140)]), ['c98d4a', 'b87a3c', 'd69c58'], (X - Y * .4 + 300) // 9)
    figure(w, 86, 68, 'noah', .5, arms=((-22, 14), (6, 46)), look=-2)
    figure(w, 64, 82, 'noah-wife', .5, arms=((-5, 46), (16, 26)), look=2)
    figure(w, 44, 88, 'shem', .52, look=2)
    figure(w, 24, 94, 'wife-1', .52, look=2)
    rain(w, 8, 60, 40, 74, 7)
    return w
