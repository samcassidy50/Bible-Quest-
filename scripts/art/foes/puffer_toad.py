"""
Puffer Toad (pride): a fat toad in a crooked crown of folded paper, nose in the air, that swells
itself up. It belly-flops on the hero, or (`heavy`) holds a giant breath for a turn and lets it all
out in one croak of wind, and when beaten it lets go like a balloon and ends up small
and sheepish. Painted by paint_foes.py (`puffer-toad`); AI-drafted, needs human review.

`puff` is the one number that matters: 0 is an ordinary fat toad, 1 is nearly a ball. Everything
hangs on the body: `At` places points given in body or head coordinates (left is -x, up is -y).
"""

from __future__ import annotations

import math

from PIL import Image

from foe_engine import GY, Canvas, Surf, curve, fine, flash, hexc, lerp, poly, polyline, ramp, tube
from paint_foes import FRAMES, SMOKE, SMOKE_EDGE, ground_dust, spark

SKIN = ramp('39451c', '56682a', '7a8f38', 'a3b550', 'ccd67c')
FAR = ramp('2c3617', '3f4d20', '56682a', '6b7e32', '7a8f38')  # the limbs on the far side
BELLY = ramp('a8794a', 'd0a468', 'ecca8e', 'f8e4b4', 'fff4d6')
THROAT = ramp('a8503c', 'd4785a', 'f0a07c', 'fac4a0', 'ffe2c8')
WART = (hexc('4a5a24'), hexc('dce694'))
EDGE = hexc('1e2410')
EYE = ramp('d88a1a', 'ffd23c', 'fff2a8')
PUPIL = hexc('1a1410')
MAW = ramp('5a1626', '8e2a3a')
TONGUE = ramp('d85a6a', 'f28c92')
PAPER = ramp('8d93a8', 'b9bdca', 'dcdde2', 'f4f2ec', 'ffffff')
PAPER_EDGE = hexc('4a4c60')
CRAYON = hexc('d8503c')

Pt = tuple[float, float]


class At:
    """A place to hang parts: a centre, a turn (positive tips the nose down) and a scale."""

    def __init__(self, x: float, y: float, ang: float = 0.0, k: float = 1.0) -> None:
        self.x, self.y, self.ang, self.k = x, y, ang, k
        self.c, self.s = math.cos(ang), math.sin(ang)

    def __call__(self, u: float, v: float) -> Pt:
        u, v = u * self.k, v * self.k
        return (self.x + u * self.c + v * self.s, self.y - u * self.s + v * self.c)

    def sub(self, u: float, v: float, ang: float = 0.0) -> 'At':
        x, y = self(u, v)
        return At(x, y, self.ang + ang, self.k)

    def back(self, x: float, y: float) -> Pt:
        """Cell point -> this place's own coordinates."""
        dx, dy = x - self.x, y - self.y
        return ((dx * self.c - dy * self.s) / self.k, (dx * self.s + dy * self.c) / self.k)


def egg(at: At, u: float, v: float, rx: float, ry: float) -> Surf:
    """An ellipse that turns with `at`, lit like a ball."""
    cx, cy = at(u, v)
    rx, ry = rx * at.k, ry * at.k
    r = max(rx, ry)
    out: Surf = {}
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            a, b = (dx * at.c - dy * at.s) / rx, (dx * at.s + dy * at.c) / ry
            q = a * a + b * b
            if q > 1:
                continue
            nz = math.sqrt(1 - q)
            out[(x, y)] = (min(rx, ry) * nz, a * at.c + b * at.s, -a * at.s + b * at.c, nz, 0.0, 0.0)
    return out


