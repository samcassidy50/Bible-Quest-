"""
Hollow Pelican (hunger, never having enough): a scrawny, scruffy, dusty rose pelican with a huge
empty beak pouch that sags to the ground. It peers hopefully into the pouch, finds nothing, and
scoops at the hero with its beak wide open, or (`heavy`) gulps the pouch full of air and spits it all
out. Comic, never starving: thin legs and a big appetite, no ribs and no suffering. Painted by
paint_foes.py (`hollow-pelican`); AI-drafted, needs human review.

Everything hangs on three places: the body, the head and the bottom of the pouch. The beak hangs on
the head (`bill` is how far it points down, `gape` how far the lower jaw drops from it) and the pouch
is a bag between the lower jaw, the throat and its own lowest point, so it can swing, drag and swell.
The heavy attack's ball should leave the beak about 50px left of the feet and 64px up; charged, it stands 101px tall.
"""

from __future__ import annotations

import math

from PIL import Image

from foe_engine import GY, Canvas, Surf, curve, ease, fine, flash, hexc, lerp, poly, polyline, ramp, spline, tube
from paint_foes import SMOKE, SMOKE_EDGE, ground_dust, spark

ROSE = ramp('7c4450', 'a8636a', 'cf8f8c', 'e8b8aa', 'f8dccb')
FAR = ramp('5c323e', '7c4450', '9a5a62', 'b27276', 'c48884')  # wing and leg on the far side
WING = ramp('663848', '8e505c', 'b67478', 'd49c96', 'ecc4b6')
TIP = ramp('3e2838', '583a4a', '74505e', '94707a', 'b09096')  # the long flight feathers
BILL = ramp('a03c18', 'd05e1c', 'f0882a', 'fcb648', 'ffe08c')
POUCH = ramp('b04c38', 'd87448', 'f2a060', 'fbc688', 'ffe6b4')
MAW = ramp('5a1a2a', '7e2a36', 'a44444')
SHANK = ramp('8a4020', 'b8602c', 'd8843c', 'eca85a')
SHANK_FAR = ramp('6a3020', '8a4020', 'a85a30', 'b8703e')
EDGE = hexc('3a1a28')
BILL_EDGE = hexc('5a1e14')
WHITE = hexc('fff8e0')
IRIS = hexc('ffd84a')
PUPIL = hexc('20121a')

Pt = tuple[float, float]
TAU = math.tau


class At:
    """A place to hang parts: a centre and a turn (positive tips the left end down)."""

    def __init__(self, x: float, y: float, ang: float = 0.0) -> None:
        self.x, self.y, self.ang = x, y, ang
        self.c, self.s = math.cos(ang), math.sin(ang)

    def __call__(self, u: float, v: float) -> Pt:
        return (self.x + u * self.c + v * self.s, self.y - u * self.s + v * self.c)


def egg(at: At, u: float, v: float, rx: float, ry: float) -> Surf:
    """An ellipse that turns with `at`, lit like a ball."""
    cx, cy = at(u, v)
    r = max(rx, ry)
    out: Surf = {}
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            a, b = (dx * at.c - dy * at.s) / rx, (dx * at.s + dy * at.c) / ry
            q = a * a + b * b
            if q <= 1:
                nz = math.sqrt(1 - q)
                out[(x, y)] = (min(rx, ry) * nz, a * at.c + b * at.s, -a * at.s + b * at.c, nz, 0.0, 0.0)
    return out


def blown(region: set) -> Surf:
    """
    Any flat shape blown up like a balloon, for lighting: solves the height of a skin pinned at the
    shape's edge (a circle comes out as a true ball).
    """
    pts = sorted(region, key=lambda p: (p[1], p[0]))
    h = dict.fromkeys(pts, 0.0)
    get = h.get
    size = math.sqrt(len(pts))
    for _ in range(int(size * 1.3) + 12):
        for x, y in pts:
            new = (get((x + 1, y), 0.0) + get((x - 1, y), 0.0) + get((x, y + 1), 0.0) + get((x, y - 1), 0.0) + 4.0) / 4
            h[(x, y)] += 1.85 * (new - h[(x, y)])
    out: Surf = {}
    for x, y in pts:
        gx = (get((x - 1, y), 0.0) - get((x + 1, y), 0.0)) / 4
        gy = (get((x, y - 1), 0.0) - get((x, y + 1), 0.0)) / 4
        z = math.sqrt(max(0.01, h[(x, y)]))
        n = math.sqrt(gx * gx + gy * gy + z * z)
        out[(x, y)] = (z, gx / n, gy / n, z / n, 0.0, 0.0)
    return out


def tuft(c: Canvas, x: float, y: float, ang: float, ln: float, w: float = 2.0, tones: list = ROSE, bend: float = 0.3, seam=True) -> None:
    """One scruffy feather sticking out (ang: 0 is right, negative is up)."""
    mx, my = x + math.cos(ang) * ln * 0.55, y + math.sin(ang) * ln * 0.55
    c.solid(tube([(x, y, w), (mx, my, w * 0.85), (x + math.cos(ang + bend) * ln, y + math.sin(ang + bend) * ln, 0.6)], smooth=3), tones, EDGE, seam=seam)


