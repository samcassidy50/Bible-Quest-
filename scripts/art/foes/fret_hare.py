"""
Fret Hare (worry and rush): a skinny, frazzled hare made of wound, fraying thread, all ears and wide
eyes, with loose ends sticking out everywhere and a mustard thread round its neck that keeps coming
undone. It dashes in zigzags and kicks. Plainly a thing of thread, not an animal. Painted by
paint_foes.py (`fret-hare`); AI-drafted, needs human review.

A pose is a dict of joints (REST, below) in cell pixels; knees and elbows are worked out from them, so
every move is a list of poses. Angles are in degrees, 0 pointing right and 90 up. A guide sheet: the
game's sheet is a smooth redraw (/smooth-foe).
"""

from __future__ import annotations

import math

from foe_engine import GY, Canvas, ball, curve, disc, flash, hexc, lerp, line, noise, poly, ramp, tube, union, wave01
from paint_foes import BOLT, spark

RUST = ramp('6e2018', 'a63a22', 'd75f33', 'f48d50', 'ffc088')
FAR = ramp('521620', '7c2a22', 'a84429', 'c8603a', 'dc8050')  # the limbs and ear on the far side
PALE = ramp('a8664c', 'd69a72', 'f2c89c', 'ffe6c0', 'fff6e0')  # cheeks, toes, tail
INNER = ramp('b8565a', 'e88a86', 'ffbcae')  # inside the ears
MUSTARD = ramp('8a5a10', 'c48c18', 'f0bc34', 'ffe27a')  # the neck thread
EDGE = hexc('32101a')
WHITE = ramp('d9c6c0', 'fff8ec')
INK = hexc('22101e')
MOUTH = ramp('5c1428', 'b8404a')
TOOTH = hexc('fff4d6')
DUST = ramp('a08462', 'c9ab82', 'e6cda4', 'f8ead0')
DUST_EDGE = hexc('6e543c')

P2 = tuple[float, float]


def polar(at: P2, deg: float, far: float) -> P2:
    a = math.radians(deg)
    return (at[0] + math.cos(a) * far, at[1] - math.sin(a) * far)


