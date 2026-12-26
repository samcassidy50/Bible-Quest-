"""gen-024 The Raven and the Dove"""

import numpy as np

from ..glass import *
from ..people import *

IDEA = 'The dove comes back to Noah with a fresh olive leaf.'
STATUS = 'draft'  # 'approved' once the user has said yes to this window


def scene() -> Win:
    w = Win((84, 40, 92))
    w.add(arch(), ['5fb4dc', 'f9c74f', '8fd0e6', 'fbe3a0'], rays(84, 122, 22, (64, 92)), pick=lambda c: c % 1000 + c//1000)
    w.add(under((-4, 114), (30, 110), (70, 114), (108, 110)), ['1d6fae', '2486c2', '185a96', '3aa0cf'], waves(8, 2, 38, 22))
    # Ark: hull, house, roof.
    hull = blob((-10, 88), (30, 88), (70, 86), (98, 76), (92, 98), (78, 116), (40, 122), (-10, 122))
    w.add(hull, ['9a5a2c', 'b06c36', '8a4e26', 'c07c40'], np.floor((Y+.06*X)/9).astype(int)*50 + (X + (Y//9)*13)//30)
    w.add(poly([(-5, 40), (57, 40), (57, 88), (-5, 88)]), ['c98d4a', 'b87a3c', 'd69c58'], X//11)
    w.add(poly([(-5, 24), (40, 24), (60, 42), (-5, 42)]), ['b8402f', 'd0523a', 'a03428'], (Y//9)*50 + (X + (Y//9)*6)//15)
    w.add(blob((14, 88), (13, 58), (20, 48), (34, 44), (48, 48), (55, 58), (54, 88)) & (Y < 87), ['ffd447', 'f7b733'], X//14)
    # Noah: robe, hair, face, beard.
    w.add(blob((16, 90), (18, 78), (28, 73), (40, 73), (50, 78), (52, 90)) & (Y < 87), CAST['noah']['robe'], X//17)
    cx, cy = 34, 62
    w.add(ell(cx, cy-2, 13, 14), CAST['noah']['hair'], X//9)
    w.add(ell(cx, cy, 9.5, 11), CAST['noah']['skin'], var=.02)
    w.add(blob((cx-11, cy+2), (cx-5, cy+4), (cx, cy+3), (cx+5, cy+4), (cx+11, cy+2), (cx+9, cy+14), (cx, cy+21), (cx-9, cy+14)), CAST['noah']['beard'], (X-cx+60)//10)
    eyes(w, cx, cy+.5, 4)
    mouth(w, cx, cy + 7)
    # Arm held out, palm up.
    w.add(blob((44, 80), (54, 74), (66, 70), (70, 75), (68, 80), (56, 86), (46, 88)), ['3d8ad6', '2b6fc2'], (X-40)//16)
    w.add(blob((68, 70), (74, 67), (80, 66), (80, 70), (75, 75), (69, 77)), CAST['noah']['skin'], var=.02)
    # Dove with the olive leaf.
    w.add(blob((84, 44), (82, 34), (86, 22), (91, 32), (93, 45)), ['cfdcec', 'dfe8f4'], Y//10)
    w.add(blob((67, 49), (72, 43), (79, 44), (87, 48), (97, 56), (90, 60), (78, 58), (70, 54)), 'ffffff')
    w.add(blob((76, 48), (70, 38), (66, 24), (74, 26), (82, 34), (88, 47), (82, 53)), ['ffffff', 'e6eef8', 'd3e0f0'], (Y+X//3)//8)
    w.dot(poly([(68, 46), (61, 50), (68, 52)]), 'f58a1f')
    w.dot((X >= 71) & (X <= 72) & (Y >= 49) & (Y <= 50), '17121f')
    for p in (((63, 51), (58, 51), (53, 57), (59, 59)), ((64, 52), (69, 57), (67, 65), (62, 60))):
        w.add(blob(*p), '5fb648')
    return w
