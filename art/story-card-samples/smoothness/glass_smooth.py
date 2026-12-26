import math, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
S = int(os.environ.get('PX', 8)); W0, H0 = 104, 150; GW, GH = W0*S, H0*S; SPRING, RISE = 64, 62
_y, _x = np.mgrid[0:GH, 0:GW].astype(np.float32); X = (_x+.5)/S-.5; Y = (_y+.5)/S-.5
def hexc(s): return np.array([int(s[i:i+2], 16) for i in (0, 2, 4)], float)
def arch(inset=0., yy=None, xx=None):
    x, y = (X if xx is None else xx)+.5, (Y if yy is None else yy)+.5
    r = ((W0/2)**2+RISE**2)/W0
    top = (np.hypot(x-r, y-SPRING) <= r-inset) & (np.hypot(x-(W0-r), y-SPRING) <= r-inset)
    return np.where(y < SPRING, top, (x >= inset) & (x <= W0-inset)) & (y <= H0-inset) & (y > min(0, inset))
def poly(pts):
    im = Image.new('L', (GW, GH)); ImageDraw.Draw(im).polygon([(x*S, y*S) for x, y in pts], fill=255); return np.array(im) > 127
def smooth(pts, closed=True, k=24):
    n, out = len(pts), []
    at = lambda j: np.array(pts[j % n] if closed else pts[min(max(j, 0), n-1)], float)
    for i in range(n if closed else n-1):
        a, b, c, d = at(i-1), at(i), at(i+1), at(i+2)
        for s in range(k):
            t = s/k; out.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return out if closed else out+[tuple(pts[-1])]
def blob(*p): return poly(smooth(list(p)))
def under(*p): return poly(smooth(list(p), False)+[(W0+5, H0+5), (-5, H0+5)])
def ell(cx, cy, rx, ry): return ((X+.5-cx)/rx)**2+((Y+.5-cy)/ry)**2 <= 1
def star(cx, cy, r, points=4, inner=.42):
    n = points*2; ln = lambda i: r if i % 2 == 0 else r*inner; a = lambda i: i*2*math.pi/n-math.pi/2
    return poly([(cx+ln(i)*math.cos(a(i)), cy+ln(i)*math.sin(a(i))) for i in range(n)])
def shards(n, seed):
    p = np.random.default_rng(seed).uniform((-4, -4), (W0+4, H0+4), (n, 2)); best = np.full((GH, GW), 1e9, np.float32); w = np.zeros((GH, GW), int)
    for i, (a, b) in enumerate(p):
        d = (X-np.float32(a))**2+(Y-np.float32(b))**2; m = d < best; best[m] = d[m]; w[m] = i
    return w
def rays(cx, cy, n, rings=(), off=0.):
    a = ((np.arctan2(Y+.5-cy, X+.5-cx)/(2*math.pi)+off) % 1*n).astype(int); return a+1000*np.digitize(np.hypot(X+.5-cx, Y+.5-cy), rings)
