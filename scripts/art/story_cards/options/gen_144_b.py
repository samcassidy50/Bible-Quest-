"""gen-144 A Feast with Joseph, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph hurries to his room to cry, because he loves his brother so much.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((74, 60, 88))
    wall(w, ('3a4f9a', '2f4288', '4a5fac'), 14, 28)
    w.add(poly([(-4, 30), (44, 30), (44, 124), (-4, 124)]), ['f0d8a0', 'ffe9b0', 'e8cc8c'], rays(20, 10, 24))
    for x, y, a in ((8, 72, 'dan'), (30, 72, 'levi')):
        figure(w, x, y, a, .46)
    figure(w, 19, 82, 'benjamin', .46)
    w.add(poly([(42, 24), (52, 24), (52, 128), (42, 128)]), ['f7c04a', 'e8a83c'], Y // 12)
    w.add(under((-4, 122), (108, 122)), ['b8704a', 'a86040', 'c88058'], rays(52, 80, 30))
    figure(w, 75, 64, 'joseph-egypt', .9, 'sad', arms=((-9, 14), (9, 14)), shut=True)
    for x, y in ((71, 69), (80, 69), (70, 76), (81, 77)):
        w.dot(ell(x, y, 1.3, 2.1), '4aa8e0')
    return w