def paint_leg(c: Canvas, hip: Pt, foot: tuple[float, float, float], far: bool = False) -> None:
    """A thin leg with a knobbly knee and a big webbed foot; `foot` is x, height off the ground, toes down (+)."""
    tones = SHANK_FAR if far else SHANK
    fx, fy, pitch = foot[0], GY - 1.5 - foot[1], foot[2]
    knee = (lerp(hip[0], fx, 0.5) + 3.5 + foot[1] * 0.25, lerp(hip[1], fy, 0.48))
    c.solid(tube([(hip[0], hip[1], 3.0), (knee[0], knee[1], 1.7), (fx, fy - 1, 1.5)], smooth=0), tones, EDGE, bands=(0.2, 0.5, 0.8))
    c.solid(egg(At(*knee), 0, 0, 2.6, 2.4), tones, EDGE, bands=(0.2, 0.5, 0.8), seam=False)
    F = At(fx, fy, pitch)
    web = poly([F(3.5, -1.5), F(0, -3), F(-11, -0.4), F(-9, 1.5), F(3.5, 1.5)]) | egg(F, -11, 0.4, 1.7, 1.3).keys()
    c.tint([(x + a, y + b) for x, y in web for a, b in ((1, 0), (-1, 0), (0, -1), (0, 1))], EDGE)  # a line where it treads on something
    c.put(web, tones[2], EDGE)
    for u in (-11, -6.5):
        c.put(fine(egg(F, u, 0.4, 1.7, 1.3)), tones[3], EDGE)
    c.put(polyline([F(-7.5, 0.6), F(-1, -1.6)]), tones[1])


def paint_wing(c: Canvas, at: Pt, ang: float, spread: float, k: float = 1.0, far: bool = False, curl: float = 0.0) -> None:
    """
    A wing: an arm from the shoulder along `ang` (0 is right/back, negative is up), long dark flight
    feathers fanned by `spread` from its end, and two rows of shorter ones over them.
    """
    tones, tip = (FAR, TIP[:1] + TIP[:4]) if far else (WING, TIP)
    x, y = at
    arm = 11 * k
    wx, wy = x + math.cos(ang) * arm, y + math.sin(ang) * arm
    fold = 1 if math.cos(ang) >= 0 else -1  # which side its trailing edge is on
    for i in range(4):  # flight feathers, the lowest first
        a = ang + fold * (1.5 - i) * spread * 0.55 + fold * 0.12
        ln = (17, 20, 22, 21)[i] * k
        o = fold * (1.5 - i) * 1.9 * k
        bx, by = wx - math.sin(ang) * o, wy + math.cos(ang) * o
        c.solid(tube([(bx, by, 3.0 * k), (bx + math.cos(a) * ln * 0.6, by + math.sin(a) * ln * 0.6, 3.1 * k),
                      (bx + math.cos(a + curl) * ln, by + math.sin(a + curl) * ln, 1.3)], smooth=3), tip, EDGE)
    for i in range(4):  # coverts
        a = ang + fold * (1.5 - i) * spread * 0.4 + fold * 0.15
        ln = (13, 15, 16, 14)[i] * k
        o = fold * (1.5 - i) * 3.0 * k
        bx, by = lerp(x, wx, 0.55) - math.sin(ang) * o, lerp(y, wy, 0.55) + math.cos(ang) * o
        c.solid(tube([(bx, by, 3.4 * k), (bx + math.cos(a) * ln * 0.6, by + math.sin(a) * ln * 0.6, 3.3 * k),
                      (bx + math.cos(a) * ln, by + math.sin(a) * ln, 1.6)], smooth=3), tones, EDGE, seam=tones[0])
    c.solid(tube([(x, y, 6.8 * k), (lerp(x, wx, 0.6), lerp(y, wy, 0.6), 6.0 * k)], smooth=0), tones, EDGE, lift=0.06, seam=tones[1])


def paint_eye(c: Canvas, x: float, y: float, r: float, mode: str, look: Pt) -> None:
    """One big round eye. Modes: hope (wide, brow up), wide, shut, sad (drooping lid), greedy (sly lid)."""
    at = At(x, y)
    if mode == 'shut':
        for dy in (0, 1):  # a tight > shape
            c.put(polyline([(x - r * 0.7, y - 4.5 + dy), (x + r * 0.7, y - 1.5 + dy), (x - r * 0.7, y + 1 + dy)]), EDGE, EDGE)
        return
    white = fine(egg(at, 0, 0, r, r * 1.08))
    c.put(white, WHITE, EDGE)
    rim = fine(p for p in white if any(q not in white for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1))))
    px, py = x + look[0] * r * 0.42, y + look[1] * r * 0.42
    big = {'wide': 0.36, 'hope': 0.58}.get(mode, 0.46)
    c.put(fine(p for p in egg(At(px, py), 0, 0, r * big + 1.2, r * big + 1.2) if p in white), IRIS)
    c.put(fine(p for p in egg(At(px, py), 0, 0, r * big, r * big) if p in white), PUPIL)
    c.put([(px - r * 0.3, py - r * 0.35)] + ([(px - r * 0.3 + 1, py - r * 0.35)] if r > 4.5 else []), WHITE, only=white)
    drop, slope = {'sad': (-0.1, 0.45), 'greedy': (-0.3, -0.3)}.get(mode, (-9.0, 0.0))
    lid = fine(p for p in white if p[1] + 0.5 < y + r * drop + (p[0] - x) * slope)
    c.put(lid, ROSE[2], EDGE)
    c.put(rim, EDGE)
    c.put(fine(p for p in lid if (p[0], p[1] + 1) in white and (p[0], p[1] + 1) not in lid), EDGE)


