"""gen-127 Two Dreams in Prison, option A"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Why do you look so sad today?” Joseph cares about the cupbearer and the baker.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 60, 88))
    prison(w, 30, 32, beam=30)
    figure(w, 58, 78, 'cupbearer', .72, 'sad', arms=((-5, 46), (5, 46)))
    figure(w, 86, 80, 'baker', .72, 'sad', arms=((-5, 46), (5, 46)))
    figure(w, 25, 68, 'joseph-servant', .8, 'open', arms=((-6, 46), (22, 30)), look=2)
    return w
