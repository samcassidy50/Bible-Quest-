"""
The Tangled Knot (doubt, tangled-up thinking): a ball of thick tan rope wound over and under itself,
cross eyes peering out of the hollow in the middle, two loose frayed ends for arms. It whips one end
like a lasso, and when it is beaten its loops slip off one by one into a plain coil.

The rope is drawn in depth: every strand is a path through (x, y, z), and the nearest one wins at each
pixel, so strands pass over and under each other by themselves. A guide sheet: the game's sheet is a
smooth redraw (/smooth-foe).
"""

from __future__ import annotations

import math

from foe_engine import GY, Canvas, ball, disc, ease, flash, hexc, lerp, ramp, spline, tube, wave01
from paint_foes import FRAMES, poof, spark

ROPE = ramp('5f3518', '92602c', 'c08a46', 'dfb168', 'f6da9a')
EDGE = hexc('2e180c')
CORE = ramp('1f0f0b', '321a12')  # the dark inside the ball
EYE = ramp('fff8e2', 'd8c39c', '1d1420')
MOUTH = ramp('5c1420', 'b23a44')
FRAY = ramp('92602c', 'dfb168', 'f6da9a')

# The whip reaches past a 128px cell: a 192px one, laid out like the chain snarl's, with the ground at y=184.
CELL = 192
AT = (CELL, 56, 64)

LIGHT = (-0.5, -0.66, 0.56)
R, THICK = 27.0, 6.2  # the ball's size (to the middle of its rope) and the rope's
HOME = (75.0, 86.0)  # the middle of the ball at rest

Vec = tuple[float, float, float]


def add(*parts: tuple[float, Vec]) -> Vec:
    return tuple(sum(k * v[i] for k, v in parts) for i in range(3))  # type: ignore[return-value]


def unit(v: Vec) -> Vec:
    n = math.sqrt(sum(q * q for q in v))
    return (v[0] / n, v[1] / n, v[2] / n)


def cross(a: Vec, b: Vec) -> Vec:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


FACE = unit((-0.26, 0.02, 0.96))  # where the hollow looks: at the viewer, a little left
ACROSS = unit(cross((0, 1, 0), FACE))
DOWN = cross(FACE, ACROSS)


class Rope:
    """Strands in depth. Collects the nearest rope surface at each pixel, then paints it all at once."""

    def __init__(self) -> None:
        self.near: dict = {}  # pixel -> (z, normal, along, across, radius, strand)
        self.count = 0

    def strand(self, pts: list, r: float, slide: float = 0.0, taper: float = 1.0) -> None:
        """A rope along (x, y, z) points; `slide` moves its twist along it, `taper` thins its far end."""
        along = slide
        self.count += 1
        last = max(1, len(pts) - 1)
        for i, ((x1, y1, z1), (x2, y2, z2)) in enumerate(zip(pts, pts[1:])):
            dx, dy = x2 - x1, y2 - y1
            flat = dx * dx + dy * dy
            seg = math.sqrt(flat + (z2 - z1) ** 2)
            rr = r * lerp(1, taper, i / last)
            for y in range(int(min(y1, y2) - rr) - 1, int(max(y1, y2) + rr) + 2):
                for x in range(int(min(x1, x2) - rr) - 1, int(max(x1, x2) + rr) + 2):
                    px, py = x + 0.5, y + 0.5
                    free = ((px - x1) * dx + (py - y1) * dy) / flat if flat > 1e-6 else 0.0
                    t = max(0.0, min(1.0, free))
                    ox, oy = (px - x1 - t * dx) / rr, (py - y1 - t * dy) / rr
                    d2 = ox * ox + oy * oy
                    if d2 > 1:
                        continue
                    nz = math.sqrt(1 - d2)
                    z = z1 + t * (z2 - z1) + rr * nz
                    if (x, y) not in self.near or z > self.near[(x, y)][0]:
                        u = (dx * oy - dy * ox) / math.sqrt(flat) if flat > 1e-6 else 0.0
                        self.near[(x, y)] = (z, (ox, oy, nz), along + t * seg + (free - t) * math.sqrt(flat), u, r, self.count)
            along += seg

    def paint(self, c: Canvas, cx: float, cy: float, size: float, round_: float = 0.42) -> None:
        """Lights the rope, with its twist, and darkens each strand where another passes over it."""
        near = self.near
        for (x, y), (z, n, s, u, r, me) in near.items():
            around = [near.get(q) for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))]
            if any(q is not None and (q[0] - z > 2.6 or q[5] != me and q[0] > z) for q in around):
                c.put([(x, y)], EDGE, EDGE)
                continue
            local = sum(a * b for a, b in zip(n, LIGHT))
            whole = ((x - cx) * LIGHT[0] + (y - cy) * LIGHT[1]) / size  # the ball's own light and shade
            lit = local * 0.82 + 0.12 + round_ * whole
            tone = sum(1 for b in (0.05, 0.34, 0.66, 0.95) if lit > b)
            # The lay of the rope: slanted strands with a dark groove between them.
            if (s / (r * 1.35) + u * 0.6) % 1.0 < 1.6 / (r * 1.35):
                tone = max(0, tone - 2)
            c.put([(x, y)], ROPE[max(0, min(4, tone))], EDGE)


