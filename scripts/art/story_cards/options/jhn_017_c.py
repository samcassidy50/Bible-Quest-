"""jhn-017 The Woman at the Well, option C"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'She cannot believe it: He knows everything about her, and still offers living water.'
STATUS = 'option'


def scene() -> Win:
    w = Win((30, 20, 115))
    w.add(arch(), ['4a3a8c', '5a4a9c', '3c2e78', '6c5cb0'], shards(34, 12))
    light(w, 22, -6, 154, 96, 8)
    figure(w, 54, 66, 'samaritan', 1.45, 'open', arms=(None, None), look=-3)
    for k in (-1, 1):
        arm(w, At(54, 66, 1.45), CAST['samaritan'], k * 12.5, (k * 11.5, 11), k, False)
    return w
