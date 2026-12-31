"""
Many-Eyed Cloud (judging, spying, being too sure of what you see): a puffy purple cloud with eight
cartoon eyes that all look somewhere else, so it stares hard and sees nothing properly. It squeezes
them shut, swells, and snaps them open in one glare of pale light. When beaten, its eyes go dizzy and
close one by one while it thins to clear air. Painted by paint_foes.py (`many-eyed-cloud`);
AI-drafted, needs human review.

Everything is placed around the cloud's centre by `Place`, so puffs and eyes swell and squash
together. Each eye has its own numbers (`EYES`), its own wandering (`WANDER`) and its own blink.
"""

from __future__ import annotations

import math

from PIL import Image

from foe_engine import Canvas, Surf, ball, disc, ease, fine, flash, hexc, poly, ramp, spline, tube, union
from paint_foes import FRAMES

PUFF = ramp('6a42a4', '8a5fc8', 'ab83e4', 'cbabf4', 'ecdcff')
BACK = ramp('4e2d80', '6a42a4', '7a50b6', '8f65cc', 'ab83e4')  # the puffs behind
EDGE = hexc('1f1038')
WHITE = ramp('c9c4e6', 'f6f3ff')  # the shaded top and the white of an eye
PUPIL = hexc('1a1026')
GLINT = hexc('ffffff')
IRIS = {
    'teal': ramp('12776f', '3cc9b0'),
    'amber': ramp('b8661a', 'ffb93c'),
    'rose': ramp('a82c62', 'f4709c'),
}
LIGHT = ramp('c4aef0', 'f6dc92', 'fff0b8', 'ffffff')  # the glare, from its rim to its middle

Pt = tuple[float, float]

# (x, y, radius, breathing phase) around the centre: a few big, uneven puffs, wider than tall, that
# get smaller toward the back, where it trails off as it drifts.
FRONT = [(0, 1, 24, 0.0), (-26, 3, 16, 0.4), (-12, -15, 17, 0.15), (13, -17, 16, 0.7), (27, 2, 16, 0.45),
         (-31, 16, 10, 0.55), (-14, 20, 13, 0.65), (8, 21, 14, 0.9), (27, 18, 11, 0.25), (39, 15, 8, 0.0)]
BEHIND = [(1, -28, 10, 0.5), (29, -14, 10, 0.8), (-32, -9, 9, 0.75), (41, 5, 7, 0.3), (47, 18, 4.5, 0.85)]

# (x, y, radius, iris). The first is the big one that thinks it is in charge.
EYES = [
    (-15, 1, 10.5, 'teal'),
    (11, -9, 7.5, 'amber'),
    (-8, -23, 5.6, 'rose'),
    (16, 12, 6.2, 'rose'),
    (-32, -11, 4.6, 'amber'),
    (-7, 22, 5.0, 'amber'),
    (31, -4, 4.6, 'teal'),
    (13, -28, 4.4, 'teal'),
]
# Where each eye looks over the idle loop: it holds a direction, then moves on.
W, E, N, S = (-1.0, 0.1), (1.0, 0.0), (0.1, -1.0), (-0.1, 1.0)
NW, NE, SW, SE = (-0.75, -0.7), (0.75, -0.7), (-0.75, 0.7), (0.75, 0.7)
MID = (0.0, 0.0)
WANDER = [
    (W, W, W, SW, S, S, SW, W),
    (NE, NE, E, E, E, SE, E, NE),
    (N, NW, W, W, NW, N, NE, N),
    (S, S, SE, E, SE, S, SW, S),
    (SW, W, NW, N, N, NW, W, SW),
    (E, E, SE, S, SW, S, SE, E),
    (NE, N, N, NW, N, NE, E, E),
    (NW, NW, N, NE, NE, NE, N, NW),
]
BLINK = (6, 2, 4, 0, 7, 3, 5, 1)  # the frame each eye is shut on
REST = (0.72, 0.9, 1.0, 0.68, 1.0, 0.82, 0.95, 1.0)  # how far each lid is lifted at rest


