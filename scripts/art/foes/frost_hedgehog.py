"""
Frost Hedgehog (coldness, shutting people out): a round, haughty hedgehog with icicles for spines, its
nose in the air, a chilly sideways look and frost on its cheeks. It shakes a spray of icicles at the
hero. `heavy` is its second attack: it curls up, its spines grow, it spins on the spot and rolls at the
hero as a spiked ball (style `ram`; charged it stands TALL native pixels high). EXTRAS are its own trot,
its guard (a still clump of ice crystals with one eye peeping out) and a puff of frosty breath.
Painted by paint_foes.py (`frost-hedgehog`); AI-drafted, needs human review.

The body and the head are balls that can turn: a `turn` gives the directions ahead, up and to the near
side as (x right, y down, z toward the viewer), and every spine, eye and ear sits at a place on its
ball in those directions. `heading` 0 looks left, a positive one turns toward the viewer.
"""

from __future__ import annotations

import math
from typing import Optional

from PIL import Image

from foe_engine import GY, Canvas, ball, curve, disc, fine, flash, hexc, lerp, mix, noise, poly, polyline, ramp, tube

ICE = ramp('4f86ba', '83b8dc', 'b4dcf0', 'dcf3fb', 'ffffff')
ICE_SEAM = hexc('3f6c9e')
UNDER = ramp('22365c', '2c4873', '3a5c8a', '4a71a0', '5f88b4')  # the skin between the spines
SLATE = ramp('2a3145', '3a4459', '4e5b73', '67768f', '8494aa')  # face and paws
FUR = ramp('5c6c86', '8192ab', 'a6b6ca', 'c8d5e2', 'e6eef5')  # the pale tummy
FROST = ramp('8fc0de', 'bfe0f0', 'e2f4fb', 'ffffff')
EDGE = hexc('18223c')
FROST_EDGE = hexc('5f93bd')
NOSE = ramp('141a30', '222c4a', '36436a')
WHITE = hexc('ffffff')
IRIS = ramp('1b6f9c', '46c4e8')
MAW = ramp('1a1e40', '46589c')  # cold blue: red bits would fly out of it in the shared death
BLUSH = hexc('a9d8ee')

TALL = 96  # height of the charged, spinning ball
FX = True  # False leaves the loose effects out (for checking that the body is one piece)

V3 = tuple[float, float, float]
Turn = tuple[V3, V3, V3]


def dot(a: V3, b: V3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def unit(a: V3) -> V3:
    n = math.sqrt(dot(a, a)) or 1.0
    return (a[0] / n, a[1] / n, a[2] / n)


def combine(t: Turn, a: float, u: float, n: float) -> V3:
    return tuple(t[0][i] * a + t[1][i] * u + t[2][i] * n for i in range(3))  # type: ignore[return-value]


def turn(heading: float, pitch: float = 0.0, roll: float = 0.0) -> Turn:
    """Ahead, up and near side. `pitch` lifts the nose, `roll` tips the top toward the viewer."""
    ch, sh, cp, sp = math.cos(heading), math.sin(heading), math.cos(pitch), math.sin(pitch)
    ahead = (-cp * ch, -sp, cp * sh)
    up = (sp * ch, -cp, -sp * sh)
    near = (sh, 0.0, ch)
    cr, sr = math.cos(roll), math.sin(roll)
    up2 = tuple(up[i] * cr + near[i] * sr for i in range(3))
    near2 = tuple(near[i] * cr - up[i] * sr for i in range(3))
    return (ahead, up2, near2)  # type: ignore[return-value]


def scatter(n: int) -> list[V3]:
    """n places spread evenly over a ball."""
    out = []
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - y * y)
        a = i * math.pi * (3 - math.sqrt(5))
        out.append((math.cos(a) * r, y, math.sin(a) * r))
    return out


SPOTS = scatter(84)
BURRS = scatter(66)  # fewer and bigger once it is curled up


def spine(c: Canvas, x: float, y: float, tx: float, ty: float, r: float) -> None:
    """One icicle: a lit facet, a shaded facet and a white tip."""
    dx, dy = tx - x, ty - y
    ll = math.hypot(dx, dy)
    bright = (dy * -0.55 + -dx * -0.68) < 0  # which side of it faces the light (upper left)

    def pick(_x: int, _y: int, tone: int, s: float, u: float):
        if s > ll * 0.72:
            return ICE[4]
        lit = (u > 0) == bright
        if abs(u) < 0.2:
            return ICE[3]
        return ICE[3 if s > ll * 0.35 else 2] if lit else ICE[1 if s > ll * 0.25 else 0]

    c.solid(tube([(x, y, r), (x + dx * 0.35, y + dy * 0.35, r * 0.86), (tx, ty, 0.7)], smooth=0), ICE, EDGE, seam=ICE_SEAM, pick=pick)


# ── Loose effects ──────────────────────────────────────────────────────────────────────────────


