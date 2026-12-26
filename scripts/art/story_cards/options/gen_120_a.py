"""gen-120 Sold to Egypt, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The traders’ camels carry Joseph far away to Egypt.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 40, 95))
    day(w, 26, 60, DAWN, (34, 56), 24)
    w.add(ell(26, 60, 10, 10), 'fff0a8')
    pyramid(w, 70, 88, 20)
    pyramid(w, 90, 88, 12)
    hills(w, 86, ['f0cf8a', 'e6c076', 'f7dc9e'], 7, 50, 3)
    hills(w, 108, ['e0b468', 'd4a458', 'ecc47c'], 17, 50, 3, 2)
    camel(w, 46, 122, .98, 1, ('c23a3a', 'f7c04a'))
    figure(w, 18, 92, 'joseph-tunic', .58, 'sad', arms=((-4, 44), (4, 44)), look=2)
    figure(w, 87, 90, 'trader', .58, arms=((-18, 30), (5, 46)))
    return w
