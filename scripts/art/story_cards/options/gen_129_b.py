"""gen-129 The Baker’s Dream, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'At Pharaoh’s birthday feast, the cupbearer puts the cup in his hand again.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 95))
    palace(w, 124)
    throne(w, 62, 62, .8)
    figure(w, 62, 62, 'pharaoh', .8, arms=((-22, 26), (12, 44)), look=-1)
    figure(w, 22, 72, 'cupbearer', .76, arms=((-6, 46), (18, 24)), look=2)
    cup(w, 40, 96, .5, (GOLD, 'd8982c', 'ffe27a'), '8a2a5a')
    table(w, 70, 116, 74, 30)
    basket(w, 52, 116, .8)
    w.add(ell(76, 113, 11, 4), 'd8d0c0', fine=True)
    for x, c in ((70, 'e8372f'), (77, 'f7a823'), (83, '8a48b0')):
        berry(w, x, 110, c, 3.6)
    jar(w, 95, 116, .7)
    return w
