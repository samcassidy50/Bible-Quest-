"""gen-131 Remember Joseph!, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Today I remember!” The cupbearer tells Pharaoh about Joseph.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 95))
    palace(w, 122)
    throne(w, 78, 68, .78)
    figure(w, 78, 68, 'pharaoh', .78, 'open', arms=((-10, 44), (12, 44)), look=-2)
    bubble(w, 40, 36, 24, 22, (32, 70), ['5a5870', '4e4c64', '68667e'])
    figure(w, 40, 36, 'joseph-servant', .52, arms=(None, None), tall=42)
    bars(w, 24, 56, 20, 52, 4, '9aa0b4')
    figure(w, 26, 82, 'cupbearer', .76, 'open', arms=((-18, 0), (16, 34)), look=2)
    return w