def glint(c: Canvas, x: float, y: float, big: bool = False) -> None:
    """A cold twinkle."""
    if not FX:
        return
    x, y = int(round(x)), int(round(y))
    c.put([(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], WHITE)
    if big:
        c.put([(x - 2, y), (x + 2, y), (x, y - 2), (x, y + 2), (x, y - 3), (x, y + 3)], FROST[1])


def shard(c: Canvas, x: float, y: float, ang: float, ln: float, r: float = 3.0) -> None:
    """A flying icicle, its point toward `ang` (pi is left)."""
    if not FX:
        return
    dx, dy = math.cos(ang), math.sin(ang)
    spine(c, x - dx * ln * 0.4, y - dy * ln * 0.4, x + dx * ln * 0.6, y + dy * ln * 0.6, r)


def puff(c: Canvas, x: float, y: float, r: float) -> None:
    if FX and r > 0.9:
        c.solid(ball(x, y, r), FROST, FROST_EDGE, bands=(0.2, 0.5, 0.8), seam=FROST[0])


def rime(c: Canvas, x0: float, x1: float, k: float = 1.0) -> None:
    """Frost lying on the ground."""
    if not FX or x1 - x0 < 3:
        return
    n = max(1, int((x1 - x0) / 6))
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        c.solid(ball(x, GY - 0.6, 4.2, (1.2 + 1.2 * noise(i, 3)) * k + 0.5), FROST, FROST_EDGE, bands=(0.1, 0.3, 0.55), seam=False)


# ── The hedgehog on its feet ───────────────────────────────────────────────────────────────────


def paw(c: Canvas, x: float, top: float, lift: float, far: bool, dx: float = 0.0) -> None:
    tones = [mix(t, EDGE, 0.3) for t in SLATE] if far else SLATE
    foot = GY - (3 if far else 0) - lift
    c.solid(tube([(x, top, 5.6), (x + dx * 0.6, foot - 6, 4.8), (x + dx - 0.5, foot - 3.4, 4.2)]), tones, EDGE)
    c.solid(ball(x + dx - 2.6, foot - 2.9, 5.4, 2.9), tones, EDGE)


def stroke(c: Canvas, pts: list[tuple[float, float]], smooth: int = 0) -> None:
    """A white line two pixels thick, the same at every angle."""
    c.put(fine(tube([(x, y, 1.15) for x, y in pts], smooth=smooth)), WHITE)


def eye(c: Canvas, x: float, y: float, w: float, h: float, lid: float, look: tuple[float, float], mode: str, out: int) -> None:
    """Mode open, shut, wince or dizzy. `lid` 0 wide open, 1 closed. `out` is the outer side (-1 left, 1 right)."""
    if w < 1.1:
        return
    if mode == 'shut':
        c.put(curve([(x - w, y), (x, y + 2), (x + w, y)]), EDGE)
        c.put([(px, py + 1) for px, py in curve([(x - w, y), (x, y + 2), (x + w, y)])], EDGE)
        return
    if mode == 'wince':
        stroke(c, [(x + out * w * 0.5, y - 3.5), (x - out * w * 0.7, y + 0.5), (x + out * w * 0.5, y + 4.5)])
        return
    area = disc(x, y, w, h)
    c.put(disc(x, y, w + 1, h + 1), EDGE)
    c.put(area, hexc('f4fbff'))
    if mode == 'dizzy':
        ring = [(x + math.cos(a * 0.7) * w * a / 11, y + math.sin(a * 0.7) * h * a / 11) for a in range(12)]
        c.put(polyline(ring), IRIS[0], only=area)
        return
    px, py = x + look[0] * (w - 2), y + look[1] * (h - 2)
    c.put(disc(px, py, min(w, 3.0), 3.4), IRIS[1], only=area)
    c.put(disc(px, py, min(w, 1.8), 2.3), NOSE[0], only=area)
    c.put([(px - 1, py - 1)], WHITE, only=area)
    cut = y - h + 2 * h * lid
    c.put([p for p in area if p[1] < cut], SLATE[3])
    c.put([p for p in area if cut <= p[1] < cut + 1.2], EDGE)


def head(
    c: Canvas,
    x: float,
    y: float,
    heading: float = 0.55,
    pitch: float = 0.28,
    roll: float = 0.0,
    lid: float = 0.42,
    look: tuple[float, float] = (-0.8, 0.45),
    eyes: str = 'open',
    mouth: float = 0.0,
    blow: bool = False,
    cheek: float = 1.0,
    brow: float = 0.0,
    sweep: float = 1.0,
    r: float = 17.5,
) -> tuple[float, float]:
    """Returns where its mouth is."""
    t = turn(heading, pitch, roll)

    def at(a: float, u: float, n: float, k: float = 1.0) -> tuple[float, float, float]:
        d = combine(t, a, u, n)
        return (x + d[0] * r * k, y + d[1] * r * k, d[2])

    # The far ear, then the skull, the muzzle and its nose.
    fx, fy, _ = at(-0.05, 0.78, -0.72)
    c.solid(ball(fx, fy, 4.6), [mix(q, EDGE, 0.25) for q in SLATE], EDGE)
    c.solid(ball(x, y, r, r * 0.95), SLATE, EDGE, bands=(0.05, 0.25, 0.6, 0.93))
    m = at(1.02, -0.52, 0)
    if mouth > 0 and not blow:
        mx, my, _ = at(0.98, -0.5 - 0.22 * mouth, 0.05)
        c.solid(ball(mx, my, 6.5, 3.5 + 4.5 * mouth), SLATE, EDGE)
        c.put(disc(mx, my - 0.5, 4.8, 1.8 + 3.8 * mouth), MAW[0])
        c.put(disc(mx, my + 2.2 * mouth, 3.0, 1 + 1.4 * mouth), MAW[1])
    tip = at(1.5, 0.08, 0)
    mid = at(1.05, -0.13, 0)
    root = at(0.5, -0.18, 0)
    c.solid(tube([(root[0], root[1], 10.5), (mid[0], mid[1], 7.6), (tip[0], tip[1], 4.0)]), SLATE, EDGE, bands=(0.05, 0.3, 0.55, 0.9), seam=SLATE[1])
    if blow:
        bx, by, _ = at(1.22, -0.5, 0.05)
        c.solid(ball(bx, by, 4.4, 4.0), SLATE, EDGE)
        c.put(disc(bx - 1, by, 2.6, 2.4), MAW[0])
        m = (bx - 3, by, 0)
    elif mouth <= 0:
        a, b, d = at(1.15, -0.46, 0.15), at(1.0, -0.58, 0.36), at(0.78, -0.5, 0.55)
        c.put(curve([(a[0], a[1]), (b[0], b[1]), (d[0], d[1])]), EDGE)
    nose = at(1.63, 0.18, 0)
    c.solid(ball(nose[0], nose[1], 4.3, 3.7), NOSE, EDGE, bands=(0.5, 0.85), seam=False)
    c.put([(nose[0] - 2, nose[1] - 2), (nose[0] - 1, nose[1] - 2)], FROST[2])
    # A drip frozen under its nose.
    dx, dy, _ = at(1.42, -0.12, 0.1)
    c.solid(tube([(dx, dy + 1, 1.7), (dx, dy + 6, 0.5)], smooth=0), ICE[2:], EDGE, bands=(0.2, 0.6), seam=EDGE)
    # Frost on the near cheek, and on the far one if it shows.
    for side in (-1, 1):
        ex, ey, ez = at(0.5, -0.4, 0.75 * side)
        if ez < 0.2:
            continue
        w = 5.2 * cheek * min(1, ez + 0.25)
        c.put(disc(ex, ey, w, 3.8 * cheek), BLUSH, only=set(c.px))
        c.put(disc(ex - 0.5, ey - 0.6, w * 0.62, 2.1 * cheek), FROST[3], only=set(c.px))
        for i in (-1, 0, 1):
            c.put([(ex + i * w * 0.8, ey + 4.4 * cheek + (i == 0))], FROST[2], only=set(c.px))
    # Eyes, the far one first.
    for side in (-1, 1):
        ex, ey, ez = at(0.72, 0.3, 0.5 * side)
        if ez < 0.12:
            continue
        w = 6.4 * min(1.0, 0.45 + ez * 0.72)
        eye(c, ex, ey, w, 6.6, lid, look, eyes, side)
        bx, by, _ = at(0.62, 0.3, 0.5 * side)
        if eyes == 'wince':
            continue
        top = by - 8.5 - brow
        slope = 1.2 * side
        c.put(curve([(ex - w - 1, top + slope), (ex, top - 1.2), (ex + w + 1, top - slope)]), FROST[2], only=set(c.px))
        c.put([(p, q + 1) for p, q in curve([(ex - w - 1, top + slope), (ex, top - 1.2), (ex + w + 1, top - slope)])], FROST[1], only=set(c.px))
    # A fringe of short icicles, laid back from its forehead, and the near ear in front of them.
    fringe = []
    for i in range(6):
        for a0, ln in ((-0.22, 12.0), (0.2, 10.0)):
            w = -1.15 + i * 0.43 + (0.18 if a0 > 0 else 0)
            fringe.append((a0, math.cos(w) * 0.96, math.sin(w) * 0.96, ln))
    for a0, u0, n0, ln in sorted(fringe, key=lambda q: (q[0], combine(t, *q[:3])[2])):
        d = unit(combine(t, a0, u0, n0))
        if d[2] < -0.45:
            continue
        v = unit(combine(t, a0 - 1.0 * sweep, u0 + 0.35, n0))
        bx, by = x + d[0] * r * 0.94, y + d[1] * r * 0.9
        spine(c, bx, by, bx + v[0] * ln, by + v[1] * ln, 4.0)
    nx, ny, _ = at(-0.02, 0.6, 0.86)
    c.solid(ball(nx, ny, 5.0, 5.4), SLATE, EDGE, seam=EDGE)
    c.put(disc(nx + 0.3, ny + 0.6, 2.6, 3.0), SLATE[1])
    return (m[0], m[1])


def hog(
    c: Canvas,
    x: float = 72,
    y: float = 85,
    rx: float = 30,
    ry: float = 29,
    heading: float = 0.3,
    pitch: float = 0.0,
    roll: float = 0.0,
    bristle: float = 0.0,
    ln: float = 17,
    wave: Optional[tuple[float, float]] = None,
    hd: tuple[float, float] = (-25, -5),
    feet: tuple[tuple[float, float], ...] = ((0, 0), (0, 0), (0, 0), (0, 0)),
    **face,
) -> tuple[float, float]:
    """
    The whole hedgehog. `bristle` 0 lays the spines back, 1 stands them on end; `wave` (phase, size)
    sends a ripple down them. `hd` is the head from the middle of the body; `feet` are (step, lift) of the
    far front, far back, near front and near back paws.
    """
    y, ry = y - 1.5, ry + 1.5
    t = turn(heading, pitch, roll)
    low = y + ry * 0.55
    paw(c, x - 15, low, feet[0][1], True, feet[0][0])
    paw(c, x + 19, low, feet[1][1], True, feet[1][0])
    spines = []
    for i, (a, u, n) in enumerate(SPOTS):
        if u < -0.56 - 0.25 * a or a > 0.78 - 0.1 * u or (a > 0.5 and u < 0.1) or (u < -0.38 and a > -0.45):
            continue
        d = combine(t, a, u, n)
        if d[2] < -0.5:
            continue
        lay = lerp(1.15, 0.12, bristle)
        if wave:
            lay += wave[1] * math.sin(wave[0] + a * 3.0)
        v = unit(combine(t, a - lay, u + 0.12, n))
        spines.append((d[2] * 0.9 - d[0] * 0.5, d, v, ln * (0.86 + 0.28 * noise(i, 7))))
    spines.sort(key=lambda q: q[0])

    def one(q) -> None:
        _, d, v, k = q
        bx, by = x + d[0] * rx * 0.93, y + d[1] * ry * 0.93
        tx, ty = bx + v[0] * k, by + v[1] * k
        spine(c, bx, by, tx, min(ty, GY - 2), 5.3)

    for q in spines:
        if q[1][2] < 0:
            one(q)

    def coat(px: int, py: int, tone: int, s: float, u: float):
        d = ((px + 0.5 - x) / rx, (py + 0.5 - y) / ry)
        v = (d[0], d[1], math.sqrt(max(0.0, 1 - d[0] ** 2 - d[1] ** 2)))
        if dot(v, t[1]) < -0.3 - 0.25 * dot(v, t[0]) or (dot(v, t[0]) > 0.4 and dot(v, t[1]) < 0.15):
            return FUR[min(4, tone + 1)]
        return UNDER[tone]

    c.solid(ball(x, y, rx, ry), UNDER, EDGE, pick=coat)
    for q in spines:
        if q[1][2] >= 0:
            one(q)
    paw(c, x - 11, low + 3, feet[2][1], False, feet[2][0])
    paw(c, x + 15, low + 3, feet[3][1], False, feet[3][0])
    return head(c, x + hd[0], y + hd[1], **{k.removeprefix('head_'): v for k, v in face.items()})


# ── Curled up ──────────────────────────────────────────────────────────────────────────────────


def rolled(c: Canvas, x: float, y: float, r: float, ln: float, rot: float, sx: float = 1.0, sy: float = 1.0, eyes: str = 'shut', lag: float = 0.0) -> None:
    """A ball with spines all round and the tucked-in face to one side, turned by `rot` (positive rolls left)."""
    cr, sr = math.cos(rot), math.sin(rot)

    def spin(d: V3) -> V3:
        return (d[0] * cr + d[1] * sr, -d[0] * sr + d[1] * cr, d[2])

    def at(d: V3, k: float) -> tuple[float, float]:
        return (x + d[0] * k * sx, y + d[1] * k * sy)

    face = unit((-0.62, 0.3, 0.72))
    spines = []
    for i, p in enumerate(BURRS):
        if dot(p, face) > 0.72 or p[2] < -0.45:
            continue
        spines.append((p[2], p, ln * (0.9 + 0.1 * noise(i, 7))))
    spines.sort(key=lambda q: q[0])

    def one(q) -> None:
        d = spin(q[1])
        b = at(d, r * 0.93)
        # The tips trail a little behind the turn.
        v = unit((d[0] - lag * d[1], d[1] + lag * d[0], d[2]))
        spine(c, b[0], b[1], b[0] + v[0] * q[2] * sx, min(GY - 1.5, b[1] + v[1] * q[2] * sy), 6.0)

    for q in spines:
        if q[0] < 0:
            one(q)
    c.solid(ball(x, y, r * sx, r * sy), UNDER, EDGE)
    for q in spines:
        if q[0] >= 0:
            one(q)
    # The face and two paws, tucked in.
    f = spin(face)
    fx, fy = at(f, r * 0.86)
    c.solid(ball(fx, fy, 13 * sx, 13 * sy), SLATE, EDGE, seam=EDGE)

    def on(a: float, b: float) -> tuple[float, float]:
        return (fx + (a * cr + b * sr) * sx, fy + (-a * sr + b * cr) * sy)

    for q in (on(-7, 10), on(5, 11)):
        c.solid(ball(*q, 4.4), SLATE, EDGE, seam=EDGE)
    for a in (-8, 6):
        q = on(a, 2.5)
        c.put(disc(*q, 3.0), BLUSH)
        c.put(disc(*q, 1.6), FROST[3])
    for a in (-6, 4):
        pts = [on(a - 3, -4), on(a, -2), on(a + 3, -4)] if eyes == 'shut' else [on(a - 3, -6), on(a + 2, -4), on(a - 3, -2)]
        stroke(c, pts, 6 if eyes == 'shut' else 0)
    c.solid(ball(*on(-1.5, 3.5), 3.6), NOSE, EDGE, bands=(0.5, 0.85), seam=EDGE)


def whirl(c: Canvas, x: float, y: float, r: float, rot: float, n: int = 3, span: float = 0.8) -> None:
    """Frost thrown off a spinning ball: curved streaks that thin out behind, and flakes."""
    if not FX:
        return
    for i in range(n):
        a = -rot + i / n * math.tau
        pts = []
        for k in range(9):
            b = a + span * k / 8
            q = (x + math.cos(b) * (r + k * 0.5), y + math.sin(b) * (r + k * 0.5))
            if q[1] < GY - 2:
                pts.append((q[0], q[1], 2.1 * (1 - k / 9) + 0.5))
        if len(pts) > 2:
            c.solid(tube(pts, smooth=2), FROST, FROST_EDGE, bands=(0.05, 0.2, 0.4), seam=False)


def crystal(c: Canvas, x: float, y: float, ang: float, ln: float, w: float, dim: float = 0.0) -> None:
    """A big six-sided ice crystal standing at `ang` (0 is straight up, positive leans right)."""
    if ln < 4:
        return
    dx, dy = math.sin(ang), -math.cos(ang)
    px, py = -dy, dx

    def q(a: float, b: float) -> tuple[float, float]:
        return (x + dx * ln * a + px * w * b, min(GY - 1, y + dy * ln * a + py * w * b))

    tones = [mix(t, UNDER[3], dim) for t in ICE]
    shape = poly([q(0, -0.75), q(0.62, -1), q(1, -0.1), q(0.62, 1), q(0, 0.75)])
    lit = -0.55 * -px + -0.68 * -py > 0  # does the left-hand face look at the light?
    left = poly([q(0, -0.75), q(0.62, -1), q(1, -0.1), q(0.6, -0.15), q(0, -0.15)])
    c.put(poly([q(-0.02, -0.9), q(0.62, -1.28), q(1.07, -0.1), q(0.62, 1.28), q(-0.02, 0.9)]), ICE_SEAM, EDGE)
    c.put(shape, tones[1 if lit else 3], EDGE)
    c.put(left, tones[3 if lit else 1], EDGE)
    c.put(polyline([q(0.05, -0.15), q(0.6, -0.15), q(1, -0.1)]), tones[4], EDGE, only=shape)
    c.put(polyline([q(0.62, 1), q(0.6, -0.15), q(0.62, -1)]), tones[4], EDGE, only=shape)


def clump(c: Canvas, k: float, peep: Optional[tuple[float, float]] = None, gleam: int = -1, x: float = 66) -> None:
    """Shut in: a low, still clump of big crystals round a dark gap with one eye in it. `k` is how far they have grown."""
    base = GY - 20
    c.solid(ball(x, base, 27, 19.5), UNDER, EDGE)
    rows = (
        (9, 1.2, 45, 8.5, 0.35, 0),
        (8, 1.35, 36, 8.5, 0.12, 5),
        (7, 1.6, 29, 8.0, 0.0, 9),
    )
    for j, (n, reach, ln, w, dim, drop) in enumerate(rows):
        order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))
        for i in order:
            a = lerp(-reach, reach, i / (n - 1))
            if peep is not None and j == 2 and -1.0 < a < 0.05:
                continue
            size = ln * k * (0.88 + 0.2 * noise(i, j, 5))
            crystal(c, x + math.sin(a) * 8, base + drop, a, size, w * (0.6 + 0.4 * k), dim)
    if peep is not None:
        lid, look = peep
        gx, gy = x - 13, base - 4
        c.put(disc(gx, gy, 15.5, 13), ICE_SEAM, EDGE)
        c.put(disc(gx, gy, 14.2, 11.8), SLATE[0], EDGE)
        c.solid(ball(gx + 1, gy + 2, 12, 9.5), SLATE, EDGE, seam=False, gain=0.6)
        eye(c, gx - 1, gy + 1, 7.4, 7.0, lid, (look, 0.1), 'open', -1)
        c.put(curve([(gx - 8, gy - 7), (gx - 1, gy - 9), (gx + 6, gy - 7)]), FROST[2])
    for i in range(6):  # small ones along the ground
        a = (i - 2.5) * 11
        low = 0.62 if peep is not None and i in (1, 2) else 1.0
        crystal(c, x + a, GY - 1, a * 0.014, (11 + 5 * noise(i, 2)) * k * low, 4.5)
    if gleam >= 0:
        gx, gy = ((-29, -33), (2, -45), (31, -30))[gleam]
        glint(c, x + gx, base + gy, True)