# ── The parts ──────────────────────────────────────────────────────────────────────────────────

# The wraps of the ball: which way round the hollow each passes it (turns, from the right, downward),
# and how far from its middle (radians). Close above and below, wide at the sides: a hollow for two eyes.
WRAPS = [(0.25, 0.62), (0.75, 0.56), (0.98, 0.98), (0.52, 0.98), (0.62, 0.90), (0.13, 0.92), (0.37, 0.95), (0.88, 0.90)]
STEPS = 40


def wrap(i: int, opening: float, roll: float, jaw: float) -> list:
    """Wrap `i` of a ball of size 1: a ring that passes beside the hollow, over one neighbour, under the next."""
    turn, far = WRAPS[i]
    a = turn * math.tau
    far += opening + jaw * max(0.0, math.sin(a)) ** 2
    a += roll
    side = add((math.cos(a), ACROSS), (math.sin(a), DOWN))
    p, q = add((math.cos(far), FACE), (math.sin(far), side)), cross(FACE, side)
    out = []
    for k in range(STEPS + 1):
        t = k / STEPS * math.tau
        bump = 1 + 0.11 * math.sin(t) - 0.03 * (i % 3)
        out.append(add((math.cos(t) * bump, p), (math.sin(t) * bump, q)))
    return out


def coil(i: int) -> list:
    """Where wrap `i` lies in the plain coil on the ground, as offsets from the coil's middle."""
    layer, ring = divmod(i, 3) if i < 6 else (2, i - 6)
    rad = (31.0, 22.0, 13.0)[ring] - layer * 1.5
    return [(math.cos(k / STEPS * math.tau) * rad, -layer * 6.5 + math.sin(k / STEPS * math.tau) * rad * 0.34,
             layer * 7 + math.sin(k / STEPS * math.tau) * rad * 0.9) for k in range(STEPS + 1)]