def waves(h, amp, per, cut, ph=0.):
    b = np.floor((Y+amp*np.sin(X/per*2*math.pi+ph))/h).astype(int); return b*100+((X+b*cut*.45)//cut).astype(int)
def bricks(h, w, tilt=0.):
    b = np.floor((Y+tilt*X)/h).astype(int); return b*50+np.floor((X+b*w*.43)/w).astype(int)
def noise(scale, seed, sx=1.):
    r = np.random.default_rng(seed).normal(size=(GH, GW)); n = nd.gaussian_filter(r, (scale, scale*sx)); return n/n.std()
class Win:
    def __init__(s, light):
        s.light = light; s.id = np.zeros((GH, GW), int); s.grp = np.zeros((GH, GW), int); s.fine = np.zeros((GH, GW), bool)
        s.rgb = np.zeros((GH, GW, 3)); s.ink = []; s.n = s.g = 1; s.rng = np.random.default_rng(7)
    def add(s, m, cols, cut=None, var=.10, fine=False, pick=None):
        cols = [cols] if isinstance(cols, str) else cols; cut = np.zeros((GH, GW), int) if cut is None else np.asarray(cut).astype(int)
        for c in np.unique(cut[m]):
            mm = m & (cut == c); i = pick(int(c)) % len(cols) if pick else s.rng.integers(len(cols))
            s.rgb[mm] = hexc(cols[i])*(1+s.rng.uniform(-var, var)); s.id[mm] = s.n; s.n += 1
        s.grp[m] = s.g; s.g += 1; s.fine[m] = fine
    def dot(s, m, col): s.ink.append((m, hexc(col)))
    def dist(s, a, only=None):
        e = np.zeros((GH, GW), bool); e[:, :-1] |= a[:, :-1] != a[:, 1:]; e[:-1] |= a[:-1] != a[1:]
        if only is not None: e &= only
        return nd.distance_transform_edt(~e)/S
    def lead(s, thick, thin):
        """How far inside the lead a point is: >0 in the lead, in window units."""
        return np.maximum(thin/2-s.dist(s.id), thick/2-s.dist(s.grp, ~s.fine))
    def inks(s, img):
        for m, c in s.ink:
            a = (nd.gaussian_filter(m.astype(float), 1.0) if S >= 8 else m.astype(float))[..., None]; img[:] = img*(1-a)+c*a
    def glow(s, lo, hi):
        lx, ly, R = s.light; return np.clip(hi-np.hypot(X-lx, Y-ly)/R*(hi-lo), lo, hi)[..., None]
    def pane_grad(s):
        """-1..1 across each pane, in its own direction."""
        i = s.id.ravel(); c = np.maximum(np.bincount(i), 1); mx = np.bincount(i, X.ravel())/c; my = np.bincount(i, Y.ravel())/c
        a = np.random.default_rng(4).uniform(0, 6.28, len(c)); v = (X-mx[s.id])*np.cos(a)[s.id]+(Y-my[s.id])*np.sin(a)[s.id]
        return np.clip(v/np.sqrt(c*1.0)[s.id]*S*1.4, -1, 1)
aa = lambda d: (np.clip(d*S+.5, 0, 1) if S >= 8 else (d > 0).astype(float))[..., None]
def clean(w):
    img = np.clip(w.rgb*1.04, 0, 255)*w.glow(.74, 1.12); img += (w.pane_grad()*9)[..., None]
    k = aa(w.lead(2.1, .95)); img = img*(1-k)+hexc('1b1730')*k; w.inks(img); return img
def soft(w):
    L = np.maximum(w.lead(1.5, .5), -3); L = nd.gaussian_filter(L, 4)                      # rounds every corner
    base = np.stack([nd.gaussian_filter(w.rgb[..., c], 7) for c in range(3)], -1)
    img = np.clip(base*1.06+8, 0, 255)*w.glow(.80, 1.14); img += (w.pane_grad()*13)[..., None]
    k = np.clip(L*S/3+.55, 0, 1)[..., None]; img = img*(1-k*.9)+(base*.12+hexc('2d2450')*.8)*k*.9
    lum = np.clip(img-170, 0, None); w.inks(img); return img+np.stack([nd.gaussian_filter(lum[..., c], 20) for c in range(3)], -1)*.45
def real(w):
    n1, n2, n3 = noise(26, 1), noise(5, 2, 4), noise(1.6, 3)
    t = 1+.10*n1+.055*n2+.02*n3+.13*w.pane_grad(); gl = w.glow(.55, 1.42); base = np.clip(w.rgb, 0, 255)
    img = 255*(base/255)**1.18*t[..., None]*gl
    L = w.lead(2.6, 1.05); near = nd.gaussian_filter((L > 0).astype(float), 9)[..., None]; img *= 1-.42*near          # grime by the lead
    img += np.clip(n2-1.7, 0, 1)[..., None]*34*gl                                                                  # bright streaks
    lum = np.clip(img-150, 0, None); bloom = np.stack([nd.gaussian_filter(lum[..., c], 22) for c in range(3)], -1)
    h = np.clip(L, 0, .7); h = nd.gaussian_filter(np.sqrt(h), 1.2); gy, gx = np.gradient(h); sh = np.clip((-gx-gy)*7, -1, 1)
    metal = (hexc('34323c')*(1+.10*n3[..., None])+sh[..., None]*62); k = aa(L); img = img*(1-k)+metal*k
    w.inks(img); return img+bloom*.85
def story(w):
    n1, n2, n3 = noise(34, 11), noise(9, 12), noise(1.3, 13)
    wob = lambda a: nd.map_coordinates(a, [_y+3.2*noise(22, 21), _x+3.2*noise(22, 22)], order=0, mode='nearest')
    s = Win(w.light); s.id, s.grp, s.fine = wob(w.id), wob(w.grp), wob(w.fine); rgb = np.stack([wob(w.rgb[..., c]) for c in range(3)], -1)
    g = rgb.mean(2, keepdims=True); base = np.clip(rgb*.90+g*.10, 0, 255)*.86+hexc('fff1d0')*.14
    t = 1+.055*n1+.06*n2+.16*s.pane_grad(); img = base*t[..., None]*s.glow(.80, 1.14)
    d = s.dist(s.id); img *= (1-.20*np.exp(-d/1.3))[..., None]                                                      # paint pools at the edges
    L = s.lead(1.5, .55)+.12*n2/2; k = aa(L)*.92; img = img*(1-k)+(base*.16+hexc('3b2038')*.75)*k
    w.inks(img); return img*(1+.028*n3[..., None])
def framed(w, style, pad=7):
    o = ~arch(); w.id[o] = 0; w.grp[o] = 0; w.fine[o] = False
    img = np.clip({'soft': soft, 'clean': clean, 'real': real, 'story': story}[style](w), 0, 255); P = pad*S; hh, ww = GH+2*P, GW+2*P
    out = np.zeros((hh, ww, 4)); yy, xx = np.mgrid[0:hh, 0:ww]; u, v = (xx+.5)/S-.5-pad, (yy+.5)/S-.5-pad
    ins = arch(0, v, u); d = nd.distance_transform_edt(~ins)/S; a = np.clip((6-d)*S, 0, 1) if S >= 8 else (d < 6).astype(float)
    gy, gx = np.gradient(nd.gaussian_filter(d, 5)); lit = (-(gx+gy)*S)[..., None]
    if style in ('clean', 'soft'): c = np.where((d < 1.2)[..., None], hexc('1b1730'), np.where((d < 3.6)[..., None], hexc('8f8ba6'), hexc('c3c0d4')))
    elif style == 'real':
        r = np.random.default_rng(9); n = nd.gaussian_filter(r.normal(size=(hh, ww)), 2); n /= n.std(); prof = np.cos(np.clip(d, 0, 6)/6*2*math.pi*1.0)[..., None]
        c = hexc('8d8894')*(1+.05*n[..., None])+lit*prof*-34; c = np.where((d < .9)[..., None], hexc('24222a'), c)
    else:
        r = np.random.default_rng(9); n = nd.gaussian_filter(r.normal(size=(hh, ww)), 7); n /= n.std()
        c = hexc('d9b56a')*(1+.07*n[..., None]); c = np.where(((d < 1) | (d > 5.3) | (abs(d-3.4) < .3))[..., None], hexc('6b4426'), c)
    out[..., :3] = c; out[..., 3] = a*255; sub = out[P:P+GH, P:P+GW]; k = ins[P:P+GH, P:P+GW]; sub[k, :3] = img[k]
    return Image.fromarray(np.clip(out, 0, 255).astype('uint8'), 'RGBA')