# ── Frames ─────────────────────────────────────────────────────────────────────────────────────

ANGRY = dict(lid=0.1, look=(-0.7, 0.1), brow=-3)


def idle(c: Canvas, f: int) -> None:
    breath = math.sin(f / 8 * math.tau)
    # Two sniffs at the hero, then the nose goes up and round, away; a cold glance back.
    nod = (0.0, 0.1, 0.0, 0.2, 0.46, 0.52, 0.34, 0.12)[f]
    away = (0.55, 0.52, 0.55, 0.66, 0.84, 0.9, 0.76, 0.62)[f]
    lid = (0.42, 0.42, 0.42, 0.6, 1.0, 1.0, 0.5, 0.42)[f]
    hog(
        c, y=86 - breath * 0.9, ry=28 + breath * 0.9, wave=(-f / 8 * math.tau, 0.16), heading=0.3,
        hd=(-25 + (0, -1, 0, 0, 1, 1, 1, 0)[f], -5 - nod * 5), pitch=0, head_pitch=0.24 + nod, head_heading=away, lid=lid,
        eyes='shut' if lid >= 1 else 'open', look=(-0.8, 0.45),
    )
    if f in (1, 2):
        glint(c, 70, 44, f == 2)
    if f in (5, 6):
        glint(c, 104, 60, f == 5)