def paint_pouch(c: Canvas, tip: Pt, root: Pt, throat: Pt, low: Pt, w: float, full: float, folds: float) -> None:
    """
    The bag of skin from the jaw (`tip` to `root`) and the `throat` down to its lowest point. `w` is half
    its width at the bottom; `full` blows it out from a hanging sack (0) to a balloon (1).
    """
    lx, ly = low
    top = (tip[1] + throat[1]) / 2
    deep = ly - top
    side = lerp(0.3, 0.5, full)  # where the widest place is, up from the bottom
    bag = [
        tip,
        (lerp(lerp(tip[0], lx - w, 0.35) + 2.5, lx - w * 0.74, full), ly - deep * lerp(0.58, 0.9, full)),
        (lx - w, ly - deep * side),
        (lx - w * 0.72, ly - deep * lerp(0.08, 0.14, full)),
        (lx, ly),
        (lx + w * 0.72, ly - deep * lerp(0.07, 0.14, full)),
        (lx + w, ly - deep * side),
        (lerp(lerp(throat[0], lx + w, 0.4) - 2.5, lx + w * 0.8, full), ly - deep * lerp(0.6, 0.86, full)),
        throat,
    ]
    shape = poly([(x, min(y, GY)) for x, y in spline(bag, 6)] + [root])
    surf = blown(shape)
    if folds > 0:
        # Empty and slack: lit almost flat, with pleats hanging from the jaw that die away in the slack bottom.
        rows: dict = {}
        for x, y in shape:
            a, b = rows.get(y, (x, x))
            rows[y] = (min(a, x), max(b, x))
        for (x, y), (h, n1, n2, n3, _, _) in list(surf.items()):
            a, b = rows[y]
            t = (x - a + 0.5) / (b - a + 1)
            k = folds * min(1.0, (y - min(tip[1], root[1])) / 12) * (1 - 0.85 * ease((y - ly + deep * 0.34) / (deep * 0.26)))
            n1 = n1 * lerp(1, 0.62, folds) + 0.5 * k * math.sin(t * 2.6 * TAU + 2.6)
            n2 *= lerp(1, 0.75, folds)
            z = math.sqrt(n1 * n1 + n2 * n2 + n3 * n3)
            surf[(x, y)] = (h, n1 / z, n2 / z, n3 / z, 0.0, 0.0)
    skin = c.solid(surf, POUCH, BILL_EDGE, lift=0.05)
    c.smooth(POUCH, skin)
    if folds > 0:
        c.put(curve([(lx - w * 0.62, ly - 9), (lx - w * 0.05, ly - 6), (lx + w * 0.55, ly - 10)], 4), POUCH[1], only=skin)  # a crease in the slack bottom
    elif full > 0.5:
        # Stretched tight: a shine, and short strain lines under the jaw.
        for t in (0.25, 0.5, 0.75):
            a = (lerp(tip[0], root[0], t), lerp(tip[1], root[1], t) + 4)
            c.put(polyline([a, (a[0] + (t - 0.5) * 6, a[1] + 6)]), POUCH[1], only=skin)
        c.put(fine(egg(At(lx - w * 0.45, ly - deep * 0.72, 0.5), 0, 0, w * 0.2, w * 0.1)), WHITE, BILL_EDGE, only=skin)


REST = dict(
    body=(86.0, 84.0, -0.38), sq=(1.0, 1.0), head=(66.0, 41.0), neck=12.0, bill=0.42, gape=0.0, mouth=0.0,
    low=(41.0, 118.0), w=17.0, full=0.0, folds=1.0, eye='hope', look=(-0.6, 0.1), wing=(0.5, 0.25, 1.0), far=None,
    feet=((86.0, 0.0, 0.0), (76.0, 0.0, 0.0)), crest=0.0, tail=0.0, curl=0.0, tongue=False, ln=46.0, tread=False,
)


