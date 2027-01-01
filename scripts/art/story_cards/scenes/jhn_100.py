"""jhn-100 Breakfast on the Shore"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“Come and eat breakfast!” Warm fish and bread on the beach, and Peter splashing to shore.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 70, 105))
    day(w, 52, -10, ('bfe9f5', 'ffe0c0', '9ad8ee', 'fff0d0'), (56, 84))
    w.add(under((-4, 46), (40, 42), (74, 45), (108, 41)), ['a8b4d8', 'b8c4e4', '98a4cc'], X // 21)
    sea(w, 52, ('4fb4dc', '3aa0cf', '6cc4e4'), swing=1.5)
    w.add(stroke(1.6, (84, 30), (84, 58)), '7a4a26', fine=1.0)
    w.add(poly([(85, 32), (97, 52), (85, 52)]), 'fff0d0', fine=True)
    w.add(blob((68, 56), (84, 60), (100, 55), (95, 65), (73, 65)), ['b06c36', '9a5a2c'], X // 11, fine=True)
    figure(w, 38, 54, 'peter', .78, 'smile', arms=((-23, 0), (23, 0)), look=1)
    w.add(under((-4, 88), (14, 86), (24, 80), (30, 87), (38, 80), (47, 87), (54, 80), (64, 86), (108, 84)), ['2e92c4', '3aa0cf', '8ad4ee'], waves(7, 1.5, 30, 20))
    w.add(under((-4, 104), (30, 98), (70, 100), (108, 95)), ['f0cf8a', 'e6c076', 'f7dc9e'], shards(70, 5))
    coals(w, 42, 140, 1.25, ((-12, .5), (12, .5), (0, .62)))
    w.add(stroke(2, (10, 116), (74, 116)), '7a4a26', fine=1.0)
    for x in (13, 71):
        w.add(stroke(2.4, (x, 112), (x, 140)), '7a4a26', fine=1.0)
    fish(w, 29, 116, .95, 1, 0, ('d88a4a', 'b86a34'))
    fish(w, 56, 116, .95, 1, 0, ('d88a4a', 'b86a34'))
    basket(w, 87, 134, 1)
    return w
