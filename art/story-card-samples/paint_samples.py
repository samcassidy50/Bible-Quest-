"""Draft pixel-art stained-glass story cards for gen-001 to gen-005 (style samples, not used by the game).

Run: python3 art/story-card-samples/paint_samples.py OUT_DIR REPO_DIR  (needs Pillow, numpy and npm install)
"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
GW, GH = 104, 150; SPRING, RISE = 64, 62; PAD = 11; FOOT = 27
CW, CH = GW + 2*PAD, GH + PAD + FOOT
OUT, REPO = sys.argv[1], sys.argv[2]
Y, X = np.mgrid[0:GH, 0:GW]
hexc = lambda s: np.array([int(s[i:i+2], 16) for i in (0, 2, 4)], float)
def arch(inset=0.0, w=GW, h=GH, ox=0, oy=0, yy=Y, xx=X):
    x = xx - ox + .5; y = yy - oy + .5; r = ((w/2)**2 + RISE**2) / w
    top = (np.hypot(x - r, y - SPRING) <= r - inset) & (np.hypot(x - (w - r), y - SPRING) <= r - inset)
    return np.where(y < SPRING, top, (x >= inset) & (x <= w - inset)) & (y <= h - inset) & (y > 0)
def poly(pts):
    im = Image.new('L', (GW*4, GH*4)); ImageDraw.Draw(im).polygon([(x*4, y*4) for x, y in pts], fill=255)
    return np.array(im.resize((GW, GH), Image.BOX)) > 127
def smooth(pts, closed=True, k=8):
    n = len(pts); out = []
    for i in range(n if closed else n - 1):
        g = lambda j: np.array(pts[j % n] if closed else pts[min(max(j, 0), n-1)], float)
        a, b, c, d = g(i-1), g(i), g(i+1), g(i+2)
        for s in range(k):
            t = s/k; out.append(tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    if not closed: out.append(tuple(pts[-1]))
    return out
blob = lambda *p: poly(smooth(list(p)))
def under(*p): return poly(smooth(list(p), False) + [(GW+5, GH+5), (-5, GH+5)])
ell = lambda cx, cy, rx, ry: ((X+.5-cx)/rx)**2 + ((Y+.5-cy)/ry)**2 <= 1
def stroke(pts, w):
    im = Image.new('L', (GW*4, GH*4)); d = ImageDraw.Draw(im)
    q = [(x*4, y*4) for x, y in smooth(pts, False)]; d.line(q, fill=255, width=int(w*4), joint='curve')
    return np.array(im.resize((GW, GH), Image.BOX)) > 110
# ways to cut a shape into panes
def vor(n, seed):
    r = np.random.default_rng(seed); p = r.uniform((-4, -4), (GW+4, GH+4), (n, 2))
    return np.argmin([(X-a)**2 + (Y-b)**2 for a, b in p], 0)
def rays(cx, cy, n, rings=(), off=0.):
    a = ((np.arctan2(Y+.5-cy, X+.5-cx)/(2*math.pi) + off) % 1 * n).astype(int)
    return a + 1000*np.digitize(np.hypot(X+.5-cx, Y+.5-cy), rings)
def waves(h, amp, per, cut, ph=0.):
    v = Y + amp*np.sin(X/per*2*math.pi + ph + np.floor(Y/h)*0); b = np.floor(v/h).astype(int)
    return b*100 + ((X + b*cut*.45)//cut).astype(int)
class Win:
    def __init__(s, light):
        s.id = np.zeros((GH, GW), int); s.grp = np.zeros((GH, GW), int); s.rgb = np.zeros((GH, GW, 3)); s.n = 1; s.g = 1
        s.light = light; s.ink = []; s.fine = np.zeros((GH, GW), bool); s.rng = np.random.default_rng(7)
    def add(s, m, cols, cut=None, var=.10, fine=False, pick=None):
        """cols: one colour or several, dealt out to the panes; `pick(cell)` chooses one."""
        cols = [cols] if isinstance(cols, str) else cols; cut = np.zeros((GH, GW), int) if cut is None else cut
        for c in np.unique(cut[m]):
            mm = m & (cut == c); col = hexc(cols[pick(int(c)) % len(cols)] if pick else cols[s.rng.integers(len(cols))])
            s.rgb[mm] = col * (1 + s.rng.uniform(-var, var)); s.id[mm] = s.n; s.n += 1
        s.grp[m] = s.g; s.g += 1; s.fine[m] = fine
    def dot(s, m, col): s.ink.append((m, hexc(col)))
    def render(s, lit=1.0):
        def edge(a):
            e = np.zeros((GH, GW), bool); e[:, :-1] |= a[:, :-1] != a[:, 1:]; e[:-1] |= a[:-1] != a[1:]; return e
        lead = edge(s.id); big = edge(s.grp) & ~s.fine; thick = big.copy(); thick[:, 1:] |= big[:, :-1]; thick[1:] |= big[:-1]
        lead |= thick & ~s.fine
        img = s.rgb.copy(); lx, ly, R = s.light
        g = np.clip(1.22 - np.hypot(X-lx, Y-ly)/R*.62, .62, 1.25)
        g = np.round((g + (((X+Y) % 2) - .5)*.05)*14)/14            # dithered bands of light
        img *= g[..., None]
        sh = lambda d, ax: np.roll(lead, d, ax)
        hi = (sh(1, 0) | sh(1, 1)) & ~lead; lo = (sh(-1, 0) | sh(-1, 1)) & ~lead & ~hi
        img[hi] = img[hi]*.8 + 255*.2; img[lo] *= .82
        spk = s.rng.random((GH, GW)) < .035; img[spk] = img[spk]*.86 + 255*.14
        img[lead] = hexc('17121f'); hl = lead & ~sh(1, 0) & (g > 1); img[hl] = hexc('2c2436')
        for m, c in s.ink: img[m] = c
        img = np.clip(img, 0, 255)
        if lit < 1: gray = img.mean(2, keepdims=True); img = (gray*.75 + img*.25)*np.array([.23, .25, .36])
        return img
STONE = hexc('6d6a7c')
def card(win, lit=1.0, gold=False):
    yy, xx = np.mgrid[0:CH, 0:CW]; r = np.random.default_rng(3); c = np.zeros((CH, CW, 3))
    row = yy//12; b = (xx + (row % 2)*10)//20; tone = np.random.default_rng(5).uniform(.84, 1.06, (60, 40))
    c[:] = STONE*tone[row, b][..., None]; joint = (yy % 12 == 0) | ((xx + (row % 2)*10) % 20 == 0)
    c[joint] *= .62; c[(yy % 12 == 1) & ~joint] *= 1.16; c *= (1 + (r.random((CH, CW, 1)) - .5)*.10)
    A = lambda k: arch(-k, yy=yy, xx=xx, ox=PAD, oy=PAD)
    trim = ['3a2a18', 'f6d365', 'c98f2b', '8a5a1c'] if gold else ['2b2836', 'b9b5c6', '918da2', '5d5970']
    for k, col in zip((6, 5, 3.6, 2), trim): c[A(k)] = hexc(col)
    c[A(1)] = hexc('17121f')
    m = arch(1); sub = c[PAD:PAD+GH, PAD:PAD+GW]; sub[m] = win.render(lit)[m]
    if gold:
        for x, y in ((9, 9), (CW-10, 9)):
            d = abs(xx-x)+abs(yy-y); c[d <= 5] = hexc('3a2a18'); c[d <= 4] = hexc('c98f2b'); c[d <= 2] = hexc('fff0a8')
    y0 = CH-FOOT+8; c[y0-1:CH-4, 7:CW-7] = hexc('3a2a18'); c[y0:CH-5, 8:CW-8] = hexc('ead9ae'); c[CH-7:CH-5, 8:CW-8] = hexc('c9b07a')
    e = (xx == 0) | (yy == 0) | (xx == CW-1) | (yy == CH-1); c[e] = hexc('1d1a26')
    return Image.fromarray(np.clip(c, 0, 255).astype('uint8'))

def leafy(w, m, seed, n=60): w.add(m, ['3f9b4a', '2f7f3f', '5fb648', '78c24f'], vor(n, seed))

def light():
    w = Win((52, 56, 74)); cx, cy = 52, 56
    rc = rays(cx, cy, 20, (30, 50, 70))
    w.add(arch(), ['f7a823', 'ffd447'], rc, pick=lambda c: c % 1000)
    far = np.hypot(X+.5-cx, Y+.5-cy)
    w.add(arch() & (far > 50), ['35236e', '4a2f8f', '293a8c'], rc)
    w.add(arch() & (far > 70), ['1d1a52', '271f62', '1b2a66'], rc)
    star = np.zeros((GH, GW), bool)
    for i in range(4):
        a = i*math.pi/2; L = 44
        star |= poly([(cx+L*math.cos(a), cy+L*math.sin(a)), (cx+13*math.cos(a+.39), cy+13*math.sin(a+.39)), (cx+13*math.cos(a-.39), cy+13*math.sin(a-.39))])
    w.add(star | ell(cx, cy, 9, 9), ['fff3b0', 'ffe98a'], rays(cx, cy, 8, (), .0625), fine=True)
    w.add(ell(cx, cy, 11, 11), 'fffdf0', fine=True)
    sea = under((-4, 108), (14, 104), (32, 110), (52, 105), (72, 110), (90, 104), (108, 108))
    wc = waves(9, 2.2, 36, 22)
    w.add(sea, ['17306f', '1f4a94', '142457', '2a5fa8'], wc)
    path = sea & (abs(X-cx+2.5*np.sin(Y/3)) < 7+(Y-106)*.2)
    w.add(path, ['ffd447', 'f7b733', 'ffe98a'], wc//100)
    return w
def land():
    w = Win((60, 58, 95))
    w.add(arch(), ['bfe9f5', 'a5dcf0', 'd8f3f4', 'f6efc4'], vor(26, 4))
    up = poly([(-5, -5), (109, -5)] + smooth([(109, 40), (88, 32), (70, 27), (52, 31), (34, 27), (16, 33), (-5, 41)], False))
    w.add(up, ['2b6fc2', '3d8ad6', '1f58a6', '5aa6e4'], waves(8, 2.4, 34, 20))
    w.add(under((-4, 106), (18, 97), (44, 88), (66, 86), (88, 92), (108, 103)), ['7cbf45', '94cf4f', '5fa83c'], vor(34, 9))
    w.add(under((-4, 119), (20, 114), (46, 104), (70, 102), (90, 107), (108, 112)), ['c98d4a', 'b87a3c', 'dba55e'], vor(40, 12))
    w.add(blob((57, 96), (60, 84), (58, 70), (68, 70), (66, 84), (70, 97)), ['7a4a26', '8f5a2e'], Y//10)
    top = ell(62, 60, 20, 15) | ell(49, 66, 11, 9) | ell(75, 66, 11, 9) | ell(62, 49, 12, 9)
    leafy(w, top, 3, 95)
    for x, y in ((52, 64), (63, 53), (73, 64), (62, 67)): w.add(ell(x, y, 3.6, 3.6), 'e8372f', fine=True); w.dot(ell(x-1, y-1, 1, 1), 'ffc9b0')
    for x, h in ((20, 12), (28, 9), (86, 11)):
        yb = 107 if x < 50 else 102
        w.add(blob((x-1.5, yb), (x-6, yb-h*.6), (x-3, yb-h*.7), (x, yb-h), (x+4, yb-h*.75), (x+6, yb-h*.6), (x+1.5, yb)), '3f9b4a')
        w.add(ell(x, yb-h, 3.4, 3.4), 'ffd447' if x != 28 else 'f08fc0', fine=True)
    w.add(under((-4, 126), (16, 123), (36, 128), (56, 123), (76, 128), (94, 123), (108, 126)), ['1f7fa8', '2b99bd', '17648f', '46b3cc'], waves(8, 2, 38, 22, 1))
    return w
def lights():
    w = Win((70, 46, 88)); day = X + .5 > 52 + 5*np.sin(Y/15)
    w.add(arch() & ~day, ['1f2468', '2b2f86', '3a2f86', '18305f'], vor(44, 21))
    sr = rays(74, 50, 18, (31,), .02)
    w.add(arch() & day, ['7fd0ee', 'f9c74f', 'a9e2f3', 'f7a83a'], sr, pick=lambda c: c % 1000)
    pts = []
    for i in range(24):
        a = i*math.pi/12; L = 23 if i % 2 == 0 else 14; pts.append((74+L*math.cos(a), 50+L*math.sin(a)))
    w.add(poly(pts) & day, ['f58a1f', 'f7a823'], rays(74, 50, 12, (), 1/24))
    w.add(ell(74, 50, 13, 13), ['ffe04d', 'ffd02e'], rays(74, 50, 4, (), .06)); w.add(ell(74, 50, 7, 7), 'fff6c2')
    w.add(ell(27, 52, 14, 14) & ~ell(34, 47, 12.5, 12.5), ['f4f1dc', 'dfe3ee'], Y//10)
    for x, y, r in ((37, 24, 6), (14, 76, 5), (37, 80, 6.5), (42, 48, 4.5), (22, 98, 4.5)):
        p = []
        for i in range(8): a = i*math.pi/4 - math.pi/2; L = r if i % 2 == 0 else r*.42; p.append((x+.5+L*math.cos(a), y+.5+L*math.sin(a)))
        w.add(poly(p), 'fff0a0', fine=True)
    h1 = under((-4, 112), (20, 104), (44, 112), (66, 104), (88, 108), (108, 102)); v = vor(46, 8)
    w.add(h1 & ~day, ['27566b', '1f4a63', '2f6673'], v); w.add(h1 & day, ['8fcf4c', '6fb944', 'a8d957'], v)
    h2 = under((-4, 126), (22, 130), (50, 122), (78, 130), (108, 124)); v = vor(40, 30)
    w.add(h2 & ~day, ['1c3d55', '24506a'], v); w.add(h2 & day, ['4c9a3f', '3d8540'], v)
    return w
def creatures():
    w = Win((52, 34, 100))
    w.add(arch(), ['8fd9ee', 'b6e8f2', 'fbe3a0', '74c7e6'], rays(52, 92, 18, (56,)))
    w.add(under((-4, 82), (18, 74), (44, 80), (70, 72), (108, 80)), ['86c74a', '6db442', 'a3d656'], vor(44, 14))
    # dove-like bird, wings raised
    w.add(blob((60, 33), (62, 22), (72, 12), (84, 9), (80, 18), (76, 26), (68, 35)), ['cfdcec', 'dfe8f4'], (X+Y)//10)
    w.add(poly([(40, 40), (24, 36), (27, 42), (21, 45), (29, 47), (27, 52), (43, 47)]), ['dfe8f4', 'f2f6fb'], Y//6)
    w.add(blob((38, 42), (50, 35), (62, 31), (70, 27), (76, 28), (77, 33), (71, 40), (58, 47), (44, 48)), 'ffffff')
    w.add(blob((62, 35), (52, 30), (42, 20), (28, 13), (30, 22), (36, 31), (46, 39), (58, 41)), ['ffffff', 'e6eef8', 'd3e0f0'], (X+Y//2)//9)
    w.add(poly([(76, 28), (84, 31), (76, 34)]), 'f7a823', fine=True); w.dot(ell(72.5, 30.5, 1.1, 1.1), '17121f')
    # lamb
    for x in (29, 35, 46, 52): w.add(blob((x-1.5, 84), (x+2, 84), (x+2, 96), (x-1.5, 96)), '5b4636')
    body = ell(40, 79, 16, 10) | ell(29, 76, 7, 7) | ell(40, 72, 9, 6) | ell(51, 76, 7, 7)
    w.add(body, ['fff8ea', 'f0e4cf', 'ffffff'], vor(130, 5))
    w.add(blob((52, 66), (60, 64), (66, 70), (64, 77), (57, 78), (52, 73)), '6b5240'); w.add(blob((52, 66), (46, 68), (47, 72), (53, 70)), '8a6b52')
    w.dot(ell(59.5, 69.5, 1.5, 1.5), 'fff8ea'); w.dot(ell(60, 69.5, .7, .7), '17121f')
    # tortoise, for "every creature that crawls"
    w.add(ell(75, 93, 3.4, 3.4) | ell(89, 93, 3.4, 3.4), 'c9a04a'); w.add(blob((92, 88), (95, 80), (101, 80), (102, 86), (96, 92)), 'dcb65c')
    w.add(ell(82, 92, 13, 14) & (Y < 93), ['a8612c', 'c47a38', 'b56b30'], (X-69)//9 + 10*((Y+.5) > 86)); w.dot(ell(99, 83.5, 1, 1), '17121f')
    sea = under((-4, 103), (18, 99), (38, 104), (58, 99), (80, 104), (108, 99))
    w.add(sea, ['1d6fae', '2486c2', '185a96', '3aa0cf'], waves(9, 2, 40, 24))
    # great sea creature
    w.add(blob((14, 116), (4, 106), (16, 108), (20, 112), (27, 105), (30, 113), (22, 121)), '3a4f9e')
    wh = blob((18, 118), (34, 111), (54, 107), (74, 110), (84, 120), (82, 131), (68, 137), (48, 136), (30, 128))
    w.add(wh, ['4c63b8', '5a74c8', '4257a6'], X//15)
    w.add(wh & under((24, 126), (44, 128), (62, 126), (86, 124)), ['d5e4f2', 'bcd2e8'], X//10)
    w.add(blob((52, 128), (62, 128), (56, 141), (48, 142)), '3a4f9e'); w.dot(ell(73, 119, 1.6, 1.6), '17121f'); w.dot(ell(72.5, 118.5, .7, .7), 'ffffff')
    for x, y, c in ((92, 113, 'f7a823'), (92, 139, 'f25c54'), (20, 139, 'ffd447')):
        w.add(ell(x, y, 5.5, 3.6) | poly([(x-4, y), (x-9, y-4), (x-9, y+4)]), c); w.dot(ell(x+3, y-.5, .8, .8), '17121f')
    return w
def person(w, cx, top, skin, skin2, hair, long):
    r = 12.5; cy = top + r + 2
    if long: w.add(blob((cx-15, cy-4), (cx, cy-19), (cx+15, cy-4), (cx+17, cy+18), (cx+12, cy+34), (cx-12, cy+34), (cx-17, cy+18)), hair, (X-cx+90)//9)
    w.add(blob((cx-20, cy+42), (cx-18, cy+24), (cx-6, cy+17), (cx+6, cy+17), (cx+18, cy+24), (cx+20, cy+42)), skin2)
    w.add(blob((cx-4.5, cy+8), (cx+4.5, cy+8), (cx+5, cy+20), (cx-5, cy+20)), skin2)
    w.add(ell(cx, cy, 11.5, 13.5), skin, var=.02)
    if long: w.add(blob((cx-13, cy+3), (cx-12, cy-11), (cx, cy-17), (cx+12, cy-11), (cx+13, cy+3), (cx+7, cy-7), (cx-3, cy-9)), hair, (X-cx+90)//9)
    else:
        w.add(blob((cx-12, cy+2), (cx-11, cy+12), (cx, cy+18), (cx+11, cy+12), (cx+12, cy+2), (cx+6, cy+6), (cx-6, cy+6)), hair[0])
        w.add(blob((cx-13, cy), (cx-14, cy-10), (cx-5, cy-17), (cx+7, cy-17), (cx+14, cy-9), (cx+13, cy), (cx+8, cy-7), (cx-6, cy-8)), hair, (X-cx+90)//8)
    for sx in (-1, 1):
        ex = int(cx + sx*4.5); w.dot((X >= ex-1) & (X <= ex) & (Y >= cy-3) & (Y <= cy-1), '2a1a16'); w.dot((X == ex-1) & (Y == int(cy-3)), 'ffffff')
    m = int(cy + (9 if not long else 6)); c = int(cx)
    w.dot(((Y == m) & (abs(X-c) <= 2)) | ((Y == m-1) & (abs(X-c) == 3)), 'a3392f' if long else 'f0c2a0')
def people():
    w = Win((52, 18, 105))
    w.add(arch(), ['ffe27a', 'fbc64a', 'fff0b0', '9fdcee'], rays(52, 12, 26, (34, 62)), pick=lambda c: (c % 1000) + c//1000)
    w.add(ell(52, 12, 13, 13), ['fffdf0', 'fff6c8'], rays(52, 12, 8))
    w.add(under((-4, 96), (24, 88), (52, 94), (80, 88), (108, 96)), ['86c74a', '6db442', 'a3d656'], vor(40, 17))
    person(w, 30, 53, 'b9774a', 'a9683f', ['3a2418', '4a2f1f'], False)
    person(w, 74, 55, 'c98757', 'b97749', ['5a3320', '6b3f26'], True)
    bush = under((-4, 104), (8, 98), (22, 106), (36, 102), (52, 109), (68, 102), (82, 106), (96, 98), (108, 104)); leafy(w, bush, 6, 130)
    for x, y, c in ((12, 116, 'e8372f'), (34, 122, 'ffd447'), (56, 118, 'f08fc0'), (78, 124, 'e8372f'), (94, 114, 'ffd447'), (22, 136, 'f08fc0'), (62, 138, 'ffd447'), (88, 138, 'f08fc0')):
        w.add(ell(x, y, 4, 4), c, fine=True); w.dot(ell(x, y, 1.2, 1.2), 'fff8d8')
    return w
S = [('In the Beginning', light), ('Sky, Sea and Land', land), ('Sun, Moon and Stars', lights), ('Fish, Birds and Animals', creatures), ('Made in God’s Image', people)]
def font(sz):
    import glob
    f = [p for p in glob.glob(REPO+'/node_modules/@fontsource/pixelify-sans/files/*latin-700-normal.woff')] or glob.glob(REPO+'/node_modules/@fontsource/pixelify-sans/files/*latin-*.woff')
    return ImageFont.truetype(sorted(f, key=len)[0], sz)
def big(fn, title, k, **o):
    im = card(fn(), **o).resize((CW*k, CH*k), Image.NEAREST); d = ImageDraw.Draw(im); sz = int(12*k)
    while d.textlength(title, font(sz)) > (CW-24)*k: sz -= 1
    d.text((CW*k/2, (CH-FOOT/2+1)*k), title, font=font(sz), fill='#4a2c12', anchor='mm'); return im
k = 5; g = 24; ims = [big(f, t, k) for t, f in S]
for (t, f), im, i in zip(S, ims, range(1, 6)): im.save(f'{OUT}/card-gen-00{i}.png')
sheet = Image.new('RGB', (5*CW*k + 6*g, CH*k + 2*g), '#15121d')
for i, im in enumerate(ims): sheet.paste(im, (g + i*(CW*k+g), g))
sheet.save(f'{OUT}/first-five.png')
# states and phone size
k = 2; wall = Image.new('RGB', (1284, 390), '#15121d'); d = ImageDraw.Draw(wall)
for i, (t, f) in enumerate(S):
    o = {'gold': i in (0, 2)} if i < 4 else {'lit': .3}
    im = big(f, t if i < 4 else '???', 2, **o); wall.paste(im, (8 + i*254, 8))
wall.save(f'{OUT}/wall.png')