def paint_pelican(c: Canvas, **over) -> Pt:
    """
    Paints it in the pose `REST` changed by `over`. body, head: place (and turn); neck: how far it bends
    back; mouth: how wide the pouch's opening shows; low, w, full: the pouch; wing, far: (turn, spread,
    size) of each wing; feet: near and far; tread: the near leg is in front of the pouch. Returns the
    middle of the open beak.
    """
    p = {**REST, **over}
    B = At(*p['body'])
    sx, sy = p['sq']
    hx, hy = p['head']
    rx, ry = 20 * sx, 14.5 * sy
    bill, gape = p['bill'], p['gape']

    # ── Far side.
    paint_leg(c, B(-3, ry * 0.6), p['feet'][1], far=True)
    if p['far']:
        paint_wing(c, B(-8, -6 * sy), *p['far'], far=True)
    for i, a in enumerate((0.28, 0.0, -0.3)):  # a ragged tail
        tx, ty = B(rx * 0.72, -2 + i)
        tuft(c, tx, ty, -B.ang + a + p['tail'], 17 - i * 1.5, 3.2, WING, bend=-0.1)

    # ── Body, with tufts coming loose, then the near leg in front of it.
    for u, v, a, ln in ((-0.2, 0.86, 1.9, 7), (0.25, 0.86, 1.5, 7), (0.6, 0.65, 1.0, 7)):
        tx, ty = B(u * rx, v * ry - 2)
        tuft(c, tx, ty, a, ln + 1, 2.4)
    if not p['tread']:
        paint_leg(c, B(5, ry * 0.62), p['feet'][0])
    c.solid(egg(B, 0, 0, rx, ry), ROSE, EDGE, lift=0.06)

    # ── Neck: a thin S from the chest to the head.
    nx, ny = B(-rx * 0.62, -ry * 0.18)
    dy = hy - ny
    path = [(nx, ny, 9.0), (nx - 3, ny + dy * 0.28, 6.6), (hx + p['neck'], hy - dy * 0.34, 5.0), (hx + 3.5, hy + 2, 5.6)]
    for i, (t, ln) in enumerate(((0.45, 7), (0.66, 8), (0.84, 6))):  # scruff down its back
        q = spline(path, 6)[int(t * 18)]
        tuft(c, q[0] + 2, q[1], -0.1 - 0.25 * i, ln + 2, 2.2, bend=0.5)
    c.solid(tube(path), ROSE, EDGE, lift=0.06, seam=ROSE[1])
    for dx, d, a in ((6, 6, 1.5), (1, 5, 1.9), (-4, 1, 2.3)):  # a bib of shaggy feathers
        tuft(c, nx + dx, ny + d, a, 9, 3.0, bend=-0.2, seam=ROSE[1])

    # ── Crest.
    H = At(hx, hy, bill * 0.55)
    for i, (a, ln) in enumerate(((-0.05, 11), (-0.5, 14), (-0.95, 13), (-1.4, 9))):
        tx, ty = H(3.5 - i * 1.2, -3 - i)
        tuft(c, tx, ty, a - H.ang + p['crest'], ln, 2.0, bend=0.45)

    # ── Far eye, skull.
    ex, ey = H(-7.2, -7.6)
    c.solid(egg(At(ex, ey), 0, 0, 5.0, 5.0), FAR, EDGE)
    if p['eye'] == 'shut':
        c.put(curve([(ex - 4, ey - 1), (ex - 1.5, ey + 1), (ex + 1, ey)], 3), EDGE)
    else:
        paint_eye(c, ex - 0.8, ey + 0.4, 3.9, p['eye'], p['look'])
    c.solid(egg(H, 0, 0, 10.0, 9.0), ROSE, EDGE, lift=0.1, seam=ROSE[1])

    # ── Beak: inside of the pouch, the pouch, its jaw, then the upper half with its hooked tip.
    U = At(*H(-6, 2.0), bill)
    L = At(*H(-4.5, 4.5), bill + gape)
    ln = p['ln']
    jaw_tip, root = L(-ln + 3, 0), L(0, 0)
    throat = H(4.5, 9)
    if p['mouth'] > 0:
        m = p['mouth']
        rim = [L(1, 0), L(-ln * 0.28, -m * 0.85), L(-ln * 0.62, -m), L(-ln * 0.9, -m * 0.5), L(-ln + 2, 0)]
        inside = poly(spline(rim, 6))
        c.put(inside, MAW[0], BILL_EDGE)
        c.put(fine(q for q in inside if (q[0], q[1] - m * 0.3) not in inside), MAW[1], BILL_EDGE)
        c.put(curve(rim, 6), BILL[1], BILL_EDGE)
        # The corner of the mouth, stretched between the jaws.
        c.put(poly([H(-3, 0), U(-7, 1), L(-7, 0), H(-2, 6)]), MAW[2], BILL_EDGE)
    if p['tongue']:
        c.solid(tube([(*L(-8, 0), 2.6), (*L(-19, -1), 3.0), (*L(-25, 4), 2.4)]), [MAW[2], hexc('d86a72'), hexc('f49a98')], MAW[0], bands=(0.3, 0.7))
    paint_pouch(c, jaw_tip, root, throat, p['low'], p['w'], p['full'], p['folds'])
    c.solid(tube([(*L(1, 0), 2.2), (*L(-ln * 0.5, 0.4), 1.7), (*L(-ln + 2, 0), 1.9)]), BILL, BILL_EDGE, seam=BILL[0])
    top = tube([(*U(3, -1), 5.4), (*U(-ln * 0.35, -0.6), 3.9), (*U(-ln * 0.72, -0.2), 3.2), (*U(-ln + 1, 0), 3.5)])
    c.solid(top, BILL, BILL_EDGE, lift=0.08)
    c.put(polyline([U(-4, 0.4), U(-ln * 0.7, 0.8)]), BILL[1], only=fine(top))
    c.solid(tube([(*U(-ln + 2, -0.4), 3.2), (*U(-ln - 1.2, 1.6), 2.4), (*U(-ln - 0.6, 5.4), 0.9)], smooth=3), BILL[:3], BILL_EDGE, bands=(0.3, 0.75))

    if p['tread']:  # stepping on its own pouch
        paint_leg(c, B(3, ry * 0.95), p['feet'][0])

    # ── Near eye and its brow.
    ex, ey = H(0.6, -3.6)
    paint_eye(c, ex, ey, 6.2, p['eye'], p['look'])
    brow = {'hope': ((-5, -8.6), (1, -9.6), (5.5, -6.6)), 'wide': ((-5, -9.6), (0, -11), (5, -9)), 'sad': ((-5.5, -8.4), (0, -7), (5.5, -3)),
            'greedy': ((-6, -3.6), (0, -6), (5.5, -8.4)), 'shut': ((-6, -5.6), (0, -6.4), (5, -5.4))}[p['eye']]
    c.put(curve([(ex + a, ey + b) for a, b in brow], 4), EDGE, EDGE)
    if p['eye'] != 'shut':
        c.put(curve([(ex + a, ey + b - 1) for a, b in brow], 4), ROSE[0], EDGE)

    paint_wing(c, B(-5 * sx, -4.5 * sy), *p['wing'], curl=p['curl'])
    return ((U(-ln * 0.8, 0)[0] + L(-ln * 0.8, 0)[0]) / 2, (U(-ln * 0.8, 0)[1] + L(-ln * 0.8, 0)[1]) / 2)


