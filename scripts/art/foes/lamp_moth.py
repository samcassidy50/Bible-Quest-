"""
Lamp Moth (forgetting and ignoring the truth): a big dusty moth, its wings like old blank pages with
worn edges, that flutters round lights to put them out. It beats up a cloud of grey dust, and when
beaten the dust falls off it and the small light it had smothered glows again. Painted by
paint_foes.py (`lamp-moth`); AI-drafted, needs human review.

Each wing is drawn flat in its own coordinates (`s` runs from root to tip, `t` from the leading edge
back, both in wing lengths) and then turned, narrowed and bent into place, so its markings stay put
as it beats. A wing's `lift` is 1 straight up, 0 out to the side, -1 down.
"""

from __future__ import annotations

import math

from PIL import Image

from foe_engine import GY, Canvas, ball, curve, disc, fine, flash, hexc, lerp, noise, poly, polyline, ramp, spline, tube, union
from paint_foes import FRAMES

PAGE = ramp('8c6636', 'b98f52', 'dcbb7c', 'efd9a4', 'faf0cf')
FAR_PAGE = ramp('745430', '9a7646', 'bf9c64', 'd6ba84', 'e6d2a2')
STAIN = ramp('5e4024', '7e5830')  # the worn brown margin and the eyespots
FAR_STAIN = ramp('4e3520', '6a4a2a')
PAGE_EDGE = hexc('3a2718')
FUR = ramp('4b3f42', '6c5d5c', '8f7f78', 'b2a296', 'd3c6b6')
RUFF = ramp('8f8078', 'b8aa9c', 'd9cfc0', 'f0e9dc', 'fffdf6')
EDGE = hexc('271d20')
FEATHER = ramp('54362a', '7c5038', 'a8744c')
EYE = ramp('c8641a', 'ffb52e', 'ffe58a')
PUPIL = hexc('1c1216')
MAW = ramp('4a1a26', '8a3440')
DUST = ramp('77757e', '9f9da6', 'c6c4cb', 'e6e5ea')
DUST_EDGE = hexc('53515c')
LIGHT = ramp('f08a1c', 'ffc63a', 'ffee9a', 'fffdf0')

Pt = tuple[float, float]


class At:
    """A place to hang parts: a centre, a turn (positive tips the head forward, to the left) and a scale."""

    def __init__(self, x: float, y: float, ang: float = 0.0, k: float = 1.0) -> None:
        self.x, self.y, self.ang, self.k = x, y, ang, k
        self.c, self.s = math.cos(ang), math.sin(ang)

    def __call__(self, u: float, v: float) -> Pt:
        u, v = u * self.k, v * self.k
        return (self.x + u * self.c + v * self.s, self.y - u * self.s + v * self.c)

    def sub(self, u: float, v: float, ang: float = 0.0) -> 'At':
        x, y = self(u, v)
        return At(x, y, self.ang + ang, self.k)


# ── Wings ──────────────────────────────────────────────────────────────────────────────────────


def _worn(front: list[Pt], margin: list[Pt], back: list[Pt], scallops: int, tears: tuple[int, ...]) -> tuple[list[Pt], list[Pt]]:
    """A wing outline whose outer margin is scalloped, with a few small tears. Returns (outline, margin)."""
    m = spline(margin, 12)
    out: list[Pt] = []
    for i, (x, y) in enumerate(m):
        p = i / (len(m) - 1) * scallops
        dip = 0.022 * (1 - abs(math.sin(p * math.pi)))
        if int(p) in tears and 0.35 < p % 1 < 0.65:
            dip = 0.085
        r = math.hypot(x, y)
        out.append((x * (1 - dip / r), y * (1 - dip / r)))
    return spline(front, 8) + out + spline(back, 8), out


FORE = _worn([(0, -0.05), (0.3, -0.17), (0.62, -0.25), (0.86, -0.27)],
             [(1.0, -0.15), (0.99, 0.0), (0.93, 0.18), (0.83, 0.35), (0.7, 0.45)],
             [(0.62, 0.45), (0.4, 0.34), (0.18, 0.17), (0, 0.07)], 6, (2,))
