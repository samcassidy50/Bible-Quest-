"""gen-001 In the Beginning"""

import math

import numpy as np

from ..glass import *

IDEA = 'Light bursts over the dark, deep waters. The light is God’s work, so there is no sun yet.'
STATUS = 'draft'  # 'approved' once the user has said yes to this window


def scene() -> Win:
    w = Win((52, 56, 74))
    cx, cy = 52, 56
    rc = rays(cx, cy, 20, (30, 50, 70))
    w.add(arch(), ['f7a823', 'ffd447'], rc, pick=lambda c: c % 1000)
    far = np.hypot(X+.5-cx, Y+.5-cy)
    w.add(arch() & (far > 50), ['35236e', '4a2f8f', '293a8c'], rc)
    w.add(arch() & (far > 70), ['1d1a52', '271f62', '1b2a66'], rc)
    star = np.zeros((GH, GW), bool)
    for i in range(4):
        a = i*math.pi/2
        L = 44
        star |= poly([(cx+L*math.cos(a), cy+L*math.sin(a)), (cx+13*math.cos(a+.39), cy+13*math.sin(a+.39)), (cx+13*math.cos(a-.39), cy+13*math.sin(a-.39))])
    w.add(star | ell(cx, cy, 9, 9), ['fff3b0', 'ffe98a'], rays(cx, cy, 8, (), .0625), fine=True)
    w.add(ell(cx, cy, 11, 11), 'fffdf0', fine=True)
    sea = under((-4, 108), (14, 104), (32, 110), (52, 105), (72, 110), (90, 104), (108, 108))
    wc = waves(9, 2.2, 36, 22)
    w.add(sea, ['17306f', '1f4a94', '142457', '2a5fa8'], wc)
    path = sea & (abs(X-cx+2.5*np.sin(Y/3)) < 7+(Y-106)*.2)
    w.add(path, ['ffd447', 'f7b733', 'ffe98a'], wc//100)
    return w
