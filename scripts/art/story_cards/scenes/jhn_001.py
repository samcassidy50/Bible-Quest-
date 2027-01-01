"""jhn-001 In the Beginning, the Word"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The light shines in the darkness, and all that was made comes out of it.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 72, 80))
    w.add(arch(), ['1f1c4c', '2a2360', '191640', '34286e'], rays(52, 72, 20, (47,)))
    w.add(star(52, 72, 47, 8, .5), ['f7b733', 'ffd447'], rays(52, 72, 16), pick=lambda c: c)
    w.add(star(52, 72, 30, 8, .6), ['ffe98a', 'fff3c0'], rays(52, 72, 16), pick=lambda c: c)
    w.add(ell(52, 72, 12, 12), 'fffdf0', fine=True)
    bird(w, 27, 36, .52, 1)
    w.add(stroke(4, (79, 36), (79, 51)), '8f5a2e', fine=True)
    w.add(ell(79, 33, 11, 9), ['5fb648', '3f9b4a'], X // 9, fine=True)
    for x, y in ((74, 35), (83, 31)):
        berry(w, x, y, 'e8372f', 2.6)
    sheep(w, 22, 135, .72, 1)
    fish(w, 82, 120, 1, -1, 'f58a1f')
    return w