HIND = _worn([(0, -0.08), (0.25, -0.24), (0.52, -0.31)],
             [(0.72, -0.24), (0.86, -0.04), (0.85, 0.18), (0.71, 0.38), (0.5, 0.48)],
             [(0.36, 0.46), (0.16, 0.28), (0, 0.1)], 6, (3,))
# Where the veins point (radians from the wing's own line) and the eyespot (s, t, radius).
FORE_LOOK = ((-0.19, -0.04, 0.12, 0.29, 0.47), (0.62, -0.02, 0.115))
HIND_LOOK = ((-0.38, -0.12, 0.14, 0.42, 0.7), (0.53, 0.06, 0.1))


def _gap(p: Pt, path: list[Pt]) -> float:
    """How far a point is from a path."""
    best = 9.0
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy or 1e-9)))
        best = min(best, math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy))
    return best


def paint_wing(c: Canvas, root: Pt, deg: float, length: float, width: float, bend: float, fore: bool, far: bool, shade: int = 0) -> None:
    """
    One wing from its root. `deg` is its angle (0 out to its own side, -90 straight up), `width`
    narrows it as it turns edge-on, `bend` curls the tip (positive: downward).
    """
    outline, margin = FORE if fore else HIND
    veins, spot = FORE_LOOK if fore else HIND_LOOK
    tones, stain = (FAR_PAGE, FAR_STAIN) if far else (PAGE, STAIN)
    flip = -1 if far else 1
    a0 = math.radians(deg)

    def put(s: float, t: float) -> Pt:
        a = a0 + bend * s
        x, y = s * length, t * length * width
        return (root[0] + flip * (x * math.cos(a) - y * math.sin(a)), root[1] + x * math.sin(a) + y * math.cos(a))

    def back(x: float, y: float) -> Pt:
        dx, dy = flip * (x - root[0]), y - root[1]
        s = math.hypot(dx, dy) / length
        for _ in range(6):
            a = a0 + bend * s
            s = (dx * math.cos(a) + dy * math.sin(a)) / length
        a = a0 + bend * s
        return s, (-dx * math.sin(a) + dy * math.cos(a)) / (length * width)

    shape = poly([put(*q) for q in outline])
    for x, y in shape:
        s, t = back(x + 0.5, y + 0.5)
        r = math.hypot(s, t)
        gap = _gap((s, t), margin)
        wob = 0.018 * math.sin(math.atan2(t, s) * 17)
        tone = 1 if r < 0.2 else 2 if r < 0.36 else 3
        if tone == 3 and 0.42 + wob < r < 0.72 and t < 0.16:
            tone = 4
        if gap < 0.16 + wob:
            tone = 2
        d = math.hypot(s - spot[0], t - spot[1])
        phi = math.atan2(t, s)
        if any(abs(phi - v) * r * length < 0.55 for v in veins) and 0.16 < r and gap > 0.1:
            tone -= 1
        col = tones[max(0, tone - shade)]
        if gap < 0.075 + wob:
            col = stain[1]
        if gap < 0.03:
            col = tones[1]
        if d < spot[2] * 0.42:
            col = stain[0]
        elif d < spot[2] * 0.72:
            col = tones[max(0, 3 - shade)]
        elif d < spot[2]:
            col = stain[1]
        c.px[(x, y)] = col
        c.edge[(x, y)] = PAGE_EDGE
    # The wing's own outline where it lies over another one.
    for x, y in shape:
        if any(q not in shape and q in c.px for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
            c.px[(x, y)] = PAGE_EDGE
    if fore:
        # The tip is dog-eared, like the corner of a page.
        ear = [put(0.83, -0.28), put(1.0, -0.09), put(0.8, -0.05)]
        c.tint(polyline([put(0.81, -0.26), put(0.775, -0.02), put(0.98, -0.05)]), tones[1])
        c.put(poly(ear), tones[4], PAGE_EDGE)
        c.put(polyline([ear[0], ear[2], ear[1]]), PAGE_EDGE, PAGE_EDGE)


def wing_pair(c: Canvas, at: At, far: bool, lift: float, lag: float, bend: float, size: float = 1.0, level: bool = False) -> None:
    """The hind wing and then the fore wing of one side; `lag` is the hind wing's own lift."""
    length = (49.0 if far else 57.0) * at.k * size
    root = at(-3, -3) if far else at(5, -4)
    turn = 0.0 if level else math.degrees(at.ang) * (1 if far else -1)

    def deg(u: float) -> float:
        return -26 - 44 * u if u > 0 else -26 - 50 * u

    paint_wing(c, (root[0], root[1] + 5 * at.k), deg(lag) + 58 + (-8 if lag > 0 else 18) * lag + turn, length * 0.86, 1 - 0.16 * abs(lag), bend, False, far, 1 if lift < -0.3 else 0)
    paint_wing(c, root, deg(lift) + turn, length, 1 - 0.2 * abs(lift), bend, True, far, 1 if lift < -0.3 else 0)


# ── Body ───────────────────────────────────────────────────────────────────────────────────────


def tuft(at: At, u: float, v: float, a: float, ln: float, r: float):
    """One pointed lock of fur, pointing at angle `a`."""
    x, y = at(u, v)
    a -= at.ang
    ln, r = ln * at.k, r * at.k
    return tube([(x, y, r), (x + math.cos(a) * ln * 0.6, y + math.sin(a) * ln * 0.6, r * 0.7), (x + math.cos(a + 0.25) * ln, y + math.sin(a + 0.25) * ln, 0.5)], smooth=2)


def antenna(c: Canvas, at: At, pts: list[Pt], w: float) -> None:
    """A feathery antenna: a leaf shape with combed edges and a dark spine."""
    path = spline([at(*p) for p in pts], 8)
    n = len(path) - 1
    left, right = [], []
    for i, (x, y) in enumerate(path):
        x0, y0 = path[max(0, i - 1)]
        x1, y1 = path[min(n, i + 1)]
        ln = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / ln, (x1 - x0) / ln
        tx, ty = (x1 - x0) / ln, (y1 - y0) / ln
        t = i / n
        r = w * at.k * min(1.0, t * 4) * (1 - t) ** 0.55
        if i % 3 == 0:
            r *= 0.4  # the gaps of the comb
        left.append((x + nx * r + tx * r * 0.5, y + ny * r + ty * r * 0.5))
        right.append((x - nx * r + tx * r * 0.5, y - ny * r + ty * r * 0.5))
    leaf = poly(left + right[::-1])
    c.put(fine((px + a, py + b) for px, py in leaf for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (px + a, py + b) in c.px), EDGE, EDGE)
    c.put(leaf, FEATHER[2], EDGE)
    for i in range(3, n, 3):
        c.tint(polyline([left[i], path[i], right[i]]), FEATHER[1])
    c.put(polyline(path), FEATHER[0], EDGE)


def paint_eye(c: Canvas, at: At, u: float, v: float, r: float, mode: str, look: Pt, far: bool) -> None:
    """A big round lamp-coloured eye: dull (half shut), wide or shut."""
    x, y = at(u, v)
    r *= at.k
    if mode == 'shut':
        # Screwed up tight: > <
        q = r * 0.7
        side = 1 if far else -1
        pts = polyline([(x - side * q, y - q * 0.8), (x + side * q, y + 0.5), (x - side * q, y + q * 0.8 + 1)])
        c.put(pts + [(p[0], p[1] + 1) for p in pts], EDGE, EDGE)
        return
    c.put(disc(x, y, r + 1), EDGE, EDGE)
    eye = disc(x, y, r)
    c.put(eye, EYE[1], EDGE)
    c.put(fine(p for p in eye if p[1] > y + r * 0.35), EYE[0], EDGE)
    pr = r * (0.36 if mode == 'wide' else 0.52)
    px, py = x + look[0] * r * 0.4, y + look[1] * r * 0.4
    c.put(fine(p for p in disc(px, py, pr) if p in eye), PUPIL, EDGE)
    c.put([(int(px - pr * 0.6), int(py - pr * 0.7))], LIGHT[3], EDGE)
    drop = -0.12 if mode == 'dull' else -0.72
    slope = (-0.12 if far else 0.12) if mode == 'dull' else (0.5 if far else -0.5)
    lid = {p for p in eye if p[1] + 0.5 < y + r * (drop + slope * (p[0] - x) / r * (-1 if mode == 'dull' else -1))}
    c.put(fine(lid), FUR[3], EDGE)
    c.put(fine(p for p in lid if (p[0], p[1] + 1) in eye and (p[0], p[1] + 1) not in lid), EDGE, EDGE)


def paint_moth(
    c: Canvas,
    x: float = 62.0,
    y: float = 62.0,
    ang: float = 0.0,
    k: float = 1.0,
    lift: float = 0.0,
    lag: float | None = None,
    far_lift: float | None = None,
    bend: tuple[float, float] = (0.0, 0.0),
    span: float = 1.0,
    level: bool = False,
    nod: float = 0.0,
    eye: str = 'dull',
    look: Pt = (-0.7, 0.3),
    gape: float = 0.0,
    sway: float = 0.0,
    curl: float = 0.0,
    ears: float = 0.0,
    sx: float = 1.0,
) -> At:
    """
    `lift`/`lag` set the fore and hind wings, `bend` curls the (near, far) wing tips, `nod` turns the
    head, `sway` swings the legs and tail, `curl` tucks the tail, `ears` lays the antennae back,
    `level` keeps the wings from turning with the body.
    Returns the head.
    """
    B = At(x, y, ang, k)
    lag = lift if lag is None else lag
    fl = lift if far_lift is None else far_lift
    wing_pair(c, B, True, fl, lag + fl - lift, bend[1], span, level)
    wing_pair(c, B, False, lift, lag, bend[0], span, level)
    H = B.sub(-9, -17, nod)

    # ── Tail: fat, ringed and furry, hanging down behind.
    tail = [(1, 6), (6 + sway * 0.5, 17), (11 + sway * 1.2 - 4 * curl, 28), (11 + sway * 2 - 12 * curl, 38 - 2 * curl)]
    rad = (10.5 * sx, 11 * sx, 8.5 * sx, 3)
    for i in range(2, 7):  # locks along both sides, under the tail
        t = i / 7 * 3
        j = min(2, int(t))
        u, v = lerp(tail[j][0], tail[j + 1][0], t - j), lerp(tail[j][1], tail[j + 1][1], t - j)
        r = lerp(rad[j], rad[j + 1], t - j)
        for side in (-1, 1):
            c.solid(tuft(B, u + side * r * 0.72, v, math.pi / 2 - side * 0.6 - 0.12, 8, 3.4), FUR, EDGE, seam=False)

    def rings(px: int, py: int, tone: int, s: float, u: float):
        return FUR[max(0, tone - 2)] if (s / k + 1.5 * u * u) % 8.5 < 3 and s > 6 * k else None

    c.solid(tube([(*B(*p), r * k) for p, r in zip(tail, rad)]), FUR, EDGE, pick=rings, lift=0.06)

    # ── Legs: thin and dangling.
    for u, v, du, dv in ((-7, 5, -13, 9), (-5, 8, -11, 13), (-1, 11, -9, 17)):
        a, b, e = B(u, v), B(u + du * 0.75 + sway * 0.4, v + dv * 0.35), B(u + du * 0.65 + sway, v + dv)
        c.solid(tube([(*a, 1.7 * k), (*b, 1.4 * k), (*e, 0.9 * k)], smooth=0), FUR[1:4], EDGE, bands=(0.2, 0.7))

    # ── Chest, then the pale ruff of long fur round its neck.
    c.solid(union(ball(*B(0, 1), 12 * k * sx, 12 * k), *(tuft(B, 7 * math.cos(a), 1 + 7 * math.sin(a), a, 9, 3) for a in (0.1, 0.6, 1.1, 1.6, 2.1, 2.6))), FUR, EDGE, lift=0.05, seam=FUR[0])
    for row, (n, ln, r) in enumerate(((8, 11, 3.6), (6, 8, 3.4))):
        for i in range(n):
            a = lerp(-0.25, math.pi + 0.3, i / (n - 1))
            c.solid(tuft(B, -4 + (9 - 2 * row) * math.cos(a), -9 + (5 - 1.5 * row) * math.sin(a), a, ln, r), RUFF, EDGE if row == 0 else RUFF[0], seam=RUFF[0], lift=0.05)

    # ── Head.
    e = ears
    antenna(c, H, [(-6, -8), (-12 + 4 * e, -17 + e), (-20 + 14 * e, -23 + 4 * e), (-29 + 26 * e, -23 + 2 * e)], 5.2)
    c.solid(union(ball(*H(0, 0), 12 * k, 10.8 * k), *(tuft(H, u, -7, a, 6.5, 2.6) for u, a in ((-3, -1.9), (1, -1.6), (5, -1.2))), tuft(H, 9, 0, 0.5, 6, 3), tuft(H, 8, 5, 0.9, 6, 3)), FUR, EDGE, lift=0.12)
    antenna(c, H, [(4, -9), (7 + 5 * e, -19 + 2 * e), (15 + 6 * e, -26 + 8 * e), (25 + 2 * e, -26 + 14 * e)], 5.8)
    paint_eye(c, H, -7.4 if eye == 'shut' else -8.2, -0.5, 3.9, eye, look, True)
    paint_eye(c, H, 1.8, -0.8, 5.2, eye, look, False)
    if gape > 0:
        mx, my = H(-5, 7.2)
        c.put(disc(mx, my, (2.6 + 1.6 * gape) * k, (1 + 3.4 * gape) * k), MAW[0], EDGE)
        c.put(disc(mx, my + 2 * gape * k, (1.6 + gape) * k, 1.6 * gape * k), MAW[1], EDGE)
    else:
        c.put(curve([H(-8.5, 6.8), H(-5, 5.6), H(-1, 7.4)]), EDGE, EDGE)
    return H


# ── Dust and light ─────────────────────────────────────────────────────────────────────────────


def puff(c: Canvas, x: float, y: float, r: float) -> None:
    if r >= 0.8:
        c.solid(ball(x, y, r), DUST, DUST_EDGE, bands=(0.12, 0.4, 0.78), seam=DUST[0])


def mote(c: Canvas, x: float, y: float, r: float) -> None:
    """A speck of dust, only where nothing is painted yet."""
    if r > 0.5:
        c.put(fine(p for p in disc(x, y, r) if p not in c.px), DUST[2 if r > 1.2 else 1])


def drift(c: Canvas, f: float, n: int = 8) -> None:
    """Dust sifting off the wings; each speck falls once per loop."""
    for i, (x, y) in enumerate(((16, 74), (28, 88), (38, 98), (88, 92), (101, 82), (112, 68), (95, 98), (22, 62))):
        t = (f / n + i * 0.375) % 1.0
        mote(c, x + 3 * math.sin((t + i * 0.3) * math.tau), y + 22 * t, 2.3 * math.sin(t * math.pi))


def light(c: Canvas, x: float, y: float, r: float, rays: float = 0.0) -> None:
    """The small light: a warm glow with a white heart, and short rays when it burns up."""
    for i, q in enumerate((1.0, 0.76, 0.5, 0.28)):
        c.put(disc(x, y, r * q), LIGHT[i])
    if rays > 0:
        for i in range(8):
            a = i / 8 * math.tau
            ln = rays * (1 if i % 2 == 0 else 0.6)
            p = [(x + math.cos(a) * (r + 2.5 + d), y + math.sin(a) * (r + 2.5 + d)) for d in (0, ln)]
            c.put(polyline(p), LIGHT[1])


def billow(c: Canvas, puffs: list[tuple[float, float, float]]) -> None:
    """Dust puffs melted into one soft cloud, with only a faint line between them."""
    puffs = [q for q in puffs if q[2] >= 1.2]
    if puffs:
        cloud = union(*(ball(x, y, r) for x, y, r in puffs))
        c.put(fine((x + a, y + b) for x, y in cloud for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + a, y + b) in c.px), DUST_EDGE)
        c.solid(cloud, DUST, DUST_EDGE, bands=(0.05, 0.38, 0.8), lift=0.06, seam=False)


