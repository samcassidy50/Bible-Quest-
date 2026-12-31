"""gen-003 Sun, Moon and Stars, option A"""

import numpy as np

from ..glass import *

IDEA = 'One window, half night and half day.'
STATUS = 'option'  # not chosen; kept in case the user wants it


def scene() -> Win:
    w = Win((70, 46, 88))
    day = X + .5 > 52 + 5*np.sin(Y/15)
    w.add(arch() & ~day, ['1f2468', '2b2f86', '3a2f86', '18305f'], shards(44, 21))
    sr = rays(74, 50, 18, (31,), .02)
    w.add(arch() & day, ['7fd0ee', 'f9c74f', 'a9e2f3', 'f7a83a'], sr, pick=lambda c: c % 1000)
    w.add(star(74, 50, 23, 12, .61) & day, ['f58a1f', 'f7a823'], rays(74, 50, 12, (), 1/24))
    w.add(ell(74, 50, 13, 13), ['ffe04d', 'ffd02e'], rays(74, 50, 4, (), .06))
    w.add(ell(74, 50, 7, 7), 'fff6c2')
    w.add(ell(27, 52, 14, 14) & ~ell(34, 47, 12.5, 12.5), ['f4f1dc', 'dfe3ee'], Y//10)
    for x, y, r in ((37, 24, 6), (14, 76, 5), (37, 80, 6.5), (42, 48, 4.5), (22, 98, 4.5)):
        w.add(star(x + .5, y + .5, r), 'fff0a0', fine=True)
    h1 = under((-4, 112), (20, 104), (44, 112), (66, 104), (88, 108), (108, 102))
    v = shards(46, 8)
    w.add(h1 & ~day, ['27566b', '1f4a63', '2f6673'], v)
    w.add(h1 & day, ['8fcf4c', '6fb944', 'a8d957'], v)
    h2 = under((-4, 126), (22, 130), (50, 122), (78, 130), (108, 124))
    v = shards(40, 30)
    w.add(h2 & ~day, ['1c3d55', '24506a'], v)
    w.add(h2 & day, ['4c9a3f', '3d8540'], v)
    return w