class Place:
    """The cloud's centre with its squash, turned a little by `tilt`."""

    def __init__(self, x: float, y: float, sx: float = 1.0, sy: float = 1.0, tilt: float = 0.0) -> None:
        self.x, self.y, self.sx, self.sy = x, y, sx, sy
        self.c, self.s = math.cos(tilt), math.sin(tilt)

    def __call__(self, u: float, v: float) -> Pt:
        u, v = u * self.c - v * self.s, u * self.s + v * self.c
        return (self.x + u * self.sx, self.y + v * self.sy)

    @property
    def k(self) -> float:
        return math.sqrt(self.sx * self.sy)


def puffs(at: Place, items: list, t: float, thin: float = 0.0) -> Surf:
    """
    Breathing puffs (t: 0..1 round the loop). `thin` shrinks them. They share the light of the whole
    cloud as well as their own, so it looks like one soft body and not a bunch of grapes.
    """
    out = []
    for x, y, r, ph in items:
        r = (r + 0.9 * math.sin((t + ph) * math.tau)) * (1 - thin)
        if r > 1.5:
            px, py = at(x * (1 - thin * 0.8), y * (1 - thin * 0.8))
            out.append(ball(px, py, r * at.sx, r * at.sy))
    if not out:
        return {}
    k = 1 - thin * 0.7
    soft: Surf = {}
    for (x, y), (h, nx, ny, _, s, u) in union(*out).items():
        gx = max(-0.95, min(0.95, (x - at.x) / (46 * at.sx * k)))
        gy = max(-0.95, min(0.95, (y - at.y) / (40 * at.sy * k)))
        nx, ny = nx * 0.55 + gx * 0.42, ny * 0.55 + gy * 0.42
        soft[(x, y)] = (h, nx, ny, math.sqrt(max(0.0, 1 - nx * nx - ny * ny)), s, u)
    return soft


