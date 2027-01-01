"""jhn-049 Now I See"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = '“One thing I do know: I was blind, and now I see!” His parents are too afraid to say so.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((84, 40, 92))
    w.add(arch(), ['3f9b6a', '5fb67a', '2f8a5e', '86cc8a'], rays(112, -10, 30, (64, 100, 136)), pick=lambda c: c % 1000 + c // 1000)
    beam(w, (66, -8), (100, 6), (40, 150), (116, 150))
    w.add(under((-4, 130), (108, 130)), ['3a6a52', '447860', '305a46'], bricks(10, 26))
    figure(w, 72, 54, 'blind-man', .96, 'smile', 88, arms=((-12, 9), (21, -8)))
    wide_eyes(w, 72, 54, .96)
    patches(w, 72, 54, .96)
    figure(w, 17, 84, 'c-father', .76, 'sad', 82, arms=(None, None), look=-3)
    figure(w, 40, 92, 'c-mother', .74, 'sad', 78, arms=((-8, 22), (6, 22)), look=-3)
    arm(w, At(17, 84, .76), CAST['c-father'], 12.5, (21, 38), 1, True)
    return w