def streaks(c: Canvas, rows: tuple[tuple[float, float, float], ...]) -> None:
    """Lines of moving air: (left end, right end, height), bowed a little."""
    for x0, x1, y in rows:
        pts = curve([(x0, y), ((x0 + x1) / 2, y - 2), (x1, y - 1)])
        c.put([q for q in pts if q not in c.px], DUST[3])


def gust(c: Canvas, f: int) -> None:
    """The cloud of dust blown to the left: it leaves the wings, hits as a wall, then thins away."""
    billow(c, [
        [(40, 74, 7), (33, 82, 6), (32, 68, 5), (43, 84, 5), (25, 76, 3.5)],
        [(17, 72, 13), (15, 54, 9.5), (17, 91, 10), (30, 62, 9), (32, 82, 9.5), (41, 73, 7), (9, 63, 6), (9, 82, 6), (28, 98, 5), (27, 48, 4.5)],
        [(14, 68, 10), (13, 50, 7), (15, 86, 8), (24, 59, 6), (24, 78, 6.5), (8, 60, 5), (9, 77, 5)],
        [(11, 60, 5), (16, 64, 3.5), (12, 82, 4), (16, 79, 2.5)],
    ][f])
    if f == 1:
        streaks(c, ((3, 14, 40), (24, 38, 42), (5, 19, 106), (30, 42, 103)))
    for x, y, r in (((20, 66, 1.5), (22, 88, 1.5)), ((5, 47, 1.6), (36, 50, 1.6), (6, 97, 1.6), (39, 93, 2)),
                    ((22, 45, 1.6), (6, 95, 1.6), (30, 90, 2), (32, 66, 1.6)), ((7, 46, 1.6), (23, 72, 1.6), (22, 90, 1.6), (6, 72, 1.6)))[f]:
        mote(c, x, y, r)


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    w = f / n * math.tau
    if state == 'idle':
        # One full wingbeat: up at frame 0, down at frame 4; the hind wings and tail follow a little late.
        a = math.cos(w)
        paint_moth(c, y=62 + 3 * math.cos(w - 0.5), lift=a, lag=math.cos(w - 0.6), bend=(0.3 * math.sin(w), 0.3 * math.sin(w)),
                   sway=1.6 * math.sin(w - 0.6), nod=0.05 * math.sin(w), ears=0.12 + 0.12 * math.sin(w - 0.8))
        c.outline()
        drift(c, f)
        return c.image()
    if state == 'attack':
        attack(c, f)
    elif state == 'hurt':
        q = (1.0, 0.8, 0.4, 0.1)[f]
        paint_moth(c, x=62 + 5 * q, y=64 - 3 * q, ang=-0.3 * q, span=1 - 0.07 * q, lift=(0.75, 0.55, 0.7, 0.9)[f], lag=(0.2, 0.3, 0.5, 0.8)[f], bend=(0.6 * q, 0.6 * q), nod=-0.2 * q,
                   eye='shut', gape=(0.8, 0.5, 0, 0)[f], sway=-4 * q, curl=0.8 * q, ears=0.7 * q)
        for i in range(5):
            mote(c, 22 + 20 * i + 2 * f, 100 + 6 * noise(i, 1) + 3 * f, 2.4 - 0.4 * f)
    else:
        death(c, f)
        return c.image()
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