def attack(c: Canvas, f: int) -> None:
    if f == 0:  # a hunch
        hog(c, 75, 91, 31, 24, bristle=0.35, hd=(-25, 2), head_pitch=0.0, **ANGRY)
    elif f == 1:  # gathers itself low, spines on end
        hog(c, 80, 93, 32, 22, bristle=0.8, ln=16, hd=(-25, 4), head_pitch=-0.15, eyes='shut')
    elif f == 2:
        hog(c, 78, 92, 31, 23, bristle=1.0, ln=19, roll=0.35, pitch=-0.15, hd=(-25, 5), head_pitch=-0.25, head_roll=0.3, eyes='shut')
    elif f == 3:  # the shake, one way…
        hog(c, 79, 88, 30, 26, bristle=1.0, ln=20, roll=-0.4, pitch=-0.35, hd=(-25, 7), head_pitch=-0.3, head_roll=-0.3, mouth=0.4, **ANGRY)
        for x, y, a in ((36, 48, 3.5), (48, 36, 3.9), (25, 62, 3.3)):
            shard(c, x, y, a, 13)
    elif f == 4:  # …and the other, and off they fly
        hog(c, 77, 89, 31, 25, bristle=0.9, ln=12, roll=0.3, pitch=-0.45, hd=(-25, 7), head_pitch=-0.15, head_roll=0.2, mouth=1.0, **ANGRY)
        for x, y, a in ((13, 82, 3.14), (16, 65, 3.22), (13, 99, 3.05), (30, 51, 3.4), (38, 69, 3.2), (14, 114, 3.0), (48, 38, 3.6)):
            shard(c, x, y, a, 17, 3.4)
        glint(c, 6, 73, True)
        glint(c, 6, 91, True)
    elif f == 5:
        hog(c, 77, 90, 31, 24, bristle=0.5, ln=10, roll=-0.15, pitch=-0.2, hd=(-25, 3), head_pitch=0.0, mouth=0.4, lid=0.2)
        for x, y, a in ((9, 80, 3.14), (11, 106, 2.9)):
            shard(c, x, y, a, 11, 2.6)
        glint(c, 15, 92)
        glint(c, 22, 64)
    elif f == 6:  # new ones push through
        hog(c, 75, 89, 30, 25, bristle=0.2, ln=13, hd=(-25, -2), head_pitch=0.2, lid=0.5)
    else:
        hog(c, 73, 88, bristle=0.05, ln=16, head_pitch=0.34, head_heading=0.66, lid=0.6)