def paint_crown(c: Canvas, at: At, flop: float = 0.0, small: float = 1.0) -> None:
    """
    A crown folded from one sheet of paper: a turned-up brim, three points creased down the middle,
    crayon scribbles for jewels. `at` is the middle of the brim's lower edge; `flop` bends the front point over.
    """
    w, h = 14.0 * small, 15.5 * small
    # The far side of the ring shows between the points.
    back = [at(-w + 2, -5), at(-w * 0.55, -h * 0.72), at(-w * 0.1, -6), at(w * 0.4, -h * 0.75), at(w - 2, -5)]
    c.put(poly(back), PAPER[0], PAPER_EDGE)
    step = 2 * w / 3
    for i in range(3):
        a = -w + step * i
        lean = (a + step / 2) * 0.16  # the points spread outward
        tip = (a + step / 2 + lean, -h - (1.5 if i == 1 else 0))
        left, right, mid = (a, -4), (a + step, -4), (a + step / 2, -4)
        if i == 0 and flop > 0:
            # The front point has gone soft and folds forward.
            knee = (a + step / 2 + lean * 0.6, -h * 0.66)
            c.put(poly([at(*left), at(knee[0] - 2.2, knee[1]), at(knee[0] + 2.2, knee[1]), at(*right)]), PAPER[3], PAPER_EDGE)
            c.put(poly([at(knee[0] - 2.4, knee[1] - 0.5), at(knee[0] + 2.6, knee[1] - 0.5), at(knee[0] - 4.5 * flop, knee[1] + 5 * flop)]), PAPER[1], PAPER_EDGE)
            continue
        tl, tr = (tip[0] - 1.1, tip[1]), (tip[0] + 1.1, tip[1])  # blunt tips: paper, not metal
        c.put(poly([at(*left), at(left[0], -7), at(*tl), at(*tip), at(*mid)]), PAPER[4], PAPER_EDGE)
        c.put(poly([at(*mid), at(*tip), at(*tr), at(right[0], -7), at(*right)]), PAPER[2], PAPER_EDGE)
        c.put(polyline([at(*tip), at(*mid)]), PAPER[1], PAPER_EDGE)
    # The brim, folded up over the points; it sags a little in the middle like paper does.
    brim = [at(-w - 1, -5.5), at(0, -4.5), at(w + 1, -5.5), at(w, 0), at(0, 1.4), at(-w, 0)]
    c.put(poly(brim), PAPER[3], PAPER_EDGE)
    c.put(polyline([at(-w, 0), at(0, 1), at(w, 0)]), PAPER[1], PAPER_EDGE)
    c.put(polyline([at(-w - 0.6, -5.5), at(0, -4.7), at(w + 0.6, -5.5)]), PAPER[0], PAPER_EDGE)
    if small > 0.7:
        for u in (-9, 0, 9):  # crayon dots where a real crown has jewels
            x, y = at(u, -2.4)
            c.put([(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)], CRAYON, PAPER_EDGE)


def paint_eye(c: Canvas, at: At, r: float, mode: str, look: Pt, far: bool = False) -> None:
    """One bulging toad eye on its own bump. Modes: haughty (half shut), wide, shut, sheepish, tired."""
    tones = FAR if far else SKIN
    c.solid(egg(at, 0, 0, r + 2, r + 1.6), tones, EDGE, lift=0.06)
    x, y = at(-0.8, 0.2)
    rr = r * at.k
    if mode == 'shut':
        pts = curve([(x - rr, y - 1), (x, y + 1.6), (x + rr, y - 1)])
        c.put(pts + [(p[0], p[1] + 1) for p in pts], EDGE)
        return
    ball_ = fine(egg(at, -0.8, 0.2, r, r))
    c.put(ball_, EYE[1], EDGE)
    c.put([p for p in ball_ if p[1] > y + rr * 0.45], EYE[0])
    # A toad's pupil: a slot lying on its side.
    pw, ph = (1.5, 1.5) if mode == 'wide' else (rr * 0.5, max(1.2, rr * 0.4))
    px, py = x + look[0] * rr * 0.45, y + look[1] * rr * 0.45
    c.put(fine(p for p in egg(At(px, py), 0, 0, pw + 0.4, ph + 0.4) if p in ball_), PUPIL)
    # The lid: heavy and level for scorn, sloping outward for a sheepish look, just a rim when wide.
    drop = {'haughty': -0.3 if far else 0.0, 'sheepish': -0.35, 'tired': 0.05, 'wide': -0.95}.get(mode, 0.0)
    slope = {'haughty': 0.12, 'sheepish': -0.5 if far else 0.5, 'tired': -0.35 if far else 0.35}.get(mode, 0.0)
    lid = [p for p in ball_ if p[1] + 0.5 < y + rr * drop + (p[0] - x) * slope]
    c.put(fine(lid), tones[3], EDGE)
    c.put(fine(p for p in lid if (p[0], p[1] + 1) in ball_ and (p[0], p[1] + 1) not in lid), EDGE)


