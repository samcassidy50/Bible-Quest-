"""jhn-099 Nets Full of Fish"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Throw the net on the right side.” So many fish that they cannot pull the net in!'
STATUS = 'draft'


def scene() -> Win:
    w = Win((70, 50, 95))
    day(w, 20, -6, ('ffd88a', 'f9c0a0', 'fff0b8', 'bfe9f5'), (52, 84))
    w.add(under((-4, 54), (30, 50), (70, 53), (108, 50)), ['8a9ac8', '9aaad4', '7a8aba'], X // 19)
    sea(w, 62, ('3aa0cf', '4fb4dc', '2e92c4'), swing=1.5)
    for x, y, a in ((29, 37, 'james'), (46, 35, 'andrew'), (62, 35, 'philip')):
        figure(w, x, y, a, .44, 'smile', arms=(None, None), look=2)
    figure(w, 20, 48, 'thomas', .5, 'smile', arms=(None, (15, 40)), look=2)
    figure(w, 37, 49, 'nathanael', .5, 'open', arms=(None, None), look=2)
    figure(w, 54, 50, 'john', .5, 'open', arms=(None, (16, 42)), look=2)
    figure(w, 71, 42, 'peter', .58, 'open', arms=((-8, 46), (17, 42)), look=2)
    w.add(blob((4, 66), (20, 73), (48, 75), (74, 72), (90, 64), (84, 82), (68, 91), (26, 91), (11, 82)), ['b06c36', '9a5a2c', 'c07c40'], bricks(8, 24))
    sea(w, 86, ('1d6fae', '2486c2', '185a96'), swing=1.5)
    net = blob((84, 70), (94, 84), (101, 108), (90, 134), (60, 143), (30, 134), (28, 112), (50, 98), (74, 88))
    w.add(net, ['2f5f94', '3a6ca2', '28548a'], (X + Y) // 13)
    for x, y, f, a, c in ((82, 92, 1, -40, 'o'), (62, 105, 1, -15, 'y'), (84, 110, -1, 20, 'b'), (43, 116, -1, 10, 'o'), (64, 122, -1, -12, 'b'), (84, 127, 1, -20, 'y'), (46, 131, 1, 5, 'y')):
        fish(w, x, y, .84, f, a, dict(o=('f58a3a', 'e86a2a'), y=('ffd447', 'f7b733'), b=('bfe8f8', '8fd0ec'))[c])
    for k in range(-60, 180, 12):
        w.dot(net & stroke(.7, (k, 60), (k + 90, 150)), 'f0dca8')
        w.dot(net & stroke(.7, (k + 90, 60), (k, 150)), 'f0dca8')
    w.dot(stroke(1.2, (80, 66), (84, 71), (93, 82)), 'f0dca8')
    return w
