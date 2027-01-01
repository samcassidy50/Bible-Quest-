"""jhn-097 Peace Be with You"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'The doors are locked, but Jesus comes. “Peace be with you!” His friends are full of joy.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 84, 74))
    w.add(arch(), ['4a3a78', '403268', '56448a'], bricks(13, 22))
    bolted(w, 52, 114, 62, 96, bars=(.73,))
    w.add(under((-4, 110), (108, 110)), ['7a5a5a', '6a4c50', '886868'], rays(52, 60, 26))
    light(w, 52, -4, 156, 52, 7)
    for x, y, a in ((28, 66, 'nathanael'), (76, 66, 'philip')):
        figure(w, x, y, a, .58, 'smile', arms=(None, None), look=2 if x < 52 else -2)
    for x, y, a in ((10, 76, 'andrew'), (94, 76, 'james')):
        figure(w, x, y, a, .62, 'smile', arms=(None, None), look=3 if x < 52 else -3)
    figure(w, 26, 92, 'peter', .82, 'open', arms=((-12, 42), (23, 14)), look=3)
    figure(w, 79, 94, 'john', .78, 'smile', arms=((-23, 14), (12, 42)), look=-3)
    return w