def leg(c: Canvas, pts: list[tuple[float, float, float]], foot: At, tones: list, toes: float = 1.0) -> None:
    """A stubby leg and a flat webbed foot pointing left."""
    c.solid(tube(pts, smooth=4), tones, EDGE)
    f = foot
    web = [f(5, -3), f(-3, -3.4), f(-9 * toes, 0.2), f(-7 * toes, 1.6), f(5, 1.6)]
    c.put(poly(web), tones[3], EDGE)
    for u in (-9 * toes, -5 * toes, -1 * toes):  # round toe ends
        c.put(fine(egg(f, u, 0.2, 2.1, 1.6)), tones[3], EDGE)
    c.put(polyline([f(-6.8 * toes, 0.8), f(-4, -1.4)]), tones[1])
    c.put(polyline([f(-2.8 * toes, 0.8), f(-1, -1.4)]), tones[1])


def paddle(c: Canvas, pts: list[tuple[float, float, float]], tones: list, k: float, spread: float = 0.55) -> None:
    """A leg flung out in the air, ending in an open webbed foot."""
    c.solid(tube(pts, smooth=4), tones, EDGE)
    (x0, y0, _), (x1, y1, _) = pts[-2], pts[-1]
    a = math.atan2(y1 - y0, x1 - x0)
    tips = [(x1 + math.cos(a + d * spread) * 8 * k, y1 + math.sin(a + d * spread) * 8 * k) for d in (-1, 0, 1)]
    mids = [(x1 + math.cos(a + d * spread) * 5.5 * k, y1 + math.sin(a + d * spread) * 5.5 * k) for d in (-0.5, 0.5)]
    side = (-math.sin(a) * 2.4 * k, math.cos(a) * 2.4 * k)
    c.put(poly([(x1 - side[0], y1 - side[1]), tips[0], mids[0], tips[1], mids[1], tips[2], (x1 + side[0], y1 + side[1])]), tones[1], EDGE)
    for tx, ty in tips:
        c.solid(tube([(x1, y1, 1.6 * k), (tx, ty, 1.9 * k)], smooth=0), tones, EDGE, lift=0.12, seam=False)