def stroke(pts: list[Pt], thick: bool = False) -> list[Pt]:
    """An unbroken pixel line through the points, two pixels deep when thick."""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        out += [(math.floor(x0 + (x1 - x0) * i / n), math.floor(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]
    return out + ([(x, y + 1) for x, y in out] if thick else [])


def wisp_at(c: Canvas, x: float, y: float, ln: float, r: float, lift: float) -> None:
    """A torn-off shred of cloud: a flat little streak, thick in the middle."""
    c.solid(tube([(x - ln, y + 1, 0.6), (x - ln * 0.35, y - r * 0.4, r), (x + ln * 0.3, y, r * 0.8), (x + ln, y - 1.5, 0.6)]), PUFF[1:], PUFF[1],
            bands=(0.2, 0.5, 0.8), lift=lift, seam=False)


def eye(c: Canvas, x: float, y: float, r: float, iris: str, look: Pt = MID, lid: float = 1.0, mode: str = 'open',
        slope: float = 0.0, small: bool = False, right: bool = False, lit: bool = False,
        flare: bool = False) -> None:
    """
    One eye in its puffy socket. `lid` is how far the lid is lifted (1 all the way); `slope` drops
    the lid toward the left. Modes: open, shut (a blink), squeeze (screwed up tight), dizzy.
    """
    socket = c.solid(ball(x, y, r + 2.6, r + 2.4), PUFF, PUFF[0], lift=0.14, seam=PUFF[1])
    if flare:  # the eye flashes: its socket is lit up
        c.put(socket, LIGHT[1], EDGE)
    if mode == 'squeeze':
        d = -1 if right else 1
        w, h = r * 0.95, r * 0.55
        c.put(stroke([(x - w * d, y - h), (x + w * 0.75 * d, y), (x - w * d, y + h)], r > 7), EDGE)
        if lit:  # light leaking out between the lids
            c.put(stroke([(x - w * d, y), (x + w * 0.1 * d, y)]), LIGHT[3])
        return
    if mode == 'shut':
        c.put(stroke(spline([(x - r, y - r * 0.05), (x, y + r * 0.5), (x + r, y - r * 0.05)]), r > 5.5), EDGE)
        for a in (-0.65, 0, 0.65):  # lashes
            lx, ly = x + a * r, y + r * (0.5 - 0.45 * abs(a)) + 1
            c.put(stroke([(lx, ly), (lx + a * r * 0.4, ly + max(1.5, r * 0.28))]), EDGE)
        return
    white = disc(x, y, r)
    c.put(disc(x, y, r + 1), EDGE)
    c.put(white, WHITE[1])
    if mode == 'dizzy':
        turns, n = (1.9 if r > 7 else 1.3), 30
        c.put(stroke([(x + math.cos(i / n * turns * math.tau + r) * r * 0.86 * i / n,
                                     y + math.sin(i / n * turns * math.tau + r) * r * 0.86 * i / n) for i in range(n + 1)], r > 9), IRIS[iris][0])
    else:
        ir = r * (0.42 if small else 0.6)
        n = math.hypot(*look) or 1
        far = min(1.0, n) * (r - ir * 0.9)
        ix, iy = x + look[0] / n * far, y + look[1] / n * far
        c.put(fine(p for p in disc(ix, iy, ir) if p in white), IRIS[iris][0])
        c.put(fine(p for p in disc(ix, iy + 0.6, ir - 1) if p in white), IRIS[iris][1])
        c.put(fine(p for p in disc(ix, iy, max(1.1, ir * 0.55)) if p in white), PUPIL)
        g = 2 if r > 7 else 1
        c.put([(ix - ir * 0.45 + i, iy - ir * 0.55 + j) for i in range(g) for j in range(g)], GLINT, only=white)
    cut = y - r + (1 - lid) * r * 1.75
    top = fine(p for p in white if p[1] + 0.5 < cut + (x - p[0]) * slope)
    if top:
        c.put(top, PUFF[2])
        c.put(fine(p for p in top if p[1] < y - r * 0.45 and p[0] < x), PUFF[3])
        c.put(fine(p for p in top if (p[0], p[1] + 1) in white and (p[0], p[1] + 1) not in top), EDGE)
    elif mode == 'open' and r > 5:  # the lid's shadow on a wide eye
        c.put(fine(p for p in white if p[1] < y - r * 0.72 and c.px[p] == WHITE[1]), WHITE[0])


def beam(c: Canvas, at: Place, k: float) -> None:
    """The glare: a cone of pale light thrown left from its face. k = 1 is the full flash."""
    x0, y0 = at(8, 1)
    reach = (x0 - 3) * (0.8 + 0.2 * k)
    wide = 0.6 * (0.4 + 0.6 * k)
    for tone, a, far in ((0, 1.0, 0.95), (1, 0.8, 0.975), (2, 0.55, 0.99), (3, 0.24, 1.0)):
        a *= wide
        rim = [(x0 - math.cos(a * (i / 12 - 1)) * reach * far, y0 + math.sin(a * (i / 12 - 1)) * reach * far) for i in range(25)]
        c.put(poly([(x0, y0)] + rim), LIGHT[tone])


def motes(c: Canvas, pts: list[tuple[float, float, int]]) -> None:
    """Leftover flecks of light."""
    for x, y, big in pts:
        c.put(disc(x, y, 1.2 + big), LIGHT[2], LIGHT[0])


def paint_cloud(c: Canvas, at: Place, t: float, eyes: list[dict], thin: float = 0.0, lift: float = 0.0) -> None:
    c.solid(puffs(at, BEHIND, t, min(1.0, thin * 1.9)), BACK, EDGE, lift=lift, seam=False)
    c.solid(puffs(at, FRONT, t, thin), PUFF, EDGE, lift=lift, seam=EDGE)
    for (x, y, r, iris), how in zip(EYES, eyes):
        if how is None:
            continue
        px, py = at(x * (1 - thin * 0.7), y * (1 - thin * 0.7))
        eye(c, px, py, r * at.k * (1 - thin * 0.25), iris, right=x > 0, **how)


def wandering(f: int) -> list[dict]:
    """Every eye on its own errand, blinking on its own frame."""
    out = []
    for i in range(len(EYES)):
        since = (f - BLINK[i]) % 8
        if since == 0:
            out.append(dict(mode='shut'))
        else:
            out.append(dict(look=WANDER[i][f % 8], lid=0.5 if since == 1 else REST[i]))
    return out


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    t = f / n
    if state == 'idle':
        s = math.sin(t * math.tau)
        breath = 0.025 * math.sin(t * math.tau + 1.2)
        at = Place(69 + 1.5 * math.cos(t * math.tau), 62 + 2.6 * s, 1 + breath, 1 - breath)
        paint_cloud(c, at, t, wandering(f))
    elif state == 'attack':
        x, y, sx, sy = (
            (70, 65, 1.02, 0.95), (71, 69, 1.05, 0.86), (71, 63, 1.03, 1.08), (69, 62, 1.09, 1.16),
            (79, 62, 0.87, 1.05), (76, 63, 0.92, 1.0), (71, 63, 1.01, 0.96), (70.5, 62, 1.0, 1.0),
        )[f]
        at = Place(x, y, sx, sy)
        if f == 0:
            eyes = [dict(look=WANDER[i][0], lid=0.38) for i in range(8)]
        elif f < 4:
            eyes = [dict(mode='squeeze', lit=f == 3)] * 8
        elif f < 6:
            eyes = [dict(look=W, small=True, lid=(0.86, 0.72)[f - 4], slope=-0.35, flare=f == 4)] * 8
            beam(c, at, (1.0, 0.45)[f - 4])
        else:
            eyes = wandering(f) if f == 7 else [dict(mode='shut') if i % 3 == 1 else dict(look=W if i % 2 else WANDER[i][6], lid=0.55) for i in range(8)]
        paint_cloud(c, at, t, eyes, lift=(0, 0, 0.03, 0.1, 0.12, 0.04, 0, 0)[f])
        if f == 6:
            motes(c, [(14, 52, 1), (24, 72, 0), (9, 82, 0), (22, 38, 0)])
    elif state == 'hurt':
        x, y, sx, sy = ((78, 64, 0.88, 1.08), (73, 66, 1.05, 0.86), (75, 64, 0.97, 1.04), (72, 62, 1.0, 1.0))[f]
        at = Place(x, y, sx, sy, (0.12, 0.08, 0.03, 0)[f])
        eyes = [
            [dict(mode='squeeze') if i % 3 else dict(look=MID, small=True) for i in range(8)],
            [dict(mode='squeeze')] * 8,
            [dict(mode='dizzy') if i in (0, 3, 6) else dict(look=WANDER[i][3], lid=0.6) for i in range(8)],
            [dict(look=WANDER[i][5], lid=0.75) for i in range(8)],
        ][f]
        paint_cloud(c, at, t, eyes)
    else:
        death(c, f)
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


# The frame each eye closes on as it is beaten, and the one it is gone by: the big one lasts longest.
CLOSES = (5, 4, 2, 3, 1, 2, 1, 3)


def death(c: Canvas, f: int) -> None:
    """Dizzy eyes, closing one by one, while the cloud thins into wisps that drift up and away."""
    thin = (0.0, 0.04, 0.16, 0.32, 0.5, 0.66, 0.82, 1.0)[f]
    at = Place((72, 69, 73, 70, 71, 70, 70, 70)[f], (65, 64, 64, 64, 64, 63, 62, 60)[f], (1.04, 0.98, 1.02, 1, 1, 1, 1, 1)[f],
               (0.92, 1.02, 0.98, 1, 1, 1, 1, 1)[f], (0.08, -0.08, 0.06, -0.04, 0, 0, 0, 0)[f])
    eyes: list = []
    for close in CLOSES:
        if f > close + 1:
            eyes.append(None)
        elif f >= close:
            eyes.append(dict(mode='shut'))
        else:
            eyes.append(dict(mode='dizzy', lid=0.6 if f == close - 1 else 1.0))
    # Shreds of cloud come loose and drift outward, getting paler and thinner.
    if f >= 2:
        k = (f - 2) / 5
        for i in range(7):
            if f == 7 and i not in (1, 4, 5):
                continue
            a = i / 7 * math.tau + 0.5
            d = 33 + 9 * ease(k)
            wisp_at(c, 70 + math.cos(a) * d * 1.05, 60 + math.sin(a) * d * 0.9 - 6 * k, 11 - 4 * k - i % 3, 4.2 - 2.6 * k, 0.1 + 0.4 * k)
    if f < 7:
        paint_cloud(c, at, f / 8, eyes, thin=thin, lift=0.12 * f / 6)