def slipped(ring: list, i: int, k: float, cx: float) -> list:
    """Wrap `i` on its way (k = 0..1) from the ball to the coil."""
    goal = coil(i)[:-1]
    ring = ring[:-1]
    goal = [(cx + x, GY - 13 + y, z) for x, y, z in goal]
    best = None
    for way in (1, -1):
        for off in range(0, STEPS, 2):
            match = [goal[(way * j + off) % STEPS] for j in range(STEPS)]
            cost = sum((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2 for a, b in zip(ring, match))
            if best is None or cost < best[0]:
                best = (cost, match)
    assert best
    e = ease(k)
    out = [tuple(lerp(a[j], b[j], e) for j in range(3)) for a, b in zip(ring, best[1])]
    return out + out[:1]


def lashing(rope: Rope, x: float, y: float, z: float, ang: float, wide: float, r: float, turns: int = 3) -> None:
    """A pulled-tight knot: the rope wound a few times round itself at (x, y), across the way `ang` points."""
    ca, sa = math.cos(ang), math.sin(ang)
    for i in range(turns):
        off = (i - (turns - 1) / 2) * r * 1.75
        half = wide * (1.12 if 0 < i < turns - 1 else 0.92)
        pts = []
        for k in range(9):
            v = k / 4 - 1  # across the rope, bulging toward the viewer
            along = off + v * r * 0.55
            pts.append((x + along * ca - v * half * sa, y + along * sa + v * half * ca, z + 5 * math.sqrt(1 - v * v * 0.98)))
        rope.strand(pts, r, slide=i * 2.0)


def fray(c: Canvas, x: float, y: float, ang: float, spread: float = 1.0, size: float = 1.0) -> None:
    """The loose end of the rope, come apart into a tassel: one flared brush, ragged at the tip."""
    ca, sa = math.cos(ang), math.sin(ang)

    def at(u: float, v: float) -> tuple[float, float]:  # u along the rope, v across it
        return x + (u * ca - v * sa) * size, y + (u * sa + v * ca) * size

    lengths = (11.5, 14.0, 12.5, 15.5, 13.0, 14.5, 11.0)
    for i in (0, 6, 1, 5, 2, 4, 3):
        v = (i - 3) / 3
        n = lengths[i]
        wide = 4.4 + 2.2 * spread
        pts = [(*at(-2, v * 3.0), 2.0 * size), (*at(n * 0.55, v * wide * 0.8), 2.0 * size), (*at(n, v * wide * (1.15 + 0.2 * abs(v))), 0.8)]
        c.solid(tube(pts, smooth=4), FRAY, EDGE, bands=(0.2, 0.62), seam=ROPE[1])


def arm(rope: Rope, pts: list, z: float, r: float = 4.7, slide: float = 0.0) -> tuple[float, float, float]:
    """A loose end along (x, y) points, with a stopper knot where it frays. Returns its tip and which way it points."""
    path = spline([(float(a), float(b)) for a, b in pts], 8)
    n = len(path) - 1
    rope.strand([(x, y, lerp(-6, z, min(1.0, 3 * i / n))) for i, (x, y) in enumerate(path)], r, slide)
    (x1, y1), (x2, y2) = path[-2], path[-1]
    ang = math.atan2(y2 - y1, x2 - x1)
    lashing(rope, x2 - math.cos(ang) * 3, y2 - math.sin(ang) * 3, z + 2, ang, 6.6, 3.1, 2)
    return x2 + math.cos(ang) * 2, y2 + math.sin(ang) * 2, ang


def eyes(c: Canvas, hollow: set, cx: float, cy: float, mode: str, cross_: float, gape: float) -> None:
    """Two round eyes looking at each other, only where the hollow shows between the strands."""
    fx, fy = cx + FACE[0] * R, cy + FACE[1] * R
    if gape > 0:
        c.put(disc(fx, fy + 11, 9.5, 3 + 5.5 * gape), MOUTH[0], only=hollow)
        c.put(disc(fx, fy + 13 + 4 * gape, 6, 3.2 * gape + 0.6), MOUTH[1], only=hollow)
    for side in (-1, 1):
        ex, ey = fx + side * 7.4, fy - (3.5 if gape > 0 else 0)
        if mode == 'shut':
            for q in (-3, 3):
                for j in range(8):
                    p = (ex + side * (4 - j), ey + q * (1 - j / 7))
                    c.put([p, (p[0], p[1] + 1)], EYE[0], only=hollow)
            continue
        rx, ry = (7.2, 8.2) if mode == 'wide' else (6.8, 7.2)
        white = disc(ex, ey, rx, ry) & hollow
        c.put(disc(ex, ey, rx + 1, ry + 1), CORE[0], only=hollow)
        c.put(white, EYE[0])
        c.put([p for p in white if p[1] > ey + ry * 0.5], EYE[1])
        pr = 2.1 if mode == 'wide' else 2.7
        px = ex - side * cross_ * 3.6 - 0.4
        c.put(disc(px, ey + 0.8, pr, pr + 0.5), EYE[2], only=white)
        c.put([(px - 1, ey - 0.8)], EYE[0], only=white)


# ── The whole knot ─────────────────────────────────────────────────────────────────────────────

RIGHT = [(98, 94), (111, 95), (116, 84), (113, 73)]


def paint_knot(
    c: Canvas,
    dx: float = 0.0,
    lift: float = 0.0,
    squash: float = 0.0,
    roll: float = 0.0,
    opening: float = 0.0,
    jaw: float = 0.0,
    slide: float = 0.0,
    left: list | None = None,
    right: list | None = None,
    left_z: float = 16.0,
    spread: tuple[float, float] = (1.0, 1.0),
    mode: str = 'open',
    cross_: float = 1.0,
    gape: float = 0.0,
    slips: list | None = None,
    crown: float = 1.0,
    brow: float = 0.0,
) -> tuple[float, float, float]:
    """
    The knot facing left. `roll` turns it, `opening` widens the hollow, `jaw` lowers the strand under it,
    `slide` runs the rope through itself, `slips` (0..1 per wrap) lets wraps fall into the coil and `crown`
    loosens the knot on top; `brow` lifts the brows. Returns the left end's tip and direction.
    """
    sx, sy = 1 + 0.09 * squash, 1 - 0.1 * squash
    cx = HOME[0] + dx
    cy = GY - 1 - THICK - R * 1.02 * sy - lift
    rope = Rope()
    slips = slips or [0.0] * len(WRAPS)
    for i, k in enumerate(slips):
        ring = [(cx + x * R * sx, cy + y * R * sy, z * R) for x, y, z in wrap(i, opening, roll, jaw)]
        rope.strand(slipped(ring, i, k, cx) if k > 0 else ring, THICK, slide * (1 if i % 2 else -1))
    held = 1 - sum(slips) / len(slips)
    tips = []
    if crown > 0:  # the knot tied on top, its two short ends sticking up
        kx, ky, ka = cx + 8 + 24 * roll, cy - (R + 7) * sy + 9 * (1 - crown), roll * 0.8 + 0.12
        for way in (-1, 1):
            a = -math.pi / 2 + ka + way * (0.75 + 0.7 * (1 - crown))
            ex, ey = kx + math.cos(a) * 10, ky + math.sin(a) * 10
            rope.strand([(kx, ky, 4), (ex, ey, 6)], 3.4)
            tips.append(((ex, ey, a), 0.9, 0.55))
        lashing(rope, kx, ky, 13, ka, 6.0 + 1.5 * (1 - crown), 3.4)
    if mode != 'shut':  # two stiff scraps of rope for brows
        for side in (-1, 1):
            bx, by = cx + FACE[0] * R + side * 8, cy - 10.5 - brow - 14 * opening
            rope.strand([(bx + side * 7, by - 3.6 - brow * 0.3, 33), (bx, by, 36), (bx - side * 5.5, by + 3.8, 36)], 3.0)
    if left is not None:
        whip = arm(rope, [(x + dx, y) for x, y in left], left_z, slide=slide)
        tips.append((whip, spread[0], 1.0))
    if right is not None:
        tips.append((arm(rope, [(x + dx, y) for x, y in right], 4, slide=-slide), spread[1], 1.0))
    # The dark inside, seen only where no near strand covers it.
    sunk = 1 - held
    inside = ball(cx, cy + 16 * sunk, R * sx * 0.97, R * sy * (0.97 - 0.6 * sunk)) if held > 0.45 else {}
    hollow = {p for p, v in inside.items() if p not in rope.near or rope.near[p][0] < v[0] * 0.55}
    for p in hollow:
        rope.near.pop(p, None)
    for (x, y, a), s, size in tips:
        fray(c, x, y, a, s, size)
    c.put(hollow, CORE[0], EDGE)
    rope.paint(c, cx, cy, R + THICK, 0.42 * held)
    if hollow:
        eyes(c, hollow, cx, cy, mode, cross_, gape)
    return whip if left is not None else (cx, cy, 0.0)


def frame(state: str, f: int):
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        # It strains against itself: squeezes tight, eases, and the far end twitches twice.
        a, b = wave01(f, n), wave01(f, n, -0.2)
        tw = (0, 0, 0, 0, 6, -4, 5, 0)[f]
        paint_knot(c, squash=0.75 * a, roll=0.1 * b, opening=0.06 * a, slide=3.0 * b, brow=-1.2 * a,
                   left=[(52, 92), (37, 97 + 1.5 * a), (26 - 2 * b, 89 + 2 * a), (24 - 4 * b, 76 + 3 * a)],
                   right=[(98, 94), (111, 95), (116 + tw * 0.3, 84), (113 + tw, 73 + abs(tw) * 0.5)],
                   spread=(1 + 0.15 * b, 1 + 0.1 * tw))
    elif state == 'attack':
        # Sink; swing the end up and round overhead in an open curl; whip it out low; reel it in.
        poses = (
            dict(dx=3, squash=0.9, roll=0.1, left=[(52, 90), (38, 97), (27, 86), (27, 71)]),
            dict(dx=6, squash=-0.2, roll=0.24, jaw=0.2, gape=0.3, mode='wide', left=[(48, 82), (28, 68), (24, 44), (38, 24)]),
            dict(dx=9, squash=-0.7, roll=0.36, jaw=0.4, gape=0.7, mode='wide', left=[(46, 80), (24, 54), (32, 18), (62, -6), (90, -20)]),
            dict(dx=0, squash=-0.4, roll=0.0, jaw=0.45, gape=1, mode='wide', left=[(50, 82), (42, 52), (24, 24), (-2, 10), (-24, 18)]),
            dict(dx=-6, squash=0.9, roll=-0.3, jaw=0.45, gape=1, mode='wide', left=[(58, 88), (38, 78), (16, 80), (-6, 90), (-26, 94)]),
            dict(dx=-5, squash=0.5, roll=-0.24, jaw=0.3, gape=0.6, mode='wide', left=[(56, 88), (40, 84), (22, 96), (2, 104), (-14, 96)]),
            dict(dx=-2, squash=0.1, roll=-0.1, jaw=0.1, gape=0.2, left=[(54, 92), (38, 104), (20, 105), (9, 93)]),
            dict(dx=0, squash=-0.1, roll=0.0, left=[(52, 92), (36, 100), (24, 93), (21, 80)]),
        )
        tip = paint_knot(c, right=RIGHT, **poses[f])
        if f == 4:
            for ox, oy, big in ((-14, -12, True), (-12, 13, True), (4, -14, False)):
                spark(c, tip[0] + ox, tip[1] + oy, big=big)
    elif state == 'hurt':
        k = (1.0, 0.75, 0.4, 0.1)[f]
        paint_knot(c, dx=5 * k, lift=3 * k, squash=-0.5 * k, roll=0.3 * k, opening=0.1 * k, mode='shut',
                   left=[(52, 92), (36, 100), (24 - 2 * k, 94 + 6 * k), (20, 80 + 10 * k)],
                   right=[(98, 94), (111, 92 - 4 * k), (117, 80 - 6 * k), (115 + k, 70 - 8 * k)], spread=(1 + 0.4 * k, 1 + 0.4 * k))
    else:
        slips = [[min(1.0, max(0.0, (f - 0.4 - j * 0.45) / 1.8)) for j in (7, 6, 1, 3, 0, 5, 2, 4)][i] for i in range(8)]
        if f >= 5:
            slips = [1.0] * 8
        # The near end stays: the last thing left is an ordinary coil of rope with a frayed end.
        near = ease(min(1.0, f / 5))
        left = [(lerp(52, 58, near), lerp(94, 108, near)), (lerp(37, 44, near), lerp(102, 113, near)), (26, lerp(104, 113, near)), (17, lerp(104, 112, near))]
        right = [(98, 92 + 2 * f), (105, 100 + 2 * f), (111, 106 + f), (115, 108 + 0.5 * f)] if f < 4 else None
        if f < 7:
            paint_knot(c, slips=slips, mode='shut', opening=0.05 * f, crown=max(0.0, 1 - f * 0.5), left=left, right=right,
                       spread=(1 + 0.12 * f, 1 + 0.12 * f))
        c.outline()
        if f >= 6:
            for i, x in enumerate((46, 76, 104)):
                poof(c, x, GY - 14 - 5 * (i == 1), (0.22, 0.6)[f - 6], 1.15, salt=4 + i)
        c.outline()
        return c.image(*AT)
    c.outline()
    im = c.image(*AT)
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im