def paint_toad(
    c: Canvas,
    x: float = 68.0,
    base: float = GY - 1,
    puff: float = 0.0,
    k: float = 1.0,
    ang: float = 0.0,
    nose: float = 0.38,
    sx: float = 1.0,
    sy: float = 1.0,
    throat: float = 0.0,
    eye: str = 'haughty',
    look: Pt = (-0.7, 0.75),
    gape: float = 0.0,
    pout: float = 0.0,
    legs: str = 'sit',
    arms: tuple[float, float, float] = (1.0, -0.6, 0.4),
    crown: tuple[float, float, float] | None = (0.0, 0.0, 0.0),
    flop: float = 0.6,
    grump: bool = False,
    cheek: float = 0.0,
    croak: float = 0.0,
    pant: bool = False,
) -> At:
    """
    `puff` swells the body, `throat` the sac under the chin, `sx`/`sy` stretch and squash, `nose`
    lifts the snout, `ang` tips the whole toad (positive: onto its belly), `gape` opens the mouth,
    `pout` purses it round (blowing), `legs` is sit or splay (flung out: `arms` is how far
    the near arm, far arm and hind leg point down, -1..1),
    `crown` is a push from its place (x, y, turn) or None. `cheek` blows out the cheek with held
    breath, `croak` opens the mouth into a big round hole facing left, `pant` hangs the tongue out.
    Returns where the mouth is.
    """
    rx = (27 + 15 * puff) * sx
    ry = (21 + 20 * puff) * sy
    reach = ry if legs == 'sit' else math.hypot(rx * math.sin(ang), ry * math.cos(ang))
    B = At(x, base - reach * k, ang, k)
    hu, hv = -rx * 0.5 - 2 + 4 * puff, -ry * 0.78 - 3 + 2 * puff
    H = B.sub(hu, hv, -nose)
    hs = 1 + 0.12 * puff
    ground = At(x, base, 0.0, k)

    # ── Far side: feet, then the far eye.
    if legs == 'sit':
        a = B(-rx * 0.62, ry * 0.45)
        f = ground.sub(-rx * 0.62 - 9, -1.5)
        leg(c, [(a[0], a[1], 4.5 * k), (f.x + 3 * k, f.y - 3 * k, 3.2 * k)], f, FAR, 0.8)
    else:
        a, t = B(-rx * 0.6, ry * 0.2), arms[1]
        paddle(c, [(a[0], a[1], 4 * k), (a[0] - 6 * k, a[1] + t * 4 * k, 3.4 * k), (a[0] - 15 * k, a[1] + t * 11 * k, 2.6 * k)], FAR, k * 0.9)
    big = 1.3 if eye == 'sheepish' else 1.0
    paint_eye(c, H.sub(-8 * hs, -11.8 * hs), 4.2 * big, eye, look, far=True)

    # ── Body: warty olive back, pale belly at the front and underneath.
    def hide(px: int, py: int, tone: int, s: float, u: float):
        a, b = B.back(px + 0.5, py + 0.5)
        a, b = a / rx, b / ry
        if ((a + 0.42) / 0.86) ** 2 + ((b - 0.42) / 0.8) ** 2 < 1:
            # Faint creases across the belly, stretched smooth as it fills.
            if puff < 0.6 and b > 0.3 and abs((b - 0.3) * 4 % 1.0) < 0.14 and a > -0.85:
                return BELLY[max(0, tone - 1)]
            return BELLY[tone]
        return None

    body = c.solid(egg(B, 0, 0, rx, ry), SKIN, EDGE, pick=hide, lift=0.05)
    for u, v, r in ((0.18, -0.68, 2.6), (0.5, -0.5, 3.0), (0.72, -0.16, 2.2), (0.42, -0.14, 2.0), (0.88, 0.06, 1.7)):
        wx, wy = B(u * rx, v * ry)
        spot = fine(p for p in egg(At(wx, wy), 0, 0, r * k * hs, r * 0.85 * k * hs) if p in body)
        c.put(spot, WART[0], EDGE)
        c.put(fine(p for p in egg(At(wx - 0.6, wy - 0.7), 0, 0, (r - 0.9) * k * hs, (r * 0.85 - 0.8) * k * hs) if p in body), SKIN[3], EDGE)
        c.put([(wx - 1, wy - 1)], WART[1], EDGE, only=body)

    # ── The throat sac, swelling out under the chin.
    tr = 9.5 + 6.5 * throat + 5 * puff
    c.solid(egg(H, -5 * hs, 8 + tr * 0.32, tr * 1.12, tr * 0.86), THROAT, EDGE, lift=0.08)

    # ── Head: a wide flat wedge, snout up.
    skull = egg(H, 0, 0, 20 * hs, 11.5 * hs)
    head_px = c.solid(skull, SKIN, EDGE, lift=0.08, seam=SKIN[1])
    for u, v in ((-15.5, -4.8), (-18, -2.5)):
        c.put([H(u * hs, v * hs)], EDGE)
    # Mouth.
    lip = [(-18.6, 1.6), (-11, 5.2), (0, 6.2), (9, 4.6), (12.5, 0.8)]
    if croak > 0:
        # A great round hole at the end of the snout, lips stretched into a ring round it.
        m = H.sub((-14 - 3 * croak) * hs, 3.5 * hs)
        c.solid(egg(m, 0, 0, (7 + 5 * croak) * hs, (7 + 10 * croak) * hs), SKIN, EDGE, lift=0.14)
        maw = egg(m, -2.2 * hs, 0.3, (4 + 4.4 * croak) * hs, (4.5 + 8.6 * croak) * hs)
        c.put(fine(maw), MAW[0], EDGE)
        c.put(fine(p for p in egg(m, 1.5 * hs, 0.3, (4 + 4.4 * croak) * hs, (4.5 + 8.6 * croak) * hs) if p in maw), MAW[1], EDGE)
        c.put(fine(p for p in egg(m, 0, (4 + 8 * croak) * hs, 6 * croak * hs, 5 * croak * hs) if p in maw), TONGUE[0], EDGE)
        c.put(fine(p for p in egg(m, -1.5 * hs, (3.4 + 7 * croak) * hs, 3 * croak * hs, 2 * croak * hs) if p in maw), TONGUE[1], EDGE)
        c.put(fine(p for p in maw if any(q not in maw for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)))), EDGE)
    elif pout > 0:
        m = H.sub(-19.5 * hs, 3.4 * hs)
        c.solid(egg(m, 0, 0, 4.4, 4.0), SKIN, EDGE, lift=0.15)
        c.put(fine(egg(m, -1.2, 0, 1.2 + pout, 1.4 + pout)), MAW[0], EDGE)
    elif gape > 0:
        low = [(12 - 2 * gape, 3), (6, 6 + 10 * gape), (-6, 7 + 12 * gape), (-15, 4 + 9 * gape)]
        rim = [(u * hs, v * hs) for u, v in [(-19, 0.5), (-11, 1.5), (0, 1.8), (9, 1.0), (13, -0.5)] + low]
        jaw = [(u + (1.6 if u > 0 else -1.6), v + 2.6) for u, v in rim[5:]]
        c.put(poly([H(*q) for q in rim[:1] + rim[4:5] + jaw]), SKIN[2], EDGE)
        maw = poly([H(*q) for q in rim])
        c.put(maw, MAW[0], EDGE)
        tongue = egg(H, -4 * hs, (5 + 9 * gape) * hs, 8 * hs, 4.5 * gape * hs)
        c.put(fine(p for p in tongue if p in maw), TONGUE[0], EDGE)
        c.put(fine(p for p in egg(H, -6 * hs, (4 + 9 * gape) * hs, 4 * hs, 2 * gape * hs) if p in maw), TONGUE[1], EDGE)
        c.put(polyline([H(*q) for q in rim[:5]]), EDGE)
        if pant:
            tx, ty = H(-11 * hs, 5 * hs)
            c.solid(tube([(tx + 3, ty - 1, 3.2), (tx, ty + 4, 3.4), (tx - 1, ty + 9, 3.0)]), [TONGUE[0], TONGUE[1]], MAW[0], bands=(0.45,), seam=MAW[1])
            c.put(polyline([(tx + 1, ty + 2), (tx - 1, ty + 8)]), TONGUE[0])
    else:
        if eye == 'sheepish':
            lip = [(-18.6, 1.5), (-14, 4.6), (-8, 3.2), (-2, 5.4), (4, 3.0)]
        elif grump:
            lip = [(-18.6, 4.6), (-11, 2.4), (0, 3.4), (8, 2.6), (12, 5.6)]
        c.put([p for p in curve([H(u * hs, v * hs) for u, v in lip])], EDGE)
        c.put([(p[0], p[1] + 1) for p in curve([H(u * hs, v * hs) for u, v in lip[1:4]])], SKIN[1], EDGE, only=head_px)

    if cheek > 0:
        # Held breath: the cheek stands out like a ball, with a smug, pinched smile pressed into it.
        c.solid(egg(H, 1.5 * hs, 4.5 * hs, (7 + 5 * cheek) * hs, (5.5 + 4.5 * cheek) * hs), SKIN, EDGE, lift=0.16, seam=SKIN[1])
        smirk = curve([H(u * hs, v * hs) for u, v in ((-18.6, 1.8), (-13, 4.8), (-7, 5.6), (-2.5, 3.6), (-1.2, 0.2))])
        c.put(smirk, EDGE)
        c.put([(p[0], p[1] + 1) for p in smirk[2:-5]], SKIN[1])

    # ── The paper crown, pushed back and crooked, then the near eye in front of it.
    if crown is not None:
        cx, cy = H((9.5 + crown[0]) * hs, (-12.5 + crown[1]) * hs)
        paint_crown(c, At(cx, cy, ang - 0.3 + crown[2], k * (1 + 0.1 * puff)), flop)
    paint_eye(c, H.sub(1.5 * hs, -9.5 * hs), 5.4 * big, eye, look)

    # ── Near side: the folded hind leg and the little front leg.
    if legs == 'sit':
        q = At(ground.x + rx * 0.68 * k, ground.y - 11 * k, 0.0, k)
        haunch = egg(q, 0, 0, 12.5, 10.5)
        f = ground.sub(rx * 0.42, -1)
        leg(c, [(q.x, q.y + 4 * k, 4 * k), (f.x + 2 * k, f.y - 3 * k, 3 * k)], f, SKIN, 1.15)
        c.solid(haunch, SKIN, EDGE, lift=0.05)
        c.put([(q.x + 3 * k, q.y - 4 * k), (q.x + 4 * k, q.y - 4 * k), (q.x - 3 * k, q.y - 1 * k)], WART[0])
        a = B(-rx * 0.34, ry * (0.4 + 0.5 * max(0.0, puff - 1.05)))
        f = ground.sub(-rx * 0.34 - 7, -1)
        leg(c, [(a[0], a[1], 5 * k), (lerp(a[0], f.x, 0.4) + 3 * k, lerp(a[1], f.y, 0.5), 4.2 * k), (f.x + 2 * k, f.y - 3 * k, 3.4 * k)], f, SKIN)
    else:
        a, t = B(rx * 0.72, ry * 0.4), arms[2]
        paddle(c, [(a[0], a[1], 7 * k), (a[0] + 9 * k, a[1] + t * 5 * k, 4.8 * k), (a[0] + 15 * k, a[1] + t * 13 * k, 3 * k)], SKIN, k * 1.1)
        a, t = B(-rx * 0.32, ry * 0.42), arms[0]
        paddle(c, [(a[0], a[1], 4.8 * k), (a[0] - 6 * k, a[1] + t * 6 * k, 4 * k), (a[0] - 14 * k, a[1] + t * 14 * k, 3 * k)], SKIN, k)
    return H.sub((-21 - 3 * croak) * hs, 3 * hs)


