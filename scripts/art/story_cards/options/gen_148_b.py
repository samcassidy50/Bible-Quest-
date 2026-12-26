"""gen-148 “Take Me Instead”, option B"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Judah would go to prison himself, so that Benjamin could go home to his father.'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 60, 90))
    w.add(X < 50, ('5a5870', '4e4c64', '68667e'), bricks(13, 24))
    w.add(X >= 50, ['ffd88a', 'ffe9b0', 'f7c06a', 'fff3cf'], rays(80, 30, 24, (34,)), pick=lambda c: c % 1000 + c // 1000)
    w.add(ell(80, 30, 8, 8), 'fffdf0')
    w.add((Y > 112) & (X >= 50), ['d8b070', 'c8a060', 'e4c084'], shards(80, 9))
    w.add((Y > 118) & (X < 50), ['4a4458', '3e3a4c', '56506a'], bricks(10, 22))
    tent(w, 88, 116, .66)
    figure(w, 25, 64, 'judah', .78, 'smile', arms=((-5, 46), (8, 40)), look=2)
    bars(w, 7, 43, 34, 138, 4, '9aa0b4')
    w.add(poly([(-4, 32), (50, 32), (50, 38), (-4, 38)]) | poly([(-4, 132), (50, 132), (50, 138), (-4, 138)]), '7a8094', fine=True)
    figure(w, 86, 78, 'jacob', .58, arms=((-22, 14), (5, 46)), look=-2)
    figure(w, 64, 86, 'benjamin', .6, arms=((-5, 44), (20, 14)), look=2)
    return w
