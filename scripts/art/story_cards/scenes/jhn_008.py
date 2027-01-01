"""jhn-008 Water into Wine"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The servant pours from the water jars, and out comes wine.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((62, 90, 80))
    w.add(arch(), ['7a2f5a', '8c3a68', '6a264c', '9c4878'], rays(56, -12, 22, (54, 84)))
    ground(w, 118, ('b87a5a', 'a86c4e', 'c88a68'))
    figure(w, 30, 56, 'servant', .84, 'smile', arms=(None, None), look=3)
    w.add(stroke(5, (68, 68), (75, 74), (77, 86), (77, 102)), 'd8305a', fine=True)
    t = At(44, 78, 1.1, 1, 62)
    w.add(t.blob((-5, 0), (-10, -12), (-6, -22), (-4, -26), (4, -26), (6, -22), (10, -12), (5, 0)), 'd8753a', fine=True)
    w.add(t.stroke(2.4, (-8.6, -14), (0, -13), (8.6, -14)), 'f0d0a0', fine=True)
    arm(w, At(30, 56, .84), CAST['servant'], -12, (18, 28), -1, False)
    arm(w, At(30, 56, .84), CAST['servant'], 12, (34, 36), 1, False)
    cup(w, 77, 128, 1, ('f7c04a', 'e8a83c', 'ffd86a'), 'd8305a')
    for x, y in ((12, 132), (35, 132), (12, 149), (34, 149), (56, 149), (92, 149)):
        jar(w, x, y, .95, 'c8bca8', '8a7e6a')
    return w