def hurt(c: Canvas, f: int) -> None:
    if f == 0:
        hog(c, 80, 89, 29, 26, pitch=0.25, bristle=0.9, hd=(-24, -7), head_pitch=0.5, eyes='wince', mouth=0.9, feet=((-3, 4), (0, 0), (-4, 6), (0, 0)))
    elif f == 1:
        hog(c, 79, 90, 30, 25, pitch=0.12, bristle=0.7, hd=(-25, -3), head_pitch=0.25, eyes='wince', mouth=0.7)
    elif f == 2:
        hog(c, 76, 92, 32, 23, bristle=0.45, hd=(-25, 2), head_pitch=0.0, eyes='wince', mouth=0.35)
    else:
        hog(c, 73, 89, 30, 25, bristle=0.15, hd=(-25, -3), head_pitch=0.15, lid=0.3, brow=-2)
    for i in range((3, 4, 3, 0)[f]):
        k = f * 7
        shard(c, 78 + (i - 1) * 16 + k * (i - 1) * 0.5, 38 - f * 2 + abs(i - 1) * 8 + f * f * 2, -1.57 + (i - 1) * 0.7 + f * 0.5, 9, 2.2)


def finish(c: Canvas, state: str, f: int, cell: int = 128) -> Image.Image:
    c.outline()
    im = c.image(208, 40, 64) if cell == 208 else c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    {'idle': idle, 'attack': attack, 'hurt': hurt}[state](c, f)
    return finish(c, state, f)