def swoosh(c: Canvas, pts: list[Pt], w: float = 1.6) -> None:
    """A streak of speed, fat in the middle, on empty pixels only."""
    n = len(pts) - 1
    shape = tube([(x, y, 0.75 + w * math.sin(math.pi * i / n)) for i, (x, y) in enumerate(pts)])
    c.put(fine(q for q in shape if q not in c.px), SMOKE[3])


def clack(c: Canvas, x: float, y: float, r: float = 7.0) -> None:
    """Short strokes round a beak snapping shut."""
    for a in (2.2, 2.75, 3.3, 3.85):
        c.put([q for q in polyline([(x + math.cos(a) * r, y + math.sin(a) * r), (x + math.cos(a) * (r + 5), y + math.sin(a) * (r + 5))]) if q not in c.px], SMOKE[3])


def puffs(c: Canvas, x: float, y: float, dx: float, dy: float, n: int, size: float) -> None:
    """Air squeaking out: puffs that shrink along (dx, dy)."""
    for i in reversed(range(n)):
        t = (i + 1) / n
        r = size * (1.1 - 0.65 * t)
        c.solid(egg(At(x + dx * t, y + dy * t + math.sin(i * 2.2) * 2), 0, 0, r, r), SMOKE, SMOKE_EDGE, bands=(0.1, 0.35, 0.7), seam=False)


def idle(c: Canvas, f: int) -> None:
    # The pouch swings all the time; halfway round it opens its beak, looks inside, and finds nothing.
    a = f / 8 * TAU
    look = (0, 0, 0.55, 1, 1, 0.8, 0.3, 0)[f]
    paint_pelican(
        c,
        body=(86, 84 + 0.8 * math.sin(a) + look, -0.38),
        head=(66 + 2.5 * look, 41 + 0.8 * math.sin(a) + 3 * look),
        bill=0.42 + 0.14 * look, gape=0.34 * look, mouth=7.5 * look,
        low=(41 + 5 * math.sin(a), 118), w=17 + 1.2 * math.cos(a),
        eye=('hope', 'hope', 'hope', 'wide', 'wide', 'sad', 'sad', 'hope')[f],
        look=((-0.6, 0.0), (-0.7, 0.2), (-0.8, 0.6), (-0.8, 0.8), (-0.9, 0.7), (-0.6, 0.6), (-0.5, 0.3), (-0.6, 0.0))[f],
        crest=0.1 * math.sin(a + 0.8), tail=0.06 * math.sin(a), wing=(0.5 + 0.04 * math.sin(a), 0.25, 1.0),
    )


def attack(c: Canvas, f: int) -> None:
    paint_pelican(c, **(
        # Crouch; draw the head back; rear up with the beak opening; lunge; SCOOP; snap; nothing; oh.
        dict(body=(87, 88, -0.3), head=(70, 50), bill=0.5, low=(46, 118), w=17, eye='greedy', look=(-0.8, 0.1), crest=-0.1),
        dict(body=(91, 84, -0.55), head=(82, 40), neck=14, bill=0.1, low=(58, 112), w=18, eye='greedy', look=(-0.9, 0.2), wing=(-0.1, 0.5, 1.0), crest=-0.3),
        dict(body=(93, 82, -0.72), head=(86, 36), neck=15, bill=-0.3, gape=0.55, mouth=9, low=(64, 104), w=18, folds=0.8, eye='wide', look=(-0.9, 0.3),
             wing=(-0.8, 0.8, 1.05), far=(-1.25, 0.8, 0.95), crest=-0.45),
        dict(body=(86, 86, 0.02), head=(60, 62), neck=9, bill=-0.15, gape=0.85, mouth=11, low=(50, 113), w=19, folds=0.6, eye='wide', look=(-0.9, 0.4),
             wing=(-0.75, 0.9, 1.05), far=(-1.1, 0.8, 0.95), feet=((92, 0, 0), (74, 4, -0.3)), crest=0.2),
        dict(body=(81, 90, 0.16), head=(55, 73), neck=6, bill=-0.42, gape=1.0, mouth=14, low=(38, 119.5), w=25, full=0.35, folds=0.0, eye='wide', look=(-0.9, 0.5),
             wing=(-0.5, 0.9, 1.05), far=(-0.85, 0.8, 0.95), feet=((95, 0, 0), (70, 0, 0)), crest=0.35),
        dict(body=(83, 87, -0.15), head=(59, 51), neck=10, bill=0.0, low=(39, 102), w=20, full=0.2, folds=0.7, eye='shut', wing=(-0.1, 0.6, 1.0),
             feet=((90, 0, 0), (71, 0, 0)), crest=0.25),
        dict(body=(85, 85, -0.3), head=(64, 44), bill=0.5, gape=0.3, mouth=7, low=(43, 118), w=18, eye='wide', look=(-0.8, 0.8), wing=(0.35, 0.3, 1.0), crest=0.1),
        dict(body=(86, 85, -0.36), head=(66, 42), bill=0.44, low=(39, 118), w=17, eye='sad', look=(-0.6, 0.5)),
    )[f])
    if f == 3:
        swoosh(c, [(46, 22), (26, 28), (10, 42)], 1.3)
        swoosh(c, [(56, 28), (40, 32), (28, 40)], 1.0)
    if f == 4:
        swoosh(c, [(46, 30), (24, 34), (9, 46)], 1.3)
        for x, y, big in ((8, 72, True), (6, 90, False), (5, 62, False)):
            spark(c, x, y, big=big)
        ground_dust(c, 42, 36)


