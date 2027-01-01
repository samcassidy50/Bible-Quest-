"""jhn-033 A Hard Teaching, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *
from ..john_c import *

IDEA = 'A girl holds the bread close and is at peace: “Whoever feeds on Me will live because of Me.”'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 84, 84))
    w.add(arch(), ['f0b84a', 'f8cc6a', 'e8a038', 'ffe09a'], rays(52, 96, 26, (48, 74)), pick=lambda c: c % 1000 + c // 1000)
    beam(w, (10, 4), (38, -8), (18, 156), (92, 156))
    bust(w, 52, 62, 'c-girl', 1.45, 'smile', shut=True)
    w.add(At(52, 62, 1.45).blob((-20, 20), (-9, 17), (0, 26), (9, 17), (20, 20), (28, 32), (31, 80), (-31, 80), (-28, 32)), ['8a3a6a', '9a4a7a', '7a2f5c'], X // 15)
    loaf(w, 52, 112, 17, ('e8a848', 'f4bc60', 'dc9838'))
    p = CAST['c-girl']
    for k in (-1, 1):
        t = At(52, 112, 1, k)
        w.add(t.stroke(15, (40, 24), (31, 20), (23, 14)), '7a2f5c', fine=True)
        w.add(t.blob((27, 15), (23, 2), (17, -2), (13, 1), (11, 7), (5, 10), (6, 15), (18, 20)), p['skin'], var=.02, fine=True)
    return w