def attack(c: Canvas, f: int) -> None:
    """Draw in, rear back with the wings spread wide, then beat them down and blow the dust."""
    pose = (
        dict(x=65, y=65, lift=0.35, lag=0.1, ang=0.05, eye='dull', sway=1),
        dict(x=69, y=61, lift=0.6, far_lift=0.25, lag=0.6, ang=-0.18, eye='wide', gape=0.3, sway=-2, bend=(-0.15, -0.15)),
        dict(x=68, y=59, lift=0.36, far_lift=-0.25, lag=0.45, ang=-0.34, eye='wide', gape=0.8, sway=-3, curl=0.6, bend=(-0.12, -0.05), span=0.95, ears=0.2),
        dict(x=66, y=62, lift=-0.3, lag=0.1, ang=0.02, eye='wide', gape=1.0, sway=2, bend=(-0.4, -0.4), span=0.94, ears=0.5),
        dict(x=68, y=59, span=0.96, lift=-0.75, lag=-0.5, ang=0.22, eye='wide', gape=1.0, sway=5, bend=(0.5, 0.3), nod=-0.1, ears=0.9),
        dict(x=68, y=59, lift=-0.9, lag=-0.9, ang=0.16, eye='wide', gape=0.6, sway=3, bend=(0.4, 0.2), ears=0.6),
        dict(x=64, y=62, span=0.96, lift=-0.2, lag=-0.5, ang=0.06, eye='dull', sway=0, bend=(0.3, 0.3), ears=0.3),
        dict(x=63, y=64, lift=0.6, lag=0.35, eye='dull', sway=-1, bend=(0.2, 0.2), ears=0.15),
    )[f]
    paint_moth(c, **pose)
    if 3 <= f <= 6:
        gust(c, f - 3)


