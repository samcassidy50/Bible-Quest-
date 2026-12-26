"""Draft pixel stained-glass cards with a main figure: gen-024 (Noah) and gen-118 (Joseph).

Uses the painter in paint_samples.py. Style samples, not used by the game.
Run: python3 art/story-card-samples/paint_figures.py   (needs Pillow, numpy and npm install)
"""
import math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.argv = [sys.argv[0], str(HERE), str(HERE.parents[1])]
src = (HERE / 'paint_samples.py').read_text()
exec(src[:src.index('k = 5; g = 24')])  # everything but the part that paints its own sheets

def eyes(w, cx, cy, gap=4.5):
    for sx in (-1, 1):
        ex = int(cx + sx*gap); w.dot((X >= ex-1) & (X <= ex) & (Y >= cy-3) & (Y <= cy-1), '2a1a16'); w.dot((X == ex-1) & (Y == int(cy-3)), 'ffffff')

def noah():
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
    w.add(blob((16, 90), (18, 78), (28, 73), (40, 73), (50, 78), (52, 90)) & (Y < 87), ['2b6fc2', '3d8ad6'], X//17)
    cx, cy = 34, 62
    w.add(ell(cx, cy-2, 13, 14), ['f4f1ea', 'dfe3ee'], X//9)
    w.add(ell(cx, cy, 9.5, 11), 'c98757', var=.02)
    w.add(blob((cx-11, cy+2), (cx-5, cy+4), (cx, cy+3), (cx+5, cy+4), (cx+11, cy+2), (cx+9, cy+14), (cx, cy+21), (cx-9, cy+14)), ['ffffff', 'eef0f4'], (X-cx+60)//10)
    eyes(w, cx, cy+.5, 4)
    w.dot((Y == cy+7) & (abs(X-cx) <= 2) | (Y == cy+6) & (abs(X-cx) == 3), 'a3392f')
    # Arm held out, palm up.
    w.add(blob((44, 80), (54, 74), (66, 70), (70, 75), (68, 80), (56, 86), (46, 88)), ['3d8ad6', '2b6fc2'], (X-40)//16)
    w.add(blob((68, 70), (74, 67), (80, 66), (80, 70), (75, 75), (69, 77)), 'c98757', var=.02)
    # Dove with the olive leaf.
    w.add(blob((84, 44), (82, 34), (86, 22), (91, 32), (93, 45)), ['cfdcec', 'dfe8f4'], Y//10)
    w.add(blob((67, 49), (72, 43), (79, 44), (87, 48), (97, 56), (90, 60), (78, 58), (70, 54)), 'ffffff')
    w.add(blob((76, 48), (70, 38), (66, 24), (74, 26), (82, 34), (88, 47), (82, 53)), ['ffffff', 'e6eef8', 'd3e0f0'], (Y+X//3)//8)
    w.dot(poly([(68, 46), (61, 50), (68, 52)]), 'f58a1f'); w.dot((X >= 73) & (X <= 74) & (Y >= 48) & (Y <= 49), '17121f')
    for p in (((63, 51), (58, 51), (53, 57), (59, 59)), ((64, 52), (69, 57), (67, 65), (62, 60))): w.add(blob(*p), '5fb648')
    return w

def joseph():
    w = Win((52, 40, 96)); cx, cy = 52, 62
    w.add(arch(), ['1f2468', '2b2f86', '3a2f86', '24409a'], rays(cx, 62, 18, (34, 52)))
    # Sun, moon and eleven stars.
    pts = [(17 + (12 if i % 2 == 0 else 8)*math.cos(i*math.pi/10), 58 + (12 if i % 2 == 0 else 8)*math.sin(i*math.pi/10)) for i in range(20)]
    w.add(poly(pts), 'f58a1f'); w.add(ell(17, 58, 7, 7), 'ffe04d', fine=True)
    w.add(ell(87, 58, 10, 10) & ~ell(82.5, 54.5, 8.5, 8.5), 'f4f1dc')
    for i in range(11):
        a = math.pi*(1.09 + .82*i/10); x, y = cx + 37*math.cos(a), 54 + 40*math.sin(a); r = 5
        w.add(poly([(x + (r if j % 2 == 0 else r*.42)*math.cos(j*math.pi/4 - math.pi/2), y + (r if j % 2 == 0 else r*.42)*math.sin(j*math.pi/4 - math.pi/2)) for j in range(8)]), 'fff0a0', fine=True)
    w.add(under((-4, 104), (26, 98), (52, 102), (78, 98), (108, 104)), ['c98d2f', 'dba53e', 'b87a26'], vor(44, 12))
    # Bundles of grain bowing towards him.
    for bx, base, h, s in ((13, 148, 40, 1), (91, 148, 40, -1)):
        q = lambda *p: [(bx + s*x*h/30, base + y*h/30) for x, y in p]
        w.add(blob(*q((-4, -13), (-6, -22), (0, -30), (9, -30), (17, -22), (18, -14), (11, -17), (5, -18), (4, -13))), ['ffd447', 'f7b733', 'ffe27a'], (X + Y*s + 200)//7)
        w.add(poly(q((-4, -12), (4, -12), (8, 0), (-8, 0))), ['e8a52c', 'f7b733'], X//6)
        w.add(poly(q((-5.5, -14.5), (5.5, -14.5), (5.5, -10), (-5.5, -10))), 'c8322e', fine=True)
    # The robe of many colours: one jewel colour to each band.
    bands = ['d8342e', 'f7b733', '2b6fc2', '3f9b4a', '8a48b0', 'f58a1f']
    robe = blob((41, 82), (52, 78), (63, 82), (67, 102), (74, 146), (52, 152), (30, 146), (37, 102))
    w.add(robe, bands, (Y + (X-cx)**2//90)//9, var=.05, pick=lambda c: c)
    for s in (-1, 1):
        q = lambda *p: blob(*[(cx + s*x, y) for x, y in p])
        w.add(q((27, 97), (33, 90), (39, 89), (38, 97), (31, 104)), 'c98757', var=.02)
        w.add(q((9, 81), (16, 82), (23, 89), (32, 94), (32, 106), (22, 108), (12, 100)), bands, np.hypot(X-cx-s*6, Y-80).astype(int)//9, var=.05, pick=lambda c: c + 4)
    # Head.
    w.add(blob((47, 72), (57, 72), (58, 82), (52, 85), (46, 82)), 'b97749')
    w.add(ell(cx, cy, 11.5, 13.5), 'c98757', var=.02)
    w.add(blob((38, 62), (37, 51), (43, 45), (51, 42), (60, 44), (67, 51), (66, 62), (61, 55), (54, 53), (46, 54)), ['3a2418', '4a2f1f', '5a3320'], (X-cx+90)//9)
    eyes(w, cx, cy+1)
    w.dot((Y == cy+7) & (abs(X-cx) <= 2) | (Y == cy+6) & (abs(X-cx) == 3), 'a3392f')
    return w

T = [('The Raven and the Dove', noah), ('Joseph’s Dreams', joseph)]
k, g = 5, 24
im = Image.new('RGB', (2*CW*k + 3*g, CH*k + 2*g), '#15121d')
for i, (t, f) in enumerate(T): im.paste(big(f, t, k), (g + i*(CW*k+g), g))
im.save(HERE / 'noah-and-joseph.png')
# The collection grid at about the size cards would have on the game's 1280x720 screen (two rows need a little less).
allc = S + T; grid = Image.new('RGB', (1280, 800), '#15121d')
order = [(0, {'gold': True}), (1, {}), (2, {'gold': True}), (3, {}), (4, {}), (5, {'gold': True}), (6, {}), (1, {'lit': .3}), (3, {'lit': .3}), (6, {'lit': .3})]
for i, (j, o) in enumerate(order):
    t, f = allc[j]; c = big(f, '???' if 'lit' in o else t, 2, **o)
    grid.paste(c, (3 + (i % 5)*255, 8 + (i//5)*392))
grid.save(HERE / 'grid-with-figures.png')