def air(c: Canvas, x: float, y: float, dx: float, dy: float, n: int = 4, size: float = 3.4) -> None:
    """Air rushing out: puffs that shrink along (dx, dy)."""
    for i in reversed(range(n)):
        t = (i + 1) / n
        r = size * (1.1 - 0.7 * t)
        wob = math.sin(i * 2.2) * 2
        c.solid(egg(At(x + dx * t - dy * 0.05 * wob, y + dy * t + wob), 0, 0, r, r), SMOKE, SMOKE_EDGE, bands=(0.1, 0.35, 0.7), seam=False)


def flop_burst(c: Canvas) -> None:
    """The belly hitting the ground: dust thrown out both ways and a few sparks at the front."""
    for sx, x0 in ((-1, 21), (1, 106)):
        for d, up, r in ((10, 5, 4.6), (3, 6, 5.4), (15, 12, 3.2), (6, 15, 2.6)):
            c.solid(egg(At(x0 + sx * d, GY - up), 0, 0, r, r), SMOKE, SMOKE_EDGE, bands=(0.1, 0.35, 0.7), seam=False)
    for x, y, big in ((10, GY - 28, True), (18, GY - 40, True), (6, GY - 40, False), (118, GY - 26, True)):
        spark(c, x, y, big=big)


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        # One long proud breath: throat first, then the belly; the nose rises as it fills.
        a = 0.5 - 0.5 * math.cos(f / n * math.tau)
        t = 0.5 - 0.5 * math.cos((f + 1) / n * math.tau)
        paint_toad(c, puff=0.02 + 0.4 * a, throat=0.1 + 0.9 * t, nose=0.4 + 0.14 * t, crown=(0, 0, 0.08 * math.sin(f / n * math.tau)))
    elif state == 'attack':
        # Gulp air, swell, swell HUGE and rock back; leap; belly-FLOP; bounce; land; gather itself.
        frames = (
            dict(x=70, puff=0.2, throat=0.2, nose=0.15, sy=0.86, sx=1.07, eye='shut', pout=0.8),
            dict(x=72, puff=0.62, throat=0.8, nose=0.4, eye='wide', pout=0.5),
            dict(x=74, puff=1.05, throat=1.0, nose=0.5, ang=-0.12, eye='wide', look=(-0.6, 0.2)),
            dict(x=62, base=GY - 21, puff=0.92, throat=0.4, nose=0.05, ang=0.32, sx=1.04, sy=0.84, eye='wide', look=(-0.6, 0.7), gape=0.9, legs='splay', arms=(0.5, -0.7, -0.3)),
            dict(x=61, puff=0.75, throat=0.1, nose=0.12, sx=1.16, sy=0.52, eye='shut', gape=0.7, legs='splay', arms=(-0.1, -0.9, -0.1), crown=(0, -1.5, -0.15)),
            dict(x=65, base=GY - 11, puff=0.5, throat=0.6, nose=0.3, ang=-0.12, sx=0.92, sy=1.08, eye='wide', legs='splay', arms=(0.8, 0.5, 0.9), crown=(0, -2, 0.2)),
            dict(x=69, puff=0.36, throat=0.2, nose=0.2, sx=1.1, sy=0.8, eye='shut'),
            dict(x=68, puff=0.14, throat=0.25, nose=0.36),
        )
        paint_toad(c, **frames[f])
        if f == 4:
            flop_burst(c)
        if f == 5:
            ground_dust(c, 63, 50)
    elif state == 'hurt':
        m = paint_toad(c, x=(74, 76, 72, 69)[f], puff=(0.35, 0.22, 0.12, 0.05)[f], sx=(0.92, 1.06, 1.02, 1)[f], sy=(1.06, 0.88, 0.96, 1)[f], ang=(-0.18, -0.14, -0.06, 0)[f],
                       nose=(0.3, 0.2, 0.2, 0.3)[f], eye='shut', gape=(0.6, 0.35, 0, 0)[f], grump=True, crown=((3, -2, -0.35), (4, -1, -0.45), (2, 0, -0.25), (0, 0, -0.08))[f])
        if f < 2:
            air(c, m.x - 3, m.y, -12, -4, n=3)
    else:
        death(c, f)
        return c.image()
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