def death(c: Canvas, f: int) -> None:
    """It flutters down, the dust slides off it, and the light it had smothered rises and burns alone."""
    if f < 5:
        paint_moth(c, eye='shut', **(
            dict(x=66, y=62, ang=-0.25, lift=0.8, far_lift=0.4, lag=0.3, gape=0.6, bend=(0.5, 0.5), span=0.95, sway=-3, ears=0.6),
            dict(x=58, y=68, ang=0.3, k=0.95, lift=0.8, lag=0.7, bend=(-0.3, -0.3), sway=3, ears=0.7),
            dict(x=66, y=79, ang=-0.2, k=0.88, lift=0.7, far_lift=0.5, lag=0.5, bend=(0.5, 0.5), sway=-3, curl=1, ears=0.8),
            dict(x=56, y=106, ang=1.05, nod=-0.85, k=0.82, lift=0.55, far_lift=0.45, lag=1.05, bend=(0.2, 0.2), level=True, ears=1),
            dict(x=56, y=108, ang=1.15, nod=-0.7, k=0.76, lift=0.12, far_lift=0.12, lag=0.95, bend=(0.35, 0.35), level=True, ears=1.2),
        )[f])
    if f in (3, 4):  # it lies on the ground, not in it
        c.erase([p for p in c.px if p[1] >= GY])
    if f == 3:
        billow(c, [(24, 115, 4), (31, 116, 3.4), (98, 115, 4.4), (106, 116, 3)])
    elif f == 4:
        billow(c, [(13, 116, 3.6), (21, 115, 4.6), (28, 117, 2.6), (90, 116, 3.4), (97, 113, 6), (106, 116, 3.8)])
    elif f == 5:
        # Only two worn wings are left, going to dust.
        paint_wing(c, (68, 110), -44, 38, 0.75, 0.5, True, False, 1)
        paint_wing(c, (56, 110), -40, 33, 0.75, 0.5, True, True, 1)
        billow(c, [(27, 117, 2.8), (35, 115, 4.8), (46, 112, 7.5), (56, 107, 7), (66, 111, 8.6), (76, 108, 6), (84, 113, 6.5), (94, 116, 3.6), (103, 117, 2.4)])
    elif f == 6:
        billow(c, [(44, 117, 2.6), (54, 116, 3.6), (63, 116, 3.8), (72, 117, 2.8)])
    c.outline()
    specks = (
        ((24, 80), (40, 104), (92, 104), (108, 84), (84, 110)),
        ((18, 84), (34, 104), (60, 112), (92, 102), (112, 80), (104, 94)),
        ((22, 78), (34, 112), (92, 113), (108, 98), (114, 84), (16, 98)),
        ((16, 102), (34, 104), (104, 104), (112, 94)),
        ((14, 108), (108, 106), (30, 104)),
        ((30, 102), (46, 98), (82, 100), (98, 106)),
        ((36, 112), (52, 106), (80, 110)),
        ((56, 116), (72, 117)),
    )[f]
    for i, (x, y) in enumerate(specks):
        mote(c, x, y, (2.4, 1.7, 1.2)[i % 3] * (1 if f < 6 else 0.7))
    if f >= 3:
        lx, ly, lr, rays = ((63, 91, 2.8, 1), (65, 78, 5, 3), (64, 70, 7, 5), (62, 58, 6, 4), (63, 47, 3, 0))[f - 3]
        light(c, lx, ly, lr, rays)
