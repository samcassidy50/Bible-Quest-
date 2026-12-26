"""gen-004 Fish, Birds and Animals, option A"""

from ..glass import *

IDEA = 'Every place gets its creatures: a bird, a lamb and a crawling tortoise, fish and a great whale.'
STATUS = 'option'  # not chosen; kept in case the user wants it


def scene() -> Win:
    w = Win((52, 34, 100))
    w.add(arch(), ['8fd9ee', 'b6e8f2', 'fbe3a0', '74c7e6'], rays(52, 92, 18, (56,)))
    w.add(under((-4, 82), (18, 74), (44, 80), (70, 72), (108, 80)), ['86c74a', '6db442', 'a3d656'], shards(44, 14))
    # dove-like bird, wings raised
    w.add(blob((60, 33), (62, 22), (72, 12), (84, 9), (80, 18), (76, 26), (68, 35)), ['cfdcec', 'dfe8f4'], (X+Y)//10)
    w.add(poly([(40, 40), (24, 36), (27, 42), (21, 45), (29, 47), (27, 52), (43, 47)]), ['dfe8f4', 'f2f6fb'], Y//6)
    w.add(blob((38, 42), (50, 35), (62, 31), (70, 27), (76, 28), (77, 33), (71, 40), (58, 47), (44, 48)), 'ffffff')
    w.add(blob((62, 35), (52, 30), (42, 20), (28, 13), (30, 22), (36, 31), (46, 39), (58, 41)), ['ffffff', 'e6eef8', 'd3e0f0'], (X+Y//2)//9)
    w.add(poly([(76, 28), (84, 31), (76, 34)]), 'f7a823', fine=True)
    w.dot(ell(72.5, 30.5, 1.1, 1.1), '17121f')
    # lamb
    for x in (29, 35, 46, 52):
        w.add(blob((x-1.5, 84), (x+2, 84), (x+2, 96), (x-1.5, 96)), '5b4636')
    body = ell(40, 79, 16, 10) | ell(29, 76, 7, 7) | ell(40, 72, 9, 6) | ell(51, 76, 7, 7)
    w.add(body, ['fff8ea', 'f0e4cf', 'ffffff'], shards(130, 5))
    w.add(blob((52, 66), (60, 64), (66, 70), (64, 77), (57, 78), (52, 73)), '6b5240')
    w.add(blob((52, 66), (46, 68), (47, 72), (53, 70)), '8a6b52')
    w.dot(ell(59.5, 69.5, 1.5, 1.5), 'fff8ea')
    w.dot(ell(60, 69.5, .7, .7), '17121f')
    # tortoise, for "every creature that crawls"
    w.add(ell(75, 94, 4, 4) | ell(89, 94, 4, 4), 'c9a04a', fine=True)
    w.add(blob((92, 88), (95, 80), (101, 80), (102, 86), (96, 92)), 'dcb65c')
    w.add(ell(82, 92, 13, 14) & (Y < 93), ['a8612c', 'c47a38', 'b56b30'], (X-69)//9 + 10*((Y+.5) > 86))
    w.dot(ell(99, 83.5, 1, 1), '17121f')
    sea = under((-4, 103), (18, 99), (38, 104), (58, 99), (80, 104), (108, 99))
    w.add(sea, ['1d6fae', '2486c2', '185a96', '3aa0cf'], waves(9, 2, 40, 24))
    # great sea creature
    w.add(blob((14, 116), (4, 106), (16, 108), (20, 112), (27, 105), (30, 113), (22, 121)), '3a4f9e')
    wh = blob((18, 118), (34, 111), (54, 107), (74, 110), (84, 120), (82, 131), (68, 137), (48, 136), (30, 128))
    w.add(wh, ['4c63b8', '5a74c8', '4257a6'], X//15)
    w.add(wh & under((24, 126), (44, 128), (62, 126), (86, 124)), ['d5e4f2', 'bcd2e8'], X//10)
    w.add(blob((52, 128), (62, 128), (56, 141), (48, 142)), '3a4f9e')
    w.dot(ell(73, 119, 1.6, 1.6), '17121f')
    w.dot(ell(72.5, 118.5, .7, .7), 'ffffff')
    for x, y, c in ((92, 113, 'f7a823'), (92, 139, 'f25c54'), (20, 139, 'ffd447')):
        w.add(ell(x, y, 5.5, 3.6) | poly([(x-4, y), (x-9, y-4), (x-9, y+4)]), c)
        w.dot(ell(x+3, y-.5, .8, .8), '17121f')
    return w