def death(c: Canvas, f: int) -> None:
    """It springs a leak, zips about like a let-go balloon, and drops: a small, sheepish toad."""
    crown = ((80, 29, -0.4), (24, 30, 0.35), (21, 50, -0.4), (30, 68, 0.4), (20, 84, -0.35), (30, 98, 0.35), (24, 111, -0.2), (27, 119, 0.06))[f]
    toad = (
        dict(x=72, puff=0.85, throat=0.6, nose=0.3, eye='wide', pout=1.0),
        dict(x=82, base=96, puff=0.5, k=0.9, ang=-0.7, nose=0.1, eye='wide', pout=1.2, legs='splay', arms=(-0.4, -0.8, 0.8)),
        dict(x=70, base=66, puff=0.35, k=0.78, ang=-2.6, nose=0.1, eye='wide', pout=1.2, legs='splay', arms=(-0.7, 0.7, -0.6)),
        dict(x=86, base=88, puff=0.2, k=0.68, ang=1.0, nose=0.1, eye='wide', pout=1.2, legs='splay', arms=(0.8, 0.2, -0.8)),
        dict(x=76, base=108, puff=0.0, k=0.62, ang=-0.4, nose=0.0, eye='shut', pout=0.6, legs='splay', arms=(-0.5, -0.8, 0.5)),
        dict(x=76, puff=0.0, k=0.58, sx=1.2, sy=0.62, nose=-0.1, eye='shut', grump=True),
        dict(x=76, puff=0.0, k=0.58, sy=0.92, nose=-0.05, eye='sheepish', look=(0.3, 0.6), grump=True),
        dict(x=76, puff=0.0, k=0.58, nose=0.02, eye='sheepish', look=(-0.7, 0.5), grump=True),
    )[f]
    m = paint_toad(c, crown=None, **toad)
    if f < 5:
        d = (16, 21, 15, 18, 10)[f]
        air(c, m.x - m.c * 3, m.y + m.s * 3, -m.c * d, m.s * d, n=4, size=(4.4, 5, 4.6, 4, 3)[f])
    if f == 5:
        ground_dust(c, 76, 27)
    c.outline()
    paint_crown(c, At(*crown), 0.6)
    c.outline()