R, LONG = 25.0, 24.5  # the charged ball
MID = GY - TALL / 2 + 1


def spinning(c: Canvas, x: float, f: int, turns: float, **kw) -> None:
    rot = f * turns
    whirl(c, x, MID, 51, rot)
    rolled(c, x, MID, R, LONG, rot, lag=0.28, **kw)


def charge(c: Canvas, f: int) -> None:
    if f == 0:
        hog(c, 69, 91, 30, 25, bristle=0.5, hd=(-22, 6), head_pitch=-0.35, eyes='shut')
    elif f == 1:
        hog(c, 67, 91, 29, 27, pitch=-0.5, bristle=0.8, ln=16, hd=(-17, 7), head_pitch=-0.65, eyes='shut')
    elif f == 2:
        rolled(c, 65, GY - 36, R, 12, 0.0)
    elif f == 3:
        rolled(c, 64, MID + 3, R, 20, 0.5, 1.04, 0.95)
        glint(c, 36, 44, True)
        glint(c, 98, 56, True)
    else:
        g = f - 4
        rime(c, 34, 96)
        spinning(c, 64, g, math.pi / 2)
        for i in range(4):
            a = i * 1.7 + g * 1.57
            d = 50 + 4 * ((g + i) % 3)
            glint(c, 64 + math.cos(a) * d, min(112, MID - math.sin(a) * d), (g + i) % 2 == 0)