def hurt(c: Canvas, f: int) -> None:
    paint_pelican(c, **(
        dict(body=(91, 84, -0.6), head=(82, 42), neck=10, bill=-0.15, gape=0.5, mouth=8, low=(50, 108), w=18, eye='shut', wing=(-0.5, 0.8, 1.0), crest=-0.5),
        dict(body=(92, 86, -0.6), head=(82, 46), neck=12, bill=0.1, gape=0.35, mouth=6, low=(63, 114), w=18, eye='shut', wing=(-0.2, 0.6, 1.0), crest=-0.3),
        dict(body=(89, 89, -0.42), head=(72, 54), neck=13, bill=0.5, low=(46, 118), w=18, eye='shut', wing=(0.3, 0.35, 1.0), crest=0.3),
        dict(body=(87, 86, -0.38), head=(68, 45), bill=0.45, low=(40, 118), w=17, eye='sad', look=(-0.6, 0.4)),
    )[f])


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    {'idle': idle, 'attack': attack, 'hurt': hurt}[state](c, f)
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


# Full of air and holding it: the pouch a balloon under its beak, its head pushed up and back.
HELD = dict(body=(91, 86, -0.5), head=(74, 36), neck=13, bill=-0.02, low=(26, 117), w=37, full=1.0, folds=0.0, eye='wide', look=(-0.8, 0.6),
            wing=(0.35, 0.4, 1.0), feet=((92, 0, 0), (82, 0, 0)))