HELD = dict(x=70, puff=1.5, throat=1.0, nose=0.42, cheek=1.0, look=(-0.7, 0.75))


def heavy(state: str, f: int) -> Image.Image:
    """The second attack: a giant breath held for a turn, then one enormous croak. It never leaves its spot."""
    c = Canvas()
    if state == 'charge':
        if f < 4:
            # Breathe out and lean in; gulp; gulp again; clap the mouth shut, too full.
            paint_toad(c, **(
                dict(x=68, puff=0.12, throat=0.1, nose=0.1, sx=1.06, sy=0.86, eye='haughty', pout=0.6),
                dict(x=69, puff=0.55, throat=0.4, nose=0.35, sx=0.97, sy=1.05, eye='wide', look=(-0.6, -0.3), croak=0.35, crown=(0, 0, 0.12)),
                dict(x=70, puff=1.1, throat=0.8, nose=0.5, sx=0.97, sy=1.04, eye='wide', look=(-0.6, -0.2), croak=0.5, crown=(0, 0, 0.18)),
                dict(x=70, puff=1.6, throat=1.0, nose=0.52, sx=1.03, sy=0.97, eye='shut', cheek=1.15, crown=(0, -1, -0.12)),
            )[f])
        else:
            # Trembling with held breath, and very pleased with itself.
            i = f - 4
            a = math.sin(i / 4 * math.tau)
            paint_toad(c, **{**HELD, 'x': 70 + (-1, 1, -1, 1)[i], 'sx': 1 + 0.02 * a, 'sy': 1 - 0.02 * a, 'cheek': 1.0 + 0.12 * a, 'throat': 1.0 + 0.12 * a},
                       crown=(0, (0, -1, 0, -1)[i], (0.05, -0.05, 0.05, -0.05)[i]))
    elif state == 'heavy':
        if f in (2, 3, 4):
            # The croak: planted low, head thrust out, everything shaking.
            i = f - 2
            paint_toad(c, x=70 + (0, 1, -1)[i], puff=(1.16, 1.1, 1.22)[i], throat=(0.9, 1.15, 0.7)[i], nose=(0.02, 0.05, -0.02)[i], sx=(1.04, 1.06, 1.02)[i], sy=(0.92, 0.9, 0.94)[i],
                       eye='shut', croak=(1.25, 1.4, 1.3)[i], crown=((7, -1, -0.5), (8, -1, -0.62), (7, -1, -0.42))[i], flop=0.0)
        else:
            paint_toad(c, **{
                0: dict(x=70, puff=1.45, throat=1.0, nose=0.2, sx=1.08, sy=0.84, eye='shut', cheek=1.2, crown=(0, 0, 0.1)),
                1: dict(x=74, puff=1.6, throat=1.2, nose=0.6, ang=-0.14, sx=0.97, sy=1.05, eye='wide', look=(-0.7, 0.3), cheek=1.25, crown=(0, 0, 0.15)),
                5: dict(x=69, puff=0.5, throat=0.3, nose=0.05, sx=1.06, sy=0.84, eye='shut', croak=0.45, crown=(4, 0, -0.4)),
                6: dict(x=68, puff=0.0, throat=-0.3, nose=-0.12, sx=1.2, sy=0.56, eye='tired', look=(-0.3, 0.8), gape=0.3, pant=True, crown=(1, 1, -0.25), flop=1.0),
                7: dict(x=68, puff=0.0, throat=0.0, nose=0.12, sx=1.07, sy=0.84, eye='tired', look=(-0.5, 0.8), gape=0.2, pant=True, crown=(0, 0, -0.1), flop=0.8),
            }[f])
    else:
        # Struck while full: knocked back and leaking, it claps its mouth shut and gulps itself round again.
        m = paint_toad(c, **(
            dict(x=78, puff=1.35, throat=0.7, nose=0.3, ang=-0.16, sx=0.94, sy=1.04, eye='shut', croak=0.3, crown=(4, -1, -0.45)),
            dict(x=80, puff=1.05, throat=0.5, nose=0.2, ang=-0.12, sx=1.05, sy=0.9, eye='shut', croak=0.3, crown=(5, -1, -0.5)),
            dict(x=78, puff=0.8, throat=0.3, nose=0.2, ang=-0.05, eye='wide', look=(-0.7, 0.5), croak=0.2, crown=(3, 0, -0.35)),
            dict(x=75, puff=0.78, throat=0.5, nose=0.3, sx=1.04, sy=0.94, eye='wide', look=(-0.7, 0.5), cheek=0.7, crown=(2, 0, -0.2)),
            dict(x=73, puff=0.95, throat=0.6, nose=0.45, sx=0.98, sy=1.03, eye='wide', look=(-0.6, -0.2), croak=0.4),
            dict(x=71, puff=1.25, throat=0.9, nose=0.5, eye='wide', look=(-0.6, -0.2), croak=0.45, crown=(0, 0, 0.1)),
            dict(x=70, puff=1.56, throat=1.1, nose=0.48, sx=1.02, sy=0.98, eye='shut', cheek=1.1),
            dict(HELD),
        )[f])
        if f < 3:
            air(c, m.x - 9, m.y + 2, -(26, 22, 12)[f], -(7, 4, 0)[f], n=4, size=(6, 5, 3.4)[f])
    c.outline()
    im = c.image(208, 40, 64)
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im