def strike(c: Canvas, f: int) -> None:
    if f == 0:
        rime(c, 30, 100)
        rolled(c, 66, GY - 36, R, LONG, 0.0, 1.18, 0.75)
    elif f == 1:  # rolls back, winding up
        rime(c, 52, 120)
        whirl(c, 86, MID, 51, -0.9, 2, -0.8)
        rolled(c, 86, MID, R, LONG, -0.9, 0.95, 1.0, lag=-0.3)
    elif f in (2, 3):
        rot = (f - 2) * math.pi + 0.5
        if FX:
            for i, (y, x0, ln) in enumerate(((52, 92, 40), (70, 104, 46), (90, 104, 38), (106, 92, 44))):
                s = x0 + (6 if (i + f) % 2 else 0)
                c.solid(tube([(s, y, 2.2), (s + ln, y, 0.6)], smooth=0), FROST, FROST_EDGE, bands=(0.05, 0.2, 0.4), seam=False)
        for i in range(5):
            puff(c, 88 + i * 13 + (f - 2) * 6, GY - 5 - (i + f) % 2 * 4, 6.5 - i * 1.0)
        whirl(c, 60, MID, 51, rot, 2, 0.9)
        rolled(c, 60, MID, R, LONG, rot, 1.05, 0.97, lag=0.4)
    elif f == 4:  # the hit: flat against the hero
        for i in range(7):
            a = math.pi + (i - 3) * 0.42
            shard(c, 46 + math.cos(a) * (56 + 6 * (i % 2)), 74 + math.sin(a) * 54, a, 21, 4.4)
        rolled(c, 50, MID + 1, R, LONG, 0.35, 0.84, 1.03, eyes='wince')
        glint(c, -14, 58, True)
        glint(c, -14, 92, True)
    elif f == 5:  # bounces off, coming undone
        rolled(c, 64, GY - 44, R, 15, -0.35, eyes='wince')
        for x, y, a in ((22, 66, 3.6), (16, 92, 3.0), (30, 110, 2.6)):
            shard(c, x, y, a, 10, 2.6)
        puff(c, 48, GY - 4, 4)
        puff(c, 82, GY - 4, 5)
    elif f == 6:
        hog(c, 72, 92, 31, 24, bristle=0.5, ln=13, hd=(-24, 0), head_pitch=0.15, head_heading=0.8, head_roll=0.3, eyes='dizzy', mouth=0.3)
        for i in range(3):
            a = i / 3 * math.tau + 0.5
            glint(c, 46 + math.cos(a) * 20, 54 + math.sin(a) * 6, i != 1)
    else:
        hog(c, 72, 89, 30, 25, bristle=0.15, ln=16, hd=(-25, -3), head_pitch=0.2, head_heading=0.66, head_roll=-0.15, lid=0.55)


def struck(c: Canvas, f: int) -> None:
    if f == 0:
        rolled(c, 76, MID - 3, R, LONG, -0.5, 0.94, 1.04, eyes='wince')
    elif f == 1:  # knocked open
        hog(c, 80, 90, 29, 26, pitch=0.3, bristle=1.0, hd=(-23, -6), head_pitch=0.45, head_heading=0.75, eyes='wince', mouth=0.9, feet=((-3, 5), (0, 0), (-4, 7), (0, 0)))
    elif f == 2:
        hog(c, 77, 92, 31, 23, bristle=0.7, hd=(-25, 1), head_pitch=0.0, head_heading=0.7, eyes='wince', mouth=0.3)
    elif f == 3:
        hog(c, 72, 91, 30, 26, pitch=-0.3, bristle=0.8, hd=(-19, 8), head_pitch=-0.5, eyes='shut')
    elif f == 4:
        rolled(c, 68, GY - 36, R, 12, 0.0)
    elif f == 5:
        rolled(c, 66, MID + 3, R, 20, 0.7, lag=0.15)
    else:
        charge(c, f)
    if f in (0, 1, 2):
        for i in range(4):
            a = -2.6 + i * 0.7
            d = 50 + f * 7
            shard(c, 74 + math.cos(a) * d, 78 + math.sin(a) * d + f * f * 3, a, 11, 2.6)


