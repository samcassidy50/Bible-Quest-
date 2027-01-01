"""jhn-077 Love One Another"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“I have called you friends.” Peter, John and James stand arm in arm.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 40, 95))
    w.add(arch(), ['f7a8b0', 'ffc89a', 'f58fa8', 'ffe0b0'], rays(52, 120, 26, (60, 90)), pick=lambda c: c % 1000 + c // 1000)
    light(w, 52, -5, 156, 84, 8)
    figure(w, 21, 66, 'peter', .98, 'smile', arms=(None, None), look=2)
    figure(w, 83, 66, 'james', .98, 'smile', arms=(None, None), look=-2)
    figure(w, 52, 76, 'john', .98, 'smile', arms=(None, None))
    arm(w, At(21, 66, .98), CAST['peter'], 11, (22, 36), 1, False)
    arm(w, At(83, 66, .98), CAST['james'], -11, (-22, 36), -1, False)
    return w