def heavy(state: str, f: int) -> Image.Image:
    """The second attack: a pouch gulped full of air, held for a turn, then spat out in one go."""
    c = Canvas()
    if state == 'charge':
        if f < 4:
            paint_pelican(c, **(
                dict(body=(87, 88, -0.3), head=(68, 50), bill=0.45, gape=0.3, mouth=7, low=(42, 118), w=17, eye='greedy', look=(-0.8, 0.2)),
                dict(body=(89, 84, -0.5), head=(76, 36), bill=-0.35, gape=0.6, mouth=11, low=(44, 116), w=22, full=0.3, folds=0.5, eye='wide', look=(-0.8, -0.4),
                     wing=(0.1, 0.5, 1.0), crest=-0.2),
                dict(body=(90, 85, -0.5), head=(75, 36), bill=-0.25, gape=0.45, mouth=10, low=(35, 117), w=30, full=0.7, folds=0.0, eye='wide', look=(-0.8, -0.3),
                     wing=(-0.1, 0.6, 1.0), crest=-0.25),
                {**HELD, 'eye': 'shut', 'w': 39, 'head': (75, 37), 'wing': (0.0, 0.6, 1.0), 'crest': -0.3},
            )[f])
            if f in (1, 2):  # air rushing in
                for dy in (-9, 0, 9):
                    swoosh(c, [(-8 - 6 * f, 44 + dy * 1.5), (2 - 6 * f, 45 + dy * 1.2), (14 - 6 * f, 46 + dy)], 1.2)
        else:
            a = (f - 4) / 4 * TAU
            s = math.sin(a)
            paint_pelican(c, **{**HELD, 'w': 37 + 1.5 * s, 'low': (26 + math.cos(a), 117 + 0.8 * s), 'head': (74 + 0.8 * math.cos(a), 36 - 0.9 * s), 'bill': -0.02 - 0.025 * s,
                                'body': (91, 86 - 0.5 * s, -0.5), 'crest': 0.12 * math.cos(a), 'wing': (0.35 - 0.1 * s, 0.4, 1.0), 'tail': 0.08 * s})
    elif state == 'heavy':
        if f in (2, 3, 4):
            i = f - 2
            paint_pelican(
                c, body=(86 + (0, 1, -1)[i], 88, -0.1), head=(62 + (0, 1, -1)[i], 56 + (0, 1, 0)[i]), neck=9, bill=(-0.55, -0.6, -0.5)[i], gape=(1.0, 1.1, 0.95)[i],
                mouth=(15, 16, 14)[i], low=((38, 117), (36, 116), (40, 117.5))[i], w=(25, 23, 27)[i], full=0.45, folds=0.0, eye='shut',
                wing=((-0.55, 0.9, 1.0), (-0.75, 1.0, 1.0), (-0.4, 0.8, 1.0))[i], far=((-0.95, 0.8, 0.95), (-1.15, 0.9, 0.95), (-0.8, 0.8, 0.95))[i],
                feet=((96, 0, 0), (75, 0, 0)), crest=(0.3, 0.45, 0.2)[i], tail=(0, -0.12, 0.1)[i],
            )
        else:
            paint_pelican(c, **{
                0: {**HELD, 'body': (91, 91, -0.35), 'head': (72, 43), 'bill': 0.0, 'w': 40, 'low': (26, 119), 'eye': 'greedy', 'look': (-0.9, 0.1)},
                1: {**HELD, 'body': (97, 84, -0.75), 'head': (86, 31), 'bill': -0.2, 'w': 38, 'low': (36, 108), 'eye': 'wide', 'look': (-0.9, 0.4), 'wing': (-0.5, 0.8, 1.0),
                    'far': (-1.0, 0.7, 0.95), 'crest': -0.3},
                5: dict(body=(86, 90, -0.12), head=(62, 62), neck=10, bill=-0.05, gape=0.55, mouth=9, low=(42, 118), w=20, folds=0.8, eye='shut', wing=(0.1, 0.6, 1.0),
                        feet=((94, 0, 0), (75, 0, 0)), crest=0.2),
                6: dict(body=(87, 95, -0.15), head=(63, 76), neck=14, bill=0.3, gape=0.18, mouth=4, low=(38, 119.5), w=22, eye='sad', look=(-0.3, 0.8), wing=(0.75, 0.4, 1.0),
                        tongue=True, crest=0.5, feet=((92, 0, 0), (74, 0, 0))),
                7: dict(body=(87, 88, -0.3), head=(66, 54), bill=0.42, gape=0.1, mouth=2, low=(40, 118.5), w=19, eye='sad', look=(-0.5, 0.6), wing=(0.6, 0.3, 1.0), crest=0.25),
            }[f])
    else:
        # Struck while full: air squeaks out, it clamps its beak and gulps itself full again.
        m = paint_pelican(c, **(
            {**HELD, 'body': (97, 86, -0.7), 'head': (85, 38), 'bill': -0.1, 'gape': 0.2, 'mouth': 5, 'low': (40, 114), 'w': 35, 'eye': 'shut', 'wing': (-0.5, 0.8, 1.0), 'crest': -0.5},
            {**HELD, 'body': (98, 87, -0.68), 'head': (86, 41), 'bill': -0.02, 'gape': 0.2, 'mouth': 5, 'low': (45, 115), 'w': 30, 'full': 0.85, 'eye': 'shut', 'wing': (-0.3, 0.7, 1.0), 'crest': -0.4},
            {**HELD, 'body': (95, 87, -0.55), 'head': (82, 42), 'bill': 0.08, 'gape': 0.14, 'mouth': 4, 'low': (44, 116), 'w': 26, 'full': 0.7, 'eye': 'wide', 'look': (-0.9, 0.5), 'wing': (0.1, 0.5, 1.0)},
            {**HELD, 'body': (93, 88, -0.45), 'head': (78, 43), 'bill': 0.12, 'low': (40, 117), 'w': 25, 'full': 0.65, 'eye': 'greedy', 'look': (-0.9, 0.3)},
            {**HELD, 'body': (91, 85, -0.5), 'head': (77, 36), 'bill': -0.3, 'gape': 0.5, 'mouth': 10, 'low': (38, 117), 'w': 27, 'full': 0.65, 'look': (-0.8, -0.4)},
            {**HELD, 'body': (91, 85, -0.5), 'head': (76, 35), 'bill': -0.25, 'gape': 0.42, 'mouth': 10, 'low': (32, 117), 'w': 32, 'full': 0.85, 'look': (-0.8, -0.3)},
            {**HELD, 'w': 39, 'head': (75, 37), 'eye': 'shut', 'crest': -0.2},
            HELD,
        )[f])
        if f < 3:
            puffs(c, m[0] - 9, m[1], -(24, 20, 10)[f], -(8, 5, 2)[f], (4, 4, 2)[f], (5, 4.4, 3)[f])
    c.outline()
    im = c.image(208, 40, 64)
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


def move(f: int) -> Image.Image:
    """A waddle on the spot: each step treads on the dragging pouch, tugs the head down and lets it spring back."""
    c = Canvas()
    a = f / 8 * TAU

    def foot(x: float, ph: float) -> tuple[float, float, float]:
        up = max(0.0, math.sin(a + ph))
        return (x + 10 * math.cos(a + ph), 8 * up, 0.35 * math.cos(a + ph) * (up > 0.01))

    trip = (0, 0, 0.25, 0.7, 1, 0.45, 0.1, 0)[f]  # the near foot comes down on the pouch
    roll = math.sin(a)
    paint_pelican(
        c, body=(86 - 3 * trip, 83 - 1.6 * abs(math.sin(a)) + 3 * trip, -0.38 + 0.07 * roll + 0.22 * trip),
        head=(66 - 5 * trip + 1.5 * roll, 41 + 13 * trip + math.cos(2 * a)), bill=0.42 + 0.3 * trip,
        low=(42 - 4 * math.cos(a) + 9 * trip, 118.5), w=17 + 3 * trip, eye=('hope', 'hope', 'hope', 'wide', 'shut', 'shut', 'wide', 'hope')[f],
        look=(-0.7, 0.1 + 0.6 * trip), feet=(foot(82, 0.0), foot(80, math.pi)), tread=True,
        wing=(0.45 - 1.0 * trip, 0.25 + 0.6 * trip, 1.0), crest=0.15 * math.sin(a + 1) - 0.4 * trip, tail=-0.1 * roll,
    )
    c.outline()
    return c.image()


