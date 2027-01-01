"""jhn-060 Lazarus, Come Out!"""

from ..animals import *
from ..glass import *
from ..john_b import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Lazarus walks out of the dark tomb alive, still wrapped in strips of cloth, and his sisters run to him.'
STATUS = 'draft'


def scene() -> Win:
    w = Win((52, 110, 95))
    w.add(arch(), ['8fd3ec', '6fbfe4', 'bfe9f5', '5aaede'], rays(52, 70, 22, (50,)))
    w.add(blob((-10, 130), (-4, 60), (16, 34), (48, 22), (84, 34), (106, 62), (114, 130)), ROCK, shards(60, 12))
    w.add(ell(90, 88, 24, 26), ['c8c0b4', 'b8b0a4', 'd4ccc0'], shards(90, 7))
    w.add(blob((22, 124), (22, 62), (36, 38), (52, 32), (68, 38), (82, 62), (82, 124)), ['c8c0d4', 'b4acc0'], rays(52, 80, 14))
    w.add(blob((29, 124), (29, 64), (40, 44), (52, 39), (64, 44), (75, 64), (75, 124)), ['2c2438', '382e46'], Y // 18)
    w.add(under((-4, 122), (52, 117), (108, 122)), ['d8b078', 'c8a068', 'e4c08c'], shards(70, 9))
    w.add(poly([(32, 118), (72, 118), (92, 156), (12, 156)]), BEAM, rays(52, 60, 50), pick=lambda c: c)
    who = CAST['lazarus']
    wrap = ['d8ccb4', 'c4b698', 'e6dcc8']
    t = At(52, 70, .84)
    robe = t.blob((-7, 15), (7, 15), (16, 24), (17, 50), (18, 80), (0, 82), (-18, 80), (-17, 50), (-16, 24))
    w.add(robe, who['robe'], t.across(13), fine=True)
    for y in (30, 44, 58, 72):
        w.add(t.stroke(7, (-22, y + 4), (0, y + 1), (22, y - 6)) & robe, wrap[y // 14 % 3], fine=1.0)
    w.add(t.stroke(5, (13, 58), (24, 66), (22, 80), (30, 88)), wrap[2], fine=True)
    for k in (-1, 1):
        w.add(t.stroke(9.5, (k * 13, 28), (k * 22, 40), (k * 21, 24)), wrap[1], np.floor((Y + k * .5 * X) / 6), fine=True)
        w.add(t.ell(k * 21, 17, 4.4, 4.8), who['skin'], fine=True)
    head(w, 52, 70, 'lazarus', 'smile', .84)
    w.add(t.stroke(7, (-12.5, 4), (-7.5, 15.5), (0, 19.5), (7.5, 15.5), (12.5, 4)), wrap[2], fine=1.0)
    w.add(t.stroke(4.2, (-13.5, -6), (-7, -9), (0, -10), (7, -9), (13.5, -6)), wrap[2], fine=1.0)
    figure(w, 16, 92, 'martha', .7, 'open', arms=((-16, 10), (20, 12)), look=3)
    figure(w, 88, 92, 'mary-bethany', .7, 'open', arms=((-20, 12), (16, 10)), look=-3)
    return w
