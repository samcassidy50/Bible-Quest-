"""gen-002 Sky, Sea and Land"""

from ..glass import *

IDEA = 'Water above, sky between, then dry land with fruit trees and the sea below.'
STATUS = 'draft'  # 'approved' once the user has said yes to this window


def scene() -> Win:
    w = Win((60, 58, 95))
    w.add(arch(), ['bfe9f5', 'a5dcf0', 'd8f3f4', 'f6efc4'], shards(26, 4))
    up = poly([(-5, -5), (109, -5)] + smooth([(109, 40), (88, 32), (70, 27), (52, 31), (34, 27), (16, 33), (-5, 41)], False))
    w.add(up, ['2b6fc2', '3d8ad6', '1f58a6', '5aa6e4'], waves(8, 2.4, 34, 20))
    w.add(under((-4, 106), (18, 97), (44, 88), (66, 86), (88, 92), (108, 103)), ['7cbf45', '94cf4f', '5fa83c'], shards(34, 9))
    w.add(under((-4, 119), (20, 114), (46, 104), (70, 102), (90, 107), (108, 112)), ['c98d4a', 'b87a3c', 'dba55e'], shards(40, 12))
    w.add(blob((57, 96), (60, 84), (58, 70), (68, 70), (66, 84), (70, 97)), ['7a4a26', '8f5a2e'], Y//10)
    top = ell(62, 60, 20, 15) | ell(49, 66, 11, 9) | ell(75, 66, 11, 9) | ell(62, 49, 12, 9)
    w.add(top, ['3f9b4a', '2f7f3f', '5fb648', '78c24f'], shards(95, 3))
    for x, y in ((52, 64), (63, 53), (73, 64), (62, 67)):
        w.add(ell(x, y, 3.6, 3.6), 'e8372f', fine=True)
        w.dot(ell(x-1, y-1, 1, 1), 'ffc9b0')
    for x, h in ((20, 12), (28, 9), (86, 11)):
        yb = 107 if x < 50 else 102
        w.add(blob((x-1.5, yb), (x-6, yb-h*.6), (x-3, yb-h*.7), (x, yb-h), (x+4, yb-h*.75), (x+6, yb-h*.6), (x+1.5, yb)), '3f9b4a')
        w.add(ell(x, yb-h, 3.4, 3.4), 'ffd447' if x != 28 else 'f08fc0', fine=True)
    w.add(under((-4, 126), (16, 123), (36, 128), (56, 123), (76, 128), (94, 123), (108, 126)), ['1f7fa8', '2b99bd', '17648f', '46b3cc'], waves(8, 2, 38, 22, 1))
    return w