def heavy(state: str, f: int) -> Image.Image:
    c = Canvas()
    {'charge': charge, 'heavy': strike, 'hurt': struck}[state](c, f)
    return finish(c, state, f, 208)


def trot(f: int) -> Image.Image:
    c = Canvas()
    p = f / 8 * math.tau

    def step(q: float) -> tuple[float, float]:
        return (-6.5 * math.cos(q), max(0.0, math.sin(q)) * 7)

    bob = abs(math.sin(p)) * 3
    # Frost laid down behind it, sliding away to the right.
    if FX:
        for i in range(8):
            x = 58 + i * 8 + f
            c.solid(ball(x, GY - 0.5, 5.0, 1.0 + 1.8 * (1 - i / 8)), FROST, FROST_EDGE, bands=(0.1, 0.3, 0.55), seam=False)
    hog(
        c, 71, 85 - bob, 30, 27.5 - 0.3 * bob, pitch=0.05 * math.sin(2 * p), wave=(-2 * p, 0.14), feet=(step(p + math.pi), step(p), step(p), step(p + math.pi)),
        hd=(-25, -7 + 0.35 * bob), head_pitch=0.36 + 0.05 * math.sin(2 * p), head_heading=0.5, eyes='shut' if f in (5, 6) else 'open', lid=0.5,
    )
    for i in range(3):
        k = ((f + i * 8 / 3) % 8) / 8
        glint(c, 98 + k * 22, GY - 6 - 20 * k - i * 3, k < 0.5)
    return finish(c, 'move', f)


def guard(f: int) -> Image.Image:
    c = Canvas()
    if f == 0:
        hog(c, 70, 92, 31, 23, bristle=0.7, ln=18, hd=(-22, 5), head_pitch=-0.3, lid=0.3)
    elif f == 1:
        clump(c, 0.72, (0.3, -0.5))
    elif f == 2:
        clump(c, 1.06, (0.66, -0.5))
    elif f < 6:
        clump(c, 1.0, ((0.36, -0.75), (0.36, -0.2), (0.5, -0.5))[f - 3], f - 3)
    elif f == 6:
        clump(c, 0.72, (0.12, -0.6))
    else:
        hog(c, 71, 90, 31, 24, bristle=0.35, hd=(-24, -1), head_pitch=0.12, lid=0.35)
    return finish(c, 'guard', f)


def breathe(f: int) -> Image.Image:
    c = Canvas()
    if f == 0:
        hog(c, 75, 88, 30, 26, hd=(-24, -6), head_pitch=0.35, lid=0.5)
    elif f == 1:  # breathes in
        hog(c, 77, 86, 30.5, 27, bristle=0.25, hd=(-22, -9), head_pitch=0.55, eyes='shut', blow=True, cheek=1.1)
        for x, y in ((14, 60), (22, 72), (10, 78)):
            glint(c, x, y)
    elif f == 2:  # and holds it
        hog(c, 78, 85, 31, 28, bristle=0.5, hd=(-20, -9), head_pitch=0.5, eyes='shut', cheek=1.6)
    elif f == 3:
        hog(c, 79, 87, 30, 26, bristle=0.35, hd=(-24, -2), head_pitch=0.15, lid=0.2, blow=True, cheek=1.5)
    elif f == 4:
        m = hog(c, 79, 90, 30, 24, hd=(-26, 1), head_pitch=-0.05, lid=0.3, blow=True, cheek=0.9)
        cloud(c, m, 1.0, 0)
    elif f == 5:
        m = hog(c, 79, 90, 30, 24, hd=(-26, 0), head_pitch=0.0, lid=0.4, blow=True, cheek=0.9)
        cloud(c, m, 0.85, 1)
    elif f == 6:
        m = hog(c, 77, 89, 30, 25, hd=(-25, -3), head_pitch=0.15, lid=0.5)
        cloud(c, m, 0.5, 2)
    else:
        hog(c, 74, 88, head_pitch=0.36, head_heading=0.7, lid=0.6)
    return finish(c, 'trick', f)


def cloud(c: Canvas, m: tuple[float, float], k: float, age: int) -> None:
    """The cold breath, widening to the left from its mouth."""
    mx, my = m
    for i, (x, y, r) in enumerate(((6, 0, 3.5), (12, -2, 5), (13, 4, 4.5), (19, -6, 6), (20, 5, 6.5), (26, -1, 7.5))):
        puff(c, max(10, mx - x - age * 2), my + y * (1 + age * 0.35), r * k * (1 if i or not age else 0.3))
    for i, (x, y) in enumerate(((16, -15), (27, -12), (24, 15), (10, 11))):
        glint(c, max(5, mx - x - age * 2), my + y * (1 + age * 0.2), (i + age) % 2 == 0)


EXTRAS = {'move': trot, 'guard': guard, 'trick': breathe}
