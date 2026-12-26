"""gen-125 Joseph Says No, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“How could I do such a wicked thing and sin against God?” Joseph says no.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((40, 50, 90))
    w.add(arch(), ['6a2f5a', '7a3a68', '5a264c', '8a4676'], rays(40, 62, 20, (44, 66)))
    light(w, 38, -4, 156, 78)
    figure(w, 82, 78, 'potiphar-wife', .72, 'smile', arms=((-20, 30), (6, 46)), look=-2)
    figure(w, 38, 60, 'joseph-servant', .96, 'flat', arms=((-7, 48), (25, 12)), look=-1)
    return w