def between(a, b, k: float):
    """Two poses (or numbers, or points) mixed; words come from the nearer one."""
    if isinstance(a, dict):
        return {q: between(a[q], b[q], k) for q in a}
    if isinstance(a, tuple):
        return tuple(between(x, y, k) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and not isinstance(a, bool):
        return lerp(a, b, k)
    return a if k < 0.5 else b


def joint(a: P2, b: P2, l1: float, l2: float, side: int) -> P2:
    """The knee or elbow between a and b, on the given side of the line."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1e-6
    t = (d * d + l1 * l1 - l2 * l2) / (2 * d)
    if d >= l1 + l2:
        t = d * l1 / (l1 + l2)
    h = math.sqrt(max(0.0, l1 * l1 - t * t))
    return (a[0] + dx / d * t - side * dy / d * h, a[1] + dy / d * t + side * dx / d * h)


# ── Thread ─────────────────────────────────────────────────────────────────────────────────────


def turns(tones: list, tone: int, k: float, lay: float):
    """One pixel across a turn of thread: a dark groove, then a lit crown."""
    k = k % 1.0 * lay
    if k < 1.1:
        return tones[max(0, tone - 2)]
    return tones[min(len(tones) - 1, tone + 1)] if 2.0 <= k < 3.1 else None


def wound(c: Canvas, surf, tones: list, lay: float = 4.3, slant: float = 0.45, inner=None, band=None) -> None:
    """A limb wound round with thread. `band` (from, to) along it is mended with mustard."""

    def pick(x, y, tone, s, u):
        if inner and abs(u - 0.1) < 0.5 and s > 8:
            return inner[min(2, max(0, tone - 1))]
        t = s / lay + u * slant
        if band and band[0] <= math.floor(t) * lay < band[1]:
            return MUSTARD[max(0, min(3, tone - (1 if t % 1 * lay < 1.1 else 0)))]
        return turns(tones, tone, t, lay)

    c.solid(surf, tones, EDGE, pick=pick)


def skein(c: Canvas, surf, tones: list, cx: float, cy: float, r: float, turn: float = 0.0, lay: float = 4.2, lift: float = 0.0, seam: bool = True) -> None:
    """A ball of wound thread: three bundles of curved turns crossing each other."""

    def pick(x, y, tone, s, u):
        x, y = (x + 0.5 - cx) / r, (y + 0.5 - cy) / r
        ca, sa = math.cos(turn), math.sin(turn)
        x, y = x * ca - y * sa, x * sa + y * ca
        across = y + 0.35 * x * x
        other = x * 0.8 + y * 0.6 - 0.3 * (y - x) ** 2
        if other > 0.22:
            v = y * 0.85 - x * 0.55 + 0.3 * x * y
            rim = other < 0.22 + 1.2 / r
        elif across < -0.38:
            v = x + 0.45 * y
            rim = across > -0.38 - 1.2 / r
        else:
            v, rim = across, False
        return tones[max(0, tone - 2)] if rim else turns(tones, tone, v * r / lay, lay)

    c.solid(surf, tones, EDGE, pick=pick, lift=lift, seam=seam)


def loose(c: Canvas, at: P2, deg: float, size: float, curl: float, tone, fork: bool = False) -> None:
    """A loose end of thread: leaves at an angle and curls by `curl` degrees along its length."""
    pts, p, a = [at], at, deg
    for _ in range(4):
        p = polar(p, a, size / 4)
        p = (p[0], min(p[1], GY - 3.0))  # never under the ground
        a += curl / 3
        pts.append(p)
    c.put(curve(pts, 5), tone, EDGE)
    if fork:
        c.put(line(pts[-1], polar(pts[-1], a + 38, 3.4)), tone, EDGE)
        c.put(line(pts[-1], polar(pts[-1], a - 38, 3.4)), tone, EDGE)


# ── The hare ───────────────────────────────────────────────────────────────────────────────────

REST = dict(
    hip=(77.0, 93.0),
    chest=(69.0, 71.0),
    head=(57.0, 51.0),
    tilt=0.0,  # the head, turned; positive lifts its nose
    near=(76.0, 52.0),  # the near ear: which way it leaves the head, and which way its tip points
    far=(112.0, 118.0),
    ear=1.0,  # how long the ears are stretched
    foot=(75.0, 114.0, 180.0),  # the near heel, and which way its toes point
    foot2=(64.0, 113.0, 180.0),
    hand=(48.0, 76.0),
    hand2=(42.0, 74.0),
    tail=(90.0, 92.0),
    look=(-1.0, 0.0),  # the pupils, -1..1
    eyes='open',
    wide=1.0,
    gape=0.0,
    fray=0.0,  # how the loose ends swing, -1..1
    stand=0.0,  # how much they stand on end
    trail=(20.0, 15.0, -70.0),  # the neck thread's end: which way, how long, how it curls
)


def ear(c: Canvas, root: P2, way: tuple[float, float], size: float, tones, inner, fray: float) -> None:
    a, b = way
    size *= 0.86
    p1 = polar(root, a, 13 * size)
    p2 = polar(p1, lerp(a, b, 0.4), 13 * size)
    p3 = polar(p2, b, 11 * size)
    p4 = polar(p3, b, 5 * size)
    loose(c, polar(p3, b, 2), b + 32 + 12 * fray, 9, 50, tones[3])
    loose(c, polar(p3, b, 2), b - 28 + 12 * fray, 8, -60, tones[2])
    wound(c, tube([(*root, 3.2), (*p1, 5.4), (*p2, 6.0), (*p3, 3.9), (*p4, 1.2)]), tones, 4.3, 0.45, inner)


def leg(c: Canvas, hip: P2, foot, tones, toe_tones, near: bool) -> None:
    x, y, a = foot
    heel = (x, y)
    knee = joint(hip, heel, 17, 17, 1)
    if near:
        loose(c, knee, 165, 9, 60, tones[3])
    wound(c, tube([(*knee, 3.5), (*heel, 2.8)], 0), tones, band=(4, 12) if near else None)
    if near:
        loose(c, heel, 20, 8, -70, tones[2])
    toe = polar(heel, a, 19)
    wound(c, tube([(*heel, 3.0), (*polar(heel, a, 9), 3.6), (*toe, 4.3)]), tones)
    c.solid(ball(*polar(toe, a, 0.5), 4.4), toe_tones, EDGE)
    for q in (-1.3, 1.4):  # toes
        s = polar(toe, a + 90, q)
        c.put(line(polar(s, a, 2), polar(s, a, 4)), toe_tones[0], EDGE)
    r = 8.4 if near else 6.5  # the haunch, a ball of thread of its own
    wound(c, tube([(*hip, r), (*knee, 3.8)], 0), tones, 4.3, 0.6)
    skein(c, ball(*hip, r - 0.4), tones, *hip, r, 2.2, lift=0.12, seam=False)


def arm(c: Canvas, shoulder: P2, hand: P2, tones, paw, near: bool) -> None:
    elbow = joint(shoulder, hand, 13, 13, -1)
    if near:
        loose(c, elbow, -50, 8, 70, tones[3])
    wound(c, tube([(*shoulder, 3.5), (*elbow, 2.8), (*hand, 2.8)], 2), tones, band=(16, 20) if near else None)
    c.solid(ball(*hand, 4.1, 3.7), paw, EDGE)


def face(c: Canvas, at: P2, turn: float, p: dict) -> None:
    ca, sa = math.cos(turn), math.sin(turn)

    def h(x: float, y: float) -> P2:
        return (at[0] + x * ca + y * sa, at[1] - x * sa + y * ca)

    gape = p['gape']
    if gape > 0:
        jaw = h(-9, 12 + 5 * gape)
        c.solid(ball(*jaw, 5.5 + gape, 3.5 + 2.5 * gape), RUST, EDGE)
        c.put(disc(*h(-10, 11 + 4 * gape), 4.2 + gape, 1.5 + 4 * gape), MOUTH[0], EDGE)
        c.put(disc(*h(-9, 13 + 6 * gape), 2.8, 1.2 + 1.5 * gape), MOUTH[1])
    # Buck teeth, then the cheeks over them.
    tx, ty = h(-11.5, 12.5)
    tx, ty = round(tx), round(ty)
    c.put([(tx + i, ty + j) for i in range(5) for j in range(5)], TOOTH, EDGE)
    c.put([(tx + 2, ty + j) for j in range(5)], WHITE[0], EDGE)
    c.solid(ball(*h(-5, 9), 5.6, 4.6), PALE, EDGE)
    c.solid(ball(*h(-14, 8.5), 4.8, 4.2), PALE, EDGE)
    for dx, dy, a in ((-3, 9, -20), (-3, 11, -42)):  # whiskers: two stiff threads
        q = h(dx, dy)
        c.put(line(q, polar(q, a + math.degrees(turn), 12)), PALE[3], EDGE)
    c.solid(ball(*h(-11.5, 4.5), 3.1, 2.3), INNER, EDGE, bands=(0.2, 0.7))
    # Eyes too big for the head, one bigger than the other.
    for x, y, r, side in ((-14.5, -4.5, 6.2, -1), (-1.5, -5.0, 8.4, 1)):
        ex, ey = h(x, y)
        r *= p['wide']
        if p['eyes'] == 'shut':
            r *= 0.8
            c.solid(ball(ex, ey, r + 1, r + 1), RUST, EDGE)
            for dy in (-0.65, 0.65):
                pts = line((ex + side * r * 0.75, ey + dy * r * 0.8), (ex - side * r * 0.6, ey))
                c.put(pts + [(a, b + 1) for a, b in pts], INK, EDGE)
        else:
            c.put(disc(ex, ey, r + 1.1, r + 1.6), EDGE, EDGE)
            white = disc(ex, ey, r, r + 0.5)
            c.put(white, WHITE[1], EDGE)
            c.put([q for q in white if (q[0] - ex) * 0.5 + (q[1] - ey) > r * 0.62], WHITE[0], EDGE)
            lx, ly = p['look']
            pr = 2.0 if p['wide'] > 1.05 else 2.5
            px, py = ex + lx * (r - pr - 1.2), ey + ly * (r - pr - 1)
            c.put(disc(px, py, pr, pr + 0.4), INK, only=white)
            c.put([(px - 1, py - 1)], WHITE[1], only=white)
        # Worried brows: scraps of thread, high in the middle.
        lift = r + 3.5 + 12 * (p['wide'] - 1) if p['eyes'] != 'shut' else r + 1.5
        b1, b2 = (ex + side * 5.0, ey - lift + 2.6), (ex - side * 3.5, ey - lift - 1.6)
        pts = line(b1, b2)
        c.put(pts, MUSTARD[3], EDGE)
        c.put([(a, b + 1) for a, b in pts], MUSTARD[1], EDGE)


def hare(c: Canvas, p: dict, dx: float = 0.0, dy: float = 0.0) -> None:
    """The whole hare in one pose, moved by (dx, dy)."""
    p = {**REST, **p}

    def at(q) -> P2:
        return (q[0] + dx, q[1] + dy)

    hip, chest, head, tail = at(p['hip']), at(p['chest']), at(p['head']), at(p['tail'])
    foot, foot2 = (*at(p['foot']), p['foot'][2]), (*at(p['foot2']), p['foot2'][2])
    turn = math.radians(p['tilt'])
    fr, up = p['fray'], p['stand']
    ca, sa = math.cos(turn), math.sin(turn)

    def h(x: float, y: float) -> P2:
        return (head[0] + x * ca + y * sa, head[1] - x * sa + y * ca)

    spine = math.degrees(math.atan2(hip[1] - chest[1], chest[0] - hip[0]))
    back = spine - 90  # away from the back

    ear(c, h(-4, -9), p['far'], p['ear'], FAR, INNER[:1] * 2 + INNER[1:2], fr)
    arm(c, (chest[0] - 3, chest[1] + 2), at(p['hand2']), FAR, PALE[:4], False)
    leg(c, (hip[0] - 5, hip[1] - 1), foot2, FAR, PALE[:4], False)
    # The tail: a pompom of cut ends.
    for i in range(7):
        loose(c, tail, back - 70 + i * 26 + 8 * fr, 9 + 2 * (i % 2), 15, PALE[1 + i % 3])
    c.solid(ball(*tail, 5.6), PALE, EDGE)
    # Loose ends down the back.
    mid = (lerp(chest[0], hip[0], 0.5), lerp(chest[1], hip[1], 0.5))
    for i, (q, size) in enumerate((((chest), 15), (mid, 16), (hip, 16))):
        loose(c, q, back + (20 - 22 * i) * (1 - 0.5 * up) + 14 * fr, size + 3 * up, (-70, 60, -80)[i] * (1 - 0.7 * up), RUST[3 - i % 2])
    # The neck thread's trailing end.
    way, size, curl = p['trail']
    if size > 0:
        loose(c, chest, way + 10 * fr, size + 6, curl, MUSTARD[2], True)
    # A narrow body, wound tight in the middle.
    bx, by = polar(mid, back, 2.5)
    wound(c, tube([(*hip, 8.6), (bx, by, 6.0), (*chest, 7.0)]), RUST, 4.3, 0.6, band=(17, 21))
    wound(c, tube([(*chest, 4.6), (*h(4, 7), 4.2)], 0), RUST)
    leg(c, hip, foot, RUST, PALE, True)
    for k in (0.0, 3.4):  # two turns of mustard round the neck
        n = (lerp(chest[0], head[0], 0.18), lerp(chest[1], head[1], 0.18) + k)
        side = spine - 90
        a, b = polar(n, side, 7.2), polar(n, side + 180, 7.2)
        c.solid(tube([(*a, 1.7), (n[0], n[1] + 2.0, 1.9), (*b, 1.7)]), MUSTARD, EDGE, bands=(0.2, 0.5, 0.85))
    ear(c, h(3, -9), p['near'], p['ear'], RUST, INNER, fr)
    for i, (x, a) in enumerate(((-3, 125), (4, 62), (9, 34), (12, 4))):  # the tuft, and wisps behind
        loose(c, h(x, 2 if i == 3 else -8), a + p['tilt'] + 12 * fr, 12 + 3 * up, (50, -80, 60, -70)[i] * (1 - 0.7 * up), RUST[3 - i % 2])
    skein(c, ball(*head, 13.5, 12.5), RUST, *head, 13.5, turn, lift=0.16)
    face(c, head, turn, p)
    arm(c, (chest[0] + 1, chest[1] + 3), at(p['hand']), RUST, PALE, True)


# ── Effects ────────────────────────────────────────────────────────────────────────────────────


def puff(c: Canvas, x: float, y: float, r: float) -> None:
    if r > 0.9:
        c.solid(ball(x, y, r), DUST, DUST_EDGE, bands=(0.2, 0.5, 0.85), seam=False)


def scraps(c: Canvas, cx: float, cy: float, far: float, n: int, salt: int, size: float = 6.0) -> None:
    """Bits of thread flying out."""
    for i in range(n):
        a = 360 * (i + 0.5 * noise(i, 1, salt)) / n
        q = polar((cx, cy), a, far * (0.8 + 0.4 * noise(i, 2, salt)))
        if not (10 < q[0] < 117 and 10 < q[1] < GY - 9):
            continue
        loose(c, q, a + 60 * (noise(i, 3, salt) - 0.5), size, 90 if i % 2 else -90, (MUSTARD[2], RUST[3])[i % 2])


def finish(c: Canvas):
    c.outline()
    return c.image()


# ── Poses ──────────────────────────────────────────────────────────────────────────────────────

CROUCH = {**REST, **dict(
    hip=(82.0, 99.0), chest=(64.0, 90.0), head=(50.0, 74.0), near=(40.0, 18.0), far=(66.0, 42.0),
    foot=(80.0, 114.0, 180.0), foot2=(70.0, 113.0, 180.0), hand=(47.0, 109.0), hand2=(40.0, 108.0), tail=(94.0, 97.0),
)}


def idle(f: int):
    c = Canvas()
    a, b = wave01(f, 8), wave01(f, 8, -0.2)
    tap = (0, 24, 0, 24, 0, 24, 0, 0)[f]  # the near foot, drumming
    near = ((76, 52), (76, 50), (70, 28), (80, 62), (76, 52), (76, 52), (75, 50), (77, 54))[f]
    far = ((112, 118), (112, 118), (112, 119), (112, 118), (113, 120), (120, 150), (108, 106), (112, 118))[f]
    look = ((-1, 0), (-1, 0.1), (-1, 0), (0.9, 0), (1, -0.1), (1, 0), (-0.1, -0.9), (-1, -0.2))[f]
    wring = (1, -1)[f % 2] * 1.3
    hare(c, dict(
        hip=(77, 93 + 0.6 * a), chest=(69, 71 + 1.3 * a), head=(57 + 0.6 * b, 51 + 2 * a), tilt=2 * b,
        near=near, far=far, foot=(75, 114, 180 - tap), hand=(47 + wring, 76 + a), hand2=(42 - wring, 73 + a),
        look=look, fray=b, tail=(90, 92 + 0.6 * a), trail=(18, 16, -70 + 14 * b),
    ))
    return finish(c)


def attack(f: int):
    c = Canvas()
    # The zigzag it ran, left hanging behind it as a thread.
    zig = [(122, 113), (109, 64), (113, 111), (97, 72), (92, 104)]
    for a, b in {2: zip(zig[:2], zig[1:3]), 3: zip(zig[:3], zig[1:4]), 4: zip(zig, zig[1:]), 5: zip(zig[2:], zig[3:])}.get(f, ()):
        for k in (0, 1, 2):
            c.put(line((a[0] + k, a[1]), (b[0] + k, b[1])), MUSTARD[(3, 2, 1)[k]], EDGE)
    poses = (
        {**between(REST, CROUCH, 0.6), 'look': (-1.0, 0.2)},
        {**CROUCH, **dict(hip=(88, 95), chest=(72, 93), head=(57, 81), tilt=-6, near=(20, 2), far=(38, 14), look=(-1, 0), wide=1.1,
                          foot=(86, 114, 180), foot2=(76, 113, 180), hand=(55, 111), hand2=(48, 110), tail=(99, 89), stand=0.4)},
        dict(hip=(80, 84), chest=(56, 80), head=(38, 70), tilt=4, near=(18, 4), far=(32, 16), foot=(104, 92, 300), foot2=(96, 94, 290),
             hand=(34, 92), hand2=(26, 88), tail=(90, 76), look=(-1, 0), wide=1.12, gape=0.3, stand=1, fray=0.4, trail=(-5, 20, 30)),
        dict(hip=(64, 89), chest=(72, 70), head=(65, 51), tilt=10, near=(60, 30), far=(86, 62), foot=(54, 102, 150), foot2=(46, 96, 145),
             hand=(56, 78), hand2=(50, 74), tail=(78, 96), look=(-1, 0.3), wide=1.15, gape=0.6, stand=1, trail=(10, 20, 40)),
        dict(hip=(68, 87), chest=(86, 74), head=(85, 51), tilt=-8, near=(52, 20), far=(80, 48), foot=(34, 84, 112), foot2=(33, 70, 116),
             hand=(74, 94), hand2=(66, 66), tail=(80, 101), look=(-1, 0.4), wide=1.18, gape=1.0, stand=1, trail=(0, 16, 50)),
        dict(hip=(70, 90), chest=(84, 73), head=(79, 51), tilt=-4, near=(66, 60), far=(96, 100), foot=(46, 98, 140), foot2=(42, 90, 140),
             hand=(68, 88), hand2=(62, 78), tail=(83, 102), look=(-1, 0.3), wide=1.1, gape=0.5, stand=0.6),
        {**between(REST, CROUCH, 0.75), 'near': (80.0, 110.0), 'far': (116.0, 150.0), 'look': (0.9, 0.0)},
        {**between(REST, CROUCH, 0.2), 'look': (-1.0, 0.0)},
    )
    if f == 1:
        for x, y, r in ((106, 117, 3.5), (113, 114, 2.6)):
            puff(c, x, y, r)
    if f == 6:
        for x, r in ((46, 3.2), (104, 3.0)):
            puff(c, x, 117, r)
    hare(c, poses[f])
    c.outline()
    if f == 4:  # the kick lands
        star = [polar((14, 76), 90 - i * 22.5, (11, 3.6, 7, 3.6)[i % 4]) for i in range(16)]
        c.put([q for q in poly(star) if q not in c.px], BOLT[2], BOLT[0])
        c.put([q for q in disc(14, 76, 3.2) if c.px.get(q) == BOLT[2]], BOLT[3], BOLT[0])
        c.outline()
        for x, y, big in ((20, 55, True), (7, 60, False), (8, 93, True), (22, 96, False)):
            spark(c, x, y, big)
    return c.image()


def hurt(f: int):
    c = Canvas()
    k = (1.0, 0.8, 0.5, 0.15)[f]
    knocked = {**REST, **dict(
        hip=(76, 95), chest=(80, 73), head=(76, 53), tilt=16, near=(30, -25), far=(58, 10), foot=(66, 113, 160), foot2=(56, 112, 165),
        hand=(60, 66), hand2=(54, 72), tail=(88, 98), eyes='shut', gape=0.8, stand=1, fray=0.6, trail=(20, 15, 60))}
    p = between({**REST, **dict(eyes='shut', gape=0.3)}, knocked, k)
    scraps(c, 68, 62, 46 + 4 * f, 6 - f, 4, 6.5 - f)
    hare(c, {**p, 'eyes': 'shut'})
    c.outline()
    im = c.image()
    return flash(im, 0.55) if f == 0 else im


def move(f: int):
    """Low, quick bounds: gathered with its feet under it, then stretched out flat."""
    c = Canvas()
    t = f / 8

    def step(x: float, reach: float, high: float, phase: float) -> P2:
        a = (t + phase) * math.tau
        return (x + reach * math.cos(a), 114 - high * max(0.0, math.sin(a)))

    out = math.cos((t + 0.1) * math.tau)  # 1 stretched out, -1 gathered
    lift = 4 + 4 * out
    b = wave01(f, 8, 0.1)
    hx, hy = 82 + 3 * out, 96 - lift + 3 * b
    sx, sy = 56 - 4 * out, 92 - lift - 3 * b
    x1, y1 = step(hx + 2, 20, 12, 0.1)
    x2, y2 = step(hx - 5, 20, 12, 0.17)
    f1, f2 = step(sx - 5, 17, 12, 0.4), step(sx - 10, 17, 12, 0.47)
    slope1, slope2 = (math.degrees(math.asin((114 - y) / 19)) * 0.9 for y in (y1, y2))
    for i in range(3):  # dust from where it pushed off, drifting away behind
        k = (t + i / 3 + 0.2) % 1
        puff(c, 92 + 26 * k, 117 - 5 * k, 3.6 * (1 - k))
    hare(c, dict(
        hip=(hx, hy), chest=(sx, sy), head=(sx - 15, sy - 14 + 1.5 * b), tilt=4 * b,
        near=(30 + 14 * b, 8 - 16 * b), far=(46 + 12 * b, 22 - 14 * b), foot=(x1, y1, 180 + slope1), foot2=(x2, y2, 180 + slope2),
        hand=f1, hand2=f2, tail=(hx + 11, hy - 6), look=(-1, 0.0), fray=b * 0.8, stand=0.5, trail=(18 + 12 * b, 20, -30 - 30 * b),
    ))
    return finish(c)


def tangle(c: Canvas, cx: float, cy: float, size: float, turn: float) -> None:
    """A puff of loose threads, all loops and curls, to hide behind."""
    for i in range(15):
        a = i / 14 * 220 - 20 + 6 * math.sin(turn + i * 2)
        loose(c, polar((cx, cy), a, 15 * size), a, 15 * size, 110 if i % 2 else -110, (MUSTARD[2], RUST[3], PALE[2])[i % 3])
    heap = [ball(cx + x * size, min(cy + y * size, GY - 1 - q * size), q * size) for x, y, q in ((-12, 5, 10), (12, 5, 11), (-5, -6, 11), (7, -7, 10), (0, 7, 11))]
    c.solid(union(*heap), FAR[:3], EDGE, bands=(0.3, 0.75))
    # Loops of thread lying every way over the heap, lit ones on top.
    for i in range(24):
        a = i * 2.4 + 0.12 * math.sin(turn + i)
        far = 17 * math.sqrt((23 - i) / 24) * size
        x, y = cx + math.cos(a) * far * 1.05, cy + 1 + math.sin(a) * far * 0.85
        q, lean = (4.5 + 3 * noise(i, 4, 1)) * max(0.7, size), noise(i, 6, 1) * math.tau
        y = min(y, GY - 4 - q)
        pts = [(x + math.cos(t) * q * math.cos(lean) - math.sin(t) * q * 0.6 * math.sin(lean),
                y + math.cos(t) * q * math.sin(lean) + math.sin(t) * q * 0.6 * math.cos(lean)) for t in (k * 0.72 + lean * 3 for k in range(9))]
        path = curve(pts, 3)
        tones = (MUSTARD[1:], RUST[2:], PALE[1:4], MUSTARD[1:])[i % 4]
        c.put([(u + 1, v + 1) for u, v in path], EDGE, EDGE)
        c.put([(u, v + 1) for u, v in path], tones[0], EDGE)
        c.put(path, tones[1 if y > cy else 2], EDGE)


def guard(f: int):
    """Springs aside and hides behind a puff of its own loose threads."""
    c = Canvas()
    hid = {**CROUCH, **dict(hip=(95, 101), chest=(83, 90), head=(71, 71), near=(64, 30), far=(92, 112), foot=(92, 114, 180),
                            foot2=(82, 113, 180), hand=(66, 92), hand2=(57, 91), tail=(106, 99), look=(-1, 0.1), wide=1.1, stand=0.5)}
    if f == 0:
        hare(c, {**between(REST, CROUCH, 0.7), 'near': (84, 76), 'far': (106, 110), 'wide': 1.12, 'stand': 0.6})
    elif f == 1:
        hare(c, dict(hip=(92, 82), chest=(82, 62), head=(70, 46), tilt=4, near=(128, 165), far=(146, 185), foot=(76, 101, 215), foot2=(68, 96, 215),
                     hand=(60, 64), hand2=(56, 58), tail=(104, 84), look=(-1, 0.5), wide=1.15, gape=0.4, stand=1, trail=(50, 14, 50)))
        tangle(c, 42, 104, 0.6, 0)
        scraps(c, 42, 98, 24, 7, 2)
    elif f == 2:
        hare(c, {**hid, 'eyes': 'shut', 'gape': 0.0, 'near': (30, 4), 'far': (70, 60)}, dy=2)
        tangle(c, 52, 98, 1.0, 0)
        scraps(c, 46, 94, 35, 6, 5, 5)
    elif f < 6:
        w = (f - 3) / 3 * math.tau
        shake = (-1, 1, 0)[f - 3]
        hare(c, {**hid, 'near': (64 + 4 * math.sin(w), 30 + 10 * math.sin(w)), 'far': (92, 112 - 10 * math.sin(w)),
                 'look': ((-1, 0.1), (-0.6, -0.2), (-1, 0.3))[f - 3], 'fray': math.sin(w)}, dx=shake)
        tangle(c, 52, 97, 1.1, w)
    else:
        k = (0.45, 0.85)[f - 6]
        hare(c, {**between(hid, REST, k), 'look': (-1, 0), 'wide': 1.05})
        if f == 6:
            tangle(c, 46, 106, 0.55, 0)
        scraps(c, 42, 106 - 2 * (f == 7), 20 + 5 * (f - 6), 6 - 2 * (f - 6), 7, 5)
    return finish(c)


def trick(f: int):
    """Drums its feet until the ground shakes, and the dust runs at the hero."""
    c = Canvas()
    up = dict(hip=(78, 90), chest=(72, 70), head=(60, 52), hand=(54, 66), hand2=(44, 62), look=(-0.6, 0.9), wide=1.08, stand=0.6)
    lifted, down = (68, 98, 168), (76, 114, 180)
    poses = (
        {**between(REST, CROUCH, 0.3), 'look': (-0.4, 1)},
        {**up, 'foot': lifted, 'foot2': (64, 113, 180), 'near': (84, 70), 'far': (110, 120)},
        {**up, 'foot': down, 'foot2': (57, 97, 168), 'near': (68, 40), 'far': (104, 100), 'head': (60, 54)},
        {**up, 'hip': (78, 80), 'chest': (74, 62), 'head': (64, 46), 'foot': (70, 98, 172), 'foot2': (60, 95, 172), 'near': (50, 10), 'far': (72, 30),
         'hand': (56, 64), 'hand2': (48, 62), 'gape': 0.5, 'wide': 1.15, 'stand': 1, 'tail': (90, 79), 'look': (-1, 0.5)},
        {**up, 'hip': (80, 97), 'chest': (73, 78), 'head': (62, 61), 'foot': (78, 114, 180), 'foot2': (68, 113, 180), 'near': (96, 104), 'far': (118, 134),
         'hand': (54, 90), 'hand2': (46, 88), 'gape': 1, 'wide': 1.18, 'stand': 1, 'tail': (92, 97), 'look': (-1, 0.2)},
        {**up, 'hip': (79, 95), 'chest': (71, 75), 'head': (60, 57), 'foot2': (64, 113, 180), 'foot': (75, 114, 160), 'near': (72, 40), 'far': (108, 112), 'gape': 0.5, 'tail': (91, 95), 'look': (-1, 0.1)},
        {**between(REST, CROUCH, 0.2), 'look': (-1, 0.1)},
        {**REST, 'look': (-1, 0)},
    )
    hare(c, poses[f], dx=(0, 1, -1, 0, 0, 1, 0, 0)[f])
    if f in (1, 2, 3):  # grit jumping off the ground
        for i in range(4 + f):
            x = 34 + i * 12 + 3 * f
            y = 117 - (3 + 7 * noise(i, f, 3))
            c.put(disc(x, y, 1.2), DUST[1 + i % 2], DUST_EDGE)
        for x, r in ((98, 2 + f * 0.6), (42 - f, 2 + f * 0.7)):
            puff(c, x, 118 - r, r)
        for x, y in {1: ((44, 104),), 2: ((36, 104),), 3: ((38, 106), (52, 110))}[f]:  # the blur under a lifted foot
            for k in (0, 5):
                c.put(line((x + 2, y + k), (x + 10, y + k + 1)), PALE[3], RUST[1])
    runs = {4: ((44, 6.5), (35, 9), (24, 7), (15, 4.5), (100, 5)), 5: ((38, 4), (29, 6.5), (18, 9), (9, 6)), 6: ((24, 3), (14, 5), (7, 3.5)), 7: ()}
    for x, r in runs.get(f, ()):
        puff(c, x, GY - 1 - r * 0.85, r)
    if f in (4, 5):
        for i in range(5):
            x = 40 - i * 7 - 4 * (f - 4)
            c.put(disc(x, 98 - 10 * noise(i, f, 9), 1.3), DUST[1 + i % 2], DUST_EDGE)
    return finish(c)


EXTRAS = {'move': move, 'guard': guard, 'trick': trick}


def frame(state: str, f: int):
    return {'idle': idle, 'attack': attack, 'hurt': hurt}[state](f)