def guard(f: int) -> Image.Image:
    """Hunches down, tucks its beak to its chest and folds both wings round the lot; it peeps over the top."""
    c = Canvas()
    hold = dict(body=(80, 91, -0.5), sq=(1.02, 1.1), head=(69, 56), neck=12, bill=1.25, low=(55, 118), w=14, folds=0.6, eye='greedy', look=(-0.9, 0.1),
                wing=(2.3, 0.35, 1.35), far=(2.8, 0.45, 1.2), curl=0.25, crest=-0.2, ln=46)
    if 3 <= f <= 5:
        s = math.sin((f - 3) / 3 * TAU)
        q = math.cos((f - 3) / 3 * TAU)
        paint_pelican(c, **{**hold, 'head': (69, 56 + 0.9 * s), 'body': (80, 91 + 0.5 * s, -0.5), 'wing': (2.25 + 0.04 * s, 0.35, 1.25), 'crest': -0.2 + 0.1 * q})
    else:
        paint_pelican(c, **{
            0: dict(body=(85, 86, -0.42), head=(69, 46), bill=0.7, low=(45, 118), w=17, eye='wide', look=(-0.9, 0.1), wing=(-0.4, 0.7, 1.05), far=(-0.9, 0.7, 1.0)),
            1: dict(body=(83, 88, -0.46), head=(70, 51), bill=1.0, low=(51, 118), w=15, eye='wide', look=(-0.9, 0.1), wing=(1.45, 0.7, 1.15), far=(3.5, 0.7, 1.05), crest=-0.3),
            2: {**hold, 'head': (69, 58), 'body': (80, 93, -0.5), 'sq': (1.06, 1.04), 'eye': 'shut', 'wing': (2.35, 0.3, 1.25)},
            6: dict(body=(83, 88, -0.46), head=(69, 50), bill=0.95, low=(50, 118), w=15, eye='hope', wing=(1.35, 0.6, 1.1), far=(3.3, 0.7, 1.05)),
            7: dict(body=(85, 85, -0.4), head=(67, 44), bill=0.58, low=(44, 118), w=17, eye='hope', wing=(0.7, 0.35, 1.0)),
        }[f])
    c.outline()
    return c.image()


def trick(f: int) -> Image.Image:
    """A hungry clatter: two quick claps on the way in, then a loud CLACK at the hero on frame 4."""
    c = Canvas()
    paint_pelican(c, **(
        dict(body=(88, 85, -0.45), head=(74, 42), bill=0.3, gape=0.15, mouth=3, low=(48, 117), w=17, eye='greedy', look=(-0.9, 0.0)),
        dict(body=(87, 85, -0.4), head=(70, 41), bill=0.0, gape=0.55, mouth=8, low=(45, 116), w=17, eye='greedy', look=(-0.9, 0.0), wing=(0.3, 0.4, 1.0)),
        dict(body=(86, 85, -0.35), head=(65, 45), bill=0.22, low=(40, 116), w=18, eye='greedy', look=(-0.9, 0.0), wing=(0.2, 0.4, 1.0)),
        dict(body=(85, 85, -0.3), head=(63, 42), neck=11, bill=-0.3, gape=0.95, mouth=11, low=(41, 114), w=18, folds=0.8, eye='wide', look=(-0.9, 0.1), wing=(-0.3, 0.7, 1.0), crest=-0.3),
        dict(body=(83, 87, -0.12), head=(60, 53), neck=10, bill=0.2, low=(34, 116), w=21, folds=0.8, eye='greedy', look=(-0.9, 0.1), wing=(-0.1, 0.6, 1.0),
             feet=((90, 0, 0), (70, 0, 0)), crest=0.4),
        dict(body=(82, 86, -0.18), head=(57, 49), neck=10, bill=0.08, gape=0.35, mouth=6, low=(41, 117), w=18, eye='greedy', look=(-0.9, 0.1), wing=(0.1, 0.5, 1.0),
             feet=((89, 0, 0), (72, 0, 0)), crest=0.1),
        dict(body=(84, 85, -0.28), head=(62, 46), bill=0.35, low=(43, 118), w=17, eye='wide', look=(-0.9, 0.3), wing=(0.35, 0.3, 1.0), feet=((87, 0, 0), (75, 0, 0))),
        dict(body=(86, 84, -0.36), head=(65, 42), bill=0.42, low=(39, 118), w=17, eye='hope'),
    )[f])
    if f == 2:
        clack(c, 17, 58, 4)
    if f == 4:
        clack(c, 12, 67, 4)
        for x, y, big in ((12, 51, True), (23, 44, False), (8, 84, False)):
            spark(c, x, y, big=big)
    c.outline()
    return c.image()


EXTRAS = {'move': move, 'guard': guard, 'trick': trick}
