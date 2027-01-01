"""
Brick Golem (the pride of Babel, Genesis 11:1-9): a walking, half-built brick tower that thinks it will
reach the sky. Two stepped storeys of burnt brick with black tar for mortar (11:3), window eyes under
heavy lintels, a kiln's arch for a mouth with the fire still burning in it, fists of stacked brick and a
little pennant on its unfinished top. It slams both fists down. Its second, heavy attack (`heavy`) stokes
the kiln until the tar between its bricks glows, then blasts the fire out; the game draws the ball, which
leaves from MOUTH. EXTRAS: a rocking stomp (`move`), sinking into itself behind its fists (`guard`) and
toppling its top storey onto the hero (`trick`).
Painted by paint_foes.py (`brick-golem`); AI-drafted, needs human review.

Every part is a `wall`: a tapering block in a turned frame (`At`), seen from one corner, so that it has a
lit face on the left and a shaded one on the right. A pose is a dict of the numbers in REST, and
frames blend between poses.
"""

from __future__ import annotations

import math
from typing import Callable, Optional

from PIL import Image

from foe_engine import GY, Canvas, Color, ball, disc, fine, flash, hexc, lerp, noise, poly, ramp, tube

Pt = tuple[float, float]

EDGE = hexc('25100f')
TAR = ramp('2b1716', '45241d')
#              shade     body      light     top edge
BRICKS = (
    ramp('8e3a28', 'b9533a', 'd2704c', 'eb9a6c'),
    ramp('9c4a2a', 'c9683a', 'de8850', 'f3b27a'),
    ramp('7f3230', 'a54640', 'c0614f', 'dd8a70'),
)
SIDE = (  # the same bricks on the face turned from the light
    ramp('5c2424', '7c342c', '924434', 'a85640'),
    ramp('66302a', '8a4530', '9f563a', 'b66a48'),
    ramp('522026', '6e2d30', '843c38', '9a4e44'),
)
FAR_K = 0.72  # the far arm and leg are this much darker
FIRE = ramp('5a1410', 'a82a14', 'e85a1a', 'ffa62e', 'ffe070', 'fffbdc')
PUPIL = hexc('3a1410')
FLAG = ramp('5a2a7a', '8446a8', 'b07ad0')
POLE = ramp('6a4526', 'b0804a')
DUST = ramp('9a7a66', 'c0a088', 'dcc4ac')
DUST_EDGE = hexc('5c4438')
ROW, LONG = 6.0, 11.0  # one brick


class At:
    """A turned, stretched frame: local (u right, v down) to the cell and back."""

    def __init__(self, x: float, y: float, a: float = 0.0, sx: float = 1.0, sy: float = 1.0) -> None:
        self.x, self.y, self.a, self.sx, self.sy = x, y, a, sx, sy
        self.c, self.s = math.cos(a), math.sin(a)

    def __call__(self, u: float, v: float) -> Pt:
        u, v = u * self.sx, v * self.sy
        return (self.x + u * self.c - v * self.s, self.y + u * self.s + v * self.c)

    def inv(self, x: float, y: float) -> Pt:
        x, y = x - self.x, y - self.y
        return ((x * self.c + y * self.s) / self.sx, (-x * self.s + y * self.c) / self.sy)

    def sub(self, u: float, v: float, a: float = 0.0) -> 'At':
        return At(*self(u, v), self.a + a, self.sx, self.sy)


def dim(c: Color, k: float) -> Color:
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k + 8 * (1 - k)))


def wall(c: Canvas, at: At, wb: float, wt: float, h: float, salt: int = 0, corner: float = 0.42, k: float = 1.0,
         heat: Optional[Callable[[float, float], float]] = None, slide: float = 0.0, long: float = LONG) -> set:
    """
    A block of brickwork standing on `at`: half widths `wb` at the foot and `wt` at the top, `h` high.
    `corner` (-1..1) is where its near edge runs, `heat(x, y)` (0..1) makes the tar glow, and `slide` pushes
    every other course sideways.
    """
    pts = poly([at(-wb - 1, 0), at(-wt - 1, -h), at(wt + 1, -h), at(wb + 1, 0)])
    rows = max(1, round(h / ROW))
    rh = h / rows
    done = {}
    for x, y in pts:
        u, v = at.inv(x + 0.5, y + 0.5)
        up = min(h - 0.01, max(0.0, -v))
        row = int(up / rh)
        hw = lerp(wb, wt, up / h)
        u -= slide * (1 if row % 2 else -1)
        if abs(u) > hw:
            continue
        edge_u = corner * hw
        left = u < edge_u
        # Bricks are laid from the corner outward, and look shorter on the face turned away.
        run = (edge_u - u) if left else (u - edge_u) * 1.7
        n = run / long + (0.5 if row % 2 else 0.0)
        i, across, rise = int(n), (n % 1) * long, up % rh
        kind = int(noise(i + (0 if left else 31), row, salt) * 2.99)
        tones = (BRICKS if left else SIDE)[kind]
        if rise < 1.0 or across < (1.0 if left else 1.6) and run > 1.2:
            col = TAR[0]
            g = heat(x, y) if heat else 0.0
            if g > 0.12:
                col = FIRE[min(4, 1 + int(g * 3.6))]
        elif rise > rh - 1.15:
            col = tones[3 if left and up > h - rh else 2]
        elif rise < 2.0:
            col = tones[0]
        elif left and run < 1.3:
            col = tones[3]  # the near edge catches the light
        else:
            col = tones[1]
            if noise(i * 7 + int(across / 2), row * 5 + int(rise / 2), salt + 3) > 0.9:
                col = tones[0]
        done[(x, y)] = dim(col, k) if k < 1 else col
    near = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for (x, y), col in done.items():
        if any((x + a, y + b) not in done and (x + a, y + b) in c.px for a, b in near):
            col = EDGE
        c.put(fine([(x, y)]), col, EDGE)
    return fine(done)


def brick(c: Canvas, at: At, w: float = 6.0, h: float = 5.5, kind: int = 1) -> None:
    """One loose brick."""
    shape = poly([at(-w, 0), at(-w, -h), at(w, -h), at(w, 0)])
    t = BRICKS[kind]
    for x, y in shape:
        u, v = at.inv(x + 0.5, y + 0.5)
        side = u > w * 0.55
        col = (SIDE[kind] if side else t)[3 if -v > h - 1.3 else 0 if -v < 1.3 else 1]
        hit = any((x + a, y + b) not in shape and (x + a, y + b) in c.px for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        c.put(fine([(x, y)]), EDGE if hit else col, EDGE)


def limb(c: Canvas, a: Pt, b: Pt, w: float, k: float, salt: int) -> None:
    """A stack of bricks from a to b."""
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    at = At(*a, math.atan2(b[0] - a[0], -(b[1] - a[1])))
    wall(c, at, w, w, max(4.0, d), salt, 0.3, k, long=w * 1.5)


def elbow(a: Pt, b: Pt, l: float, side: float) -> Pt:
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1e-6
    out = math.sqrt(max(0.0, l * l - d * d / 4))
    return ((a[0] + b[0]) / 2 - dy / d * out * side, (a[1] + b[1]) / 2 + dx / d * out * side)


def arm(c: Canvas, sh: Pt, fist: Pt, side: float, k: float, turn: float, heat, salt: int, size: float = 1.0) -> None:
    e = elbow(sh, fist, 15.5, side)
    c.put(disc(*sh, 6.5), TAR[1] if k == 1 else TAR[0], EDGE)
    limb(c, sh, e, 5.4, k, salt)
    limb(c, e, fist, 5.4, k, salt + 1)
    c.put(disc(*e, 3.2), TAR[1], EDGE)
    at = At(*fist, turn)
    wall(c, at.sub(0, 9 * size), 10.5 * size, 10.5 * size, 18 * size, salt + 2, 0.4, k, heat, long=9)


def eye(c: Canvas, at: At, w: float, h: float, mode: str, look: Pt, slant: float, hot: float) -> None:
    """A window with the fire behind it, under a lintel that frowns."""
    if mode == 'shut':
        d = 1 if slant > 0 else -1
        for dy in (0, 1):
            pts = [at(-w * d, -h * 0.5 + dy), at(w * 0.8 * d, dy - 0.5), at(-w * d, h * 0.5 + dy)]
            for a, b in zip(pts, pts[1:]):
                n = 16
                c.put([(math.floor(lerp(a[0], b[0], i / n)), math.floor(lerp(a[1], b[1], i / n))) for i in range(n + 1)], FIRE[4], EDGE)
        return
    arch = [at(-w, h), at(-w, -h * 0.4)] + [at(-math.cos(a / 8 * math.pi) * w, -h * 0.4 - math.sin(a / 8 * math.pi) * h * 0.6) for a in range(1, 8)] + [at(w, -h * 0.4), at(w, h)]
    hole = poly(arch)
    c.put(fine((x + a, y + b) for x, y in hole for a in (-1, 0, 1) for b in (-1, 0, 1)), EDGE, EDGE)
    c.put(hole, FIRE[4 if hot < 0.6 else 5], EDGE)
    c.put(fine(p for p in hole if (p[0], p[1] + 2) not in hole), FIRE[3 if hot < 0.6 else 4], EDGE)
    r = (2.0 if mode == 'wide' else 2.5) * (w / 5)
    c.put(fine(p for p in disc(*at(look[0] * (w - r), look[1] * (h - r)), r, r + 0.6) if p in hole), PUPIL, EDGE)
    drop = -h - 2.4 if mode == 'wide' else -h + 2.0
    brick(c, at.sub(0, drop + 2, slant * (0.16 if mode == 'wide' else 0.34)), w + 2.6, 4.4, 1)


def kiln(c: Canvas, at: At, gape: float, hot: float, t: float) -> None:
    """The mouth: a brick arch with the fire behind it. `gape` opens it, `t` (0..1) flickers the flames."""
    w, h = 10.5 + 1.5 * gape, 4.5 + 13 * gape

    def arch(w: float, h: float) -> list[Pt]:
        r = min(w, h)
        return [at(-w, 0)] + [at(-math.cos(a / 12 * math.pi) * w, -(h - r * 0.8) - math.sin(a / 12 * math.pi) * r * 0.8) for a in range(13)] + [at(w, 0)]

    ring = poly(arch(w + 4.2, h + 4.2))
    for x, y in ring:  # the arch stones, set on end round the opening
        u, v = at.inv(x + 0.5, y + 0.5)
        a = math.atan2(-v - h * 0.3, u) / math.pi * 9 if -v > h * 0.3 else -v / 4.6 + 40
        col = EDGE if a % 1 < 0.2 else BRICKS[1][3 if (x - 2, y - 2) not in ring else 2]
        c.put(fine([(x, y)]), col, EDGE)
    c.put(fine((x + a, y + b) for x, y in ring for a, b in ((1, 0), (-1, 0), (0, -1)) if (x + a, y + b) not in ring and (x + a, y + b) in c.px), EDGE, EDGE)
    c.put(poly(arch(w + 1, h + 1)), EDGE, EDGE)
    for x, y in poly(arch(w, h)):
        u, v = at.inv(x + 0.5, y + 0.5)
        # Three tongues of flame rising from the bed of the fire.
        lick = 0.5 + 0.28 * math.sin(u * 0.75 + t * math.tau) + 0.16 * math.sin(u * 1.5 - t * math.tau * 2)
        q = (-v / h) / (lick + 0.45 * hot + 0.25)
        c.put(fine([(x, y)]), FIRE[5 if q < 0.2 + 0.25 * hot else 4 if q < 0.45 + 0.2 * hot else 3 if q < 0.75 else 2 if q < 1.05 else 1 if q < 1.4 else 0], EDGE)
    if gape > 0.25:  # two crooked brick teeth
        for u, kind in ((-5, 0), (4.5, 2)):
            brick(c, at.sub(u, -h * 0.98 + 4.2, 0.06 if u < 0 else -0.08), 2.8, 4.6, kind)


def pennant(c: Canvas, at: At, t: float, blow: float) -> None:
    """The flag of a tower that is proud of itself before it is finished."""
    foot, tip = at(0, 2), at(0, -17)
    for i in range(40):
        x, y = lerp(foot[0], tip[0], i / 39), lerp(foot[1], tip[1], i / 39)
        c.put([(x, y)], POLE[1], EDGE)
        c.put([(x + 1, y)], POLE[0], EDGE)
    up, low = [], []
    for i in range(9):
        q = i / 8
        wag = 1.9 * math.sin(t * math.tau - q * 5) * q
        x, y = tip[0] + 2 + q * 15, tip[1] + 4.5 + wag + blow * q * q * 9
        up.append((x, y - 4.5 * (1 - q) - 0.6))
        low.append((x, y + 4.5 * (1 - q) + 0.6))
    cloth = poly(up + low[::-1])
    for x, y in cloth:
        col = FLAG[2] if (x, y - 2) not in cloth else FLAG[0] if (x, y + 2) not in cloth else FLAG[1]
        c.put(fine([(x, y)]), col, EDGE)


REST = dict(
    x=0.0, y=0.0,  # the whole body
    tilt=0.0, sy=1.0,  # the lower storey, about its feet
    nod=0.0, hx=0.0, hy=0.0,  # the upper storey on top of it
    near=(95.0, 103.0), far=(32.0, 103.0), nt=0.0, ft=0.0,  # fists and their turn
    ne=-1.0, fe=1.0,  # which way the elbows point
    nl=(81.0, 120.0), fl=(54.0, 120.0),  # feet
    gape=0.0, heat=0.25, loose=0.0, top=0.0, slide=0.0, blow=0.0, lx=-0.7, ly=0.2,
)


def mixp(a: dict, b: dict, t: float) -> dict:
    return {k: tuple(lerp(p, q, t) for p, q in zip(a[k], b[k])) if isinstance(a[k], tuple) else lerp(a[k], b[k], t) for k in REST}


def pose(**kw) -> dict:
    return {**REST, **kw}


def paint(c: Canvas, p: dict, t: float = 0.0, eyes: str = 'glare', front: bool = True) -> At:
    """
    The golem in pose `p` (see REST). `heat` lights the tar around the kiln, `loose` makes the top bricks
    hop, `top` turns them, `front` draws the near arm over the face rather than behind it. Returns the kiln's frame.
    """
    sx = 1 / math.sqrt(p['sy'])
    body = At(67 + p['x'], 107 + p['y'], p['tilt'], sx, p['sy'])
    mouth = body.sub(-8, -7)
    mx, my = mouth(0, -6)
    reach = 10 + 62 * p['heat']

    def heat(x: float, y: float) -> float:
        d = math.hypot(x - mx, (y - my) * 0.9) / reach
        return max(0.0, 1.15 - d) * min(1.0, p['heat'] * 1.6 + 0.35)

    arm(c, body(-17, -29), p['far'], p['fe'], FAR_K, p['ft'], None, 40, 0.92)
    for foot, k, salt, hip in ((p['fl'], 0.8, 50, -11), (p['nl'], 1.0, 54, 12)):
        h = body(hip, -6)
        limb(c, (foot[0], foot[1] - 4), h, 7.5, k, salt)
        wall(c, At(foot[0] - 1, foot[1]), 11.5, 10.5, 6, salt + 1, 0.4, k)
    if not front:
        arm(c, body(19, -28), p['near'], p['ne'], 1.0, p['nt'], None, 60)
    # The upper storey stands behind the rim of the lower one, so that it can sink into it.
    head = body.sub(-1 + p['hx'], -35 + p['hy'], p['nod'])
    crown = head.sub(1, -25)
    for i, (u, v, a, kind) in enumerate(((-8, -5.5, 0.0, 2), (7, -5.5, 0.1, 0), (-5.5, -11, -0.12, 1))):
        hop = p['loose'] * (5 + 5 * noise(i, 1, 2))
        if i == 1:
            pennant(c, crown.sub(1.5, -4), t, p['blow'])
        brick(c, crown.sub(u + p['top'] * (i - 1) * 3, v - hop + 5.5, a + p['top'] * 0.3 * (i - 1)), 6.2, 5.6, kind)
    wall(c, head, 20, 16.5, 25, 7, 0.45, 1.0, heat, p['slide'])
    wall(c, head.sub(0.5, -22.5), 18.5, 18.5, 5, 9, 0.45, 1.0)
    look = (p['lx'], p['ly'])
    eye(c, head.sub(-12, -11), 4.3, 5.0, eyes, look, 1, p['heat'])
    eye(c, head.sub(2.5, -11), 5.0, 5.6, eyes, look, -1, p['heat'])
    wall(c, body, 27.5, 24, 35, 3, 0.45, 1.0, heat, p['slide'])
    wall(c, body.sub(0.3, -31), 26.5, 26.5, 5.5, 12, 0.45, 1.0)
    kiln(c, mouth, p['gape'], p['heat'], t)
    if front:
        arm(c, body(19, -28), p['near'], p['ne'], 1.0, p['nt'], None, 60)
    return mouth


def chips(c: Canvas, x: float, y: float, k: float, n: int, salt: int, spread: float = 50) -> None:
    """Broken brick thrown up and falling (k 0..1)."""
    for i in range(n):
        q = (i + 0.5) / n - 0.5 + 0.2 * (noise(i, 1, salt) - 0.5)
        px = x + q * spread * (0.35 + k)
        py = min(GY - 2, y - (14 + 16 * noise(i, 2, salt)) * k * 1.7 + 34 * k * k)
        s = (2.9 - 1.1 * k) * (0.8 + 0.4 * noise(i, 3, salt))
        brick(c, At(px, py, 5 * noise(i, 4, salt) + 3 * k), s, s * 1.3, i % 3)


def dust(c: Canvas, x: float, k: float, side: float, size: float = 1.0) -> None:
    """A roll of dust along the ground."""
    for i in range(3):
        r = (7.5 - 1.8 * i) * (1 - 0.55 * k) * size
        px = x + side * (i * 7 + 13 * k) * size
        surf = {q: v for q, v in ball(px, GY - r * 0.7 - 3 * k, r, r * 0.85).items() if q[1] < GY}
        c.solid(surf, DUST, DUST_EDGE, bands=(0.35, 0.75), seam=DUST[0])


READY = pose(y=3, sy=0.94, tilt=0.03, near=(93, 98), far=(36, 97), gape=0.1)
LIFT = pose(x=4, sy=1.02, tilt=0.06, nod=0.05, near=(103, 62), far=(41, 52), ne=-1, fe=-1, gape=0.5, heat=0.35)
HIGH = pose(x=6, sy=1.05, tilt=0.1, nod=0.08, near=(89, 21), far=(50, 19), ne=-1, fe=-1, gape=0.85, heat=0.45, lx=-0.8, ly=0.5)
DOWN = pose(x=-2, sy=1.0, tilt=-0.1, nod=-0.08, near=(28, 42), far=(13, 54), ne=-1, fe=-1, gape=0.95, heat=0.5, blow=-0.8)
SLAM = pose(x=-5, y=4, sy=0.9, tilt=-0.2, nod=-0.1, near=(37, 110), far=(15, 109), ne=-1, fe=-1, gape=0.7, heat=0.5, loose=1.0, blow=-1, lx=-0.7, ly=0.7, nl=(86, 120))
HOLD = {**SLAM, 'loose': 0.35, 'sy': 0.93, 'gape': 0.35, 'heat': 0.4, 'top': 0.5, 'blow': 0.3}
JOLT = pose(x=7, tilt=0.15, nod=0.16, hx=2, near=(106, 88), far=(44, 84), ne=-1, fe=1, gape=0.55, loose=0.9, slide=1.2, top=0.6, heat=0.15)


def done(c: Canvas, big: bool = False) -> Image.Image:
    c.erase([q for q in c.px if q[1] >= GY])
    c.outline()
    return c.image(208, 40, 64) if big else c.image()


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    if state == 'idle':
        # It breathes like a bellows, chest and fists, and its courses shift with a creak at the top.
        a, b = math.sin(f / 8 * math.tau), math.sin((f - 1.5) / 8 * math.tau)
        paint(c, pose(sy=1 + 0.02 * a, nod=0.025 * b, hy=-1.0 * b, near=(95, 103 - 1.8 * b), far=(32, 103 - 1.5 * a), gape=0.14 + 0.14 * a,
                      heat=0.27 + 0.09 * a, slide=0.6 if f in (2, 3) else 0.0, lx=-0.7 if f < 5 else -0.4), f / 8)
    elif state == 'attack':
        p = (READY, LIFT, HIGH, DOWN, SLAM, HOLD, mixp(HOLD, READY, 0.6), mixp(READY, REST, 0.6))[f]
        if f in (4, 5):
            dust(c, 8, f - 4 + 0.1, -1, 0.9)
            dust(c, 62, f - 4 + 0.1, 1)
        paint(c, p, f / 8, 'wide' if f in (2, 3, 4) else 'glare', front=f not in (2,))
        if f in (4, 5):
            chips(c, 30, 104, 0.3 if f == 4 else 0.75, 6, 3, 64)
    else:
        p = (JOLT, {**JOLT, 'loose': 0.5, 'x': 8}, mixp(JOLT, REST, 0.4), mixp(JOLT, REST, 0.85))[f]
        paint(c, p, f / 4, 'shut' if f < 3 else 'glare')
        if f < 2:
            chips(c, 52, 70, 0.3 + 0.3 * f, 4, 7, 60)
    im = done(c)
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


# ── The second attack ──────────────────────────────────────────────────────────────────────────

STOKED = pose(x=3, y=1, sy=1.06, tilt=0.05, nod=0.04, hy=-3, near=(105, 90), far=(27, 88), gape=0.5, heat=1.0, loose=0.35, ly=0.0)
SUCK = pose(x=6, y=4, sy=0.92, tilt=0.07, nod=0.1, hy=2, near=(103, 96), far=(35, 96), gape=0.2, heat=1.0)
REAR = pose(x=9, sy=1.1, tilt=0.16, nod=0.12, hy=-3, near=(112, 74), far=(42, 72), ne=-1, fe=1, gape=0.35, heat=1.0, loose=0.6)
BLAST = pose(x=-4, y=1, sy=0.98, tilt=-0.14, nod=0.02, near=(104, 92), far=(24, 104), ne=-1, gape=1.35, heat=1.0, loose=0.9, blow=-1, nl=(88, 120), ly=0.0)
SPENT = pose(x=1, y=4, sy=0.91, tilt=-0.03, nod=-0.12, hy=3, near=(92, 108), far=(36, 108), gape=0.3, heat=0.02, top=0.7, blow=0.9, lx=-0.4, ly=0.8)
TALL = 104  # about how high it stands when charged, without its pennant
MOUTH = (44, 90)  # where the blast leaves


def embers(c: Canvas, x: float, y: float, t: float, n: int = 8) -> None:
    """Sparks rising out of the cracks. `t` 0..1 loops."""
    for i in range(n):
        k = (t + i * 0.381966) % 1.0
        px, py = x + (i / (n - 1) - 0.5) * 78 + 4 * math.sin(k * 6 + i), y - 64 * k
        col = FIRE[4 if k < 0.35 else 3 if k < 0.7 else 2]
        if (int(px), int(py)) not in c.px:
            c.put([(px, py), (px + 1, py), (px, py + 1), (px + 1, py + 1)] if k < 0.6 else [(px, py)], col)


def smoke(c: Canvas, x: float, y: float, k: float) -> None:
    """A tired puff out of the kiln."""
    for i in range(3):
        r = (5.5 + 1.8 * i) * (1 - 0.45 * k)
        c.solid(ball(x - 2 - 6.5 * i * (0.8 + 0.5 * k), y - 2 - 6 * i - 9 * k, r), ramp('5f5560', '857a84', 'aca2a8'), hexc('3a323c'), bands=(0.35, 0.75), seam=False)


def heavy(state: str, f: int) -> Image.Image:
    c = Canvas()
    t = (f % 4) / 4
    if state == 'charge':
        k = (0.2, 0.5, 0.8, 1, 1, 1, 1, 1)[f]
        a = math.sin(t * math.tau) if f > 3 else 0
        p = mixp(REST, STOKED, k)
        p.update(heat=p['heat'] - 0.06 + 0.06 * a, hy=p['hy'] - 1.2 * a, x=p['x'] + (0.7 if f % 2 else -0.7) * k, gape=p['gape'] + 0.08 * a)
        paint(c, p, t, 'glare')
    elif state == 'heavy':
        p = (SUCK, REAR, BLAST, {**BLAST, 'x': -2.0, 'loose': 0.6}, {**BLAST, 'x': -3.0, 'loose': 0.8, 'gape': 1.25}, mixp(BLAST, SPENT, 0.6), SPENT, mixp(SPENT, REST, 0.6))[f]
        paint(c, p, f / 3, 'wide' if 1 <= f <= 4 else 'glare')
        if f >= 5:
            smoke(c, 48, 84, (f - 5) / 2)
    else:
        k = (0, 0.05, 0.25, 0.45, 0.65, 0.85, 0.95, 1)[f]
        p = mixp(JOLT, STOKED, k)
        p['heat'] = (0.5, 0.75, 0.35, 0.65, 0.5, 0.85, 0.95, 1.0)[f]
        paint(c, p, t, 'shut' if f < 4 else 'glare')
        if f < 4:
            chips(c, 54, 68, 0.25 + 0.2 * f, 5, 7, 70)
    if state == 'charge' and f > 0 or state == 'heavy' and f < 2 or state == 'hurt' and f > 4:
        embers(c, 67, 92, t)
    im = done(c, True)
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


# ── Moves of its own ───────────────────────────────────────────────────────────────────────────


def move(f: int) -> Image.Image:
    """A rocking stomp: the tower tips onto one foot, swings the other forward, and drops onto it."""
    c = Canvas()
    t = f / 8

    def step(q: float) -> tuple[float, float]:  # a foot's path: back along the ground, forward through the air
        q %= 1.0
        if q < 0.5:
            return lerp(-9, 9, q * 2), 0.0
        k = (q - 0.5) * 2
        return lerp(9, -9, k), -7 * math.sin(k * math.pi)

    (nx, ny), (fx, fy) = step(t), step(t + 0.5)
    rock = math.sin((t + 0.02) * math.tau)
    thud = abs(math.cos(t * math.tau)) ** 3
    paint(c, pose(x=1.5 * rock, y=2.5 * thud - 1.5, tilt=0.07 * rock - 0.02, nod=-0.07 * math.sin((t - 0.1) * math.tau), sy=1 - 0.035 * thud,
                  near=(93 - 9 * math.cos(t * math.tau), 99 - 2 * rock), far=(33 + 7 * math.cos(t * math.tau), 99 + 2 * rock),
                  nl=(81 + nx, 120 + ny), fl=(54 + fx, 120 + fy), loose=0.5 * thud, gape=0.2 + 0.15 * thud, blow=0.3), t * 2)
    return done(c)


def guard(f: int) -> Image.Image:
    """It drops its top storey into the lower one and puts both fists up before it: a wall."""
    c = Canvas()
    up = pose(x=5, y=5, sy=0.9, tilt=0.02, hy=10, nod=0.0, near=(45, 96), far=(24, 91), ne=-1, fe=1, nt=0.0, heat=0.3, gape=0.0, lx=-0.8, ly=-0.1)
    k = (0.35, 0.8, 1.08, 1, 1, 1, 0.6, 0.2)[f]
    p = mixp(REST, up, k)
    if 3 <= f <= 5:
        p['hy'] += (0, 1, 0)[f - 3]
        p['near'] = (p['near'][0], p['near'][1] + (0, 1, 0)[f - 3])
        p['heat'] = (0.3, 0.38, 0.34)[f - 3]
    paint(c, p, f / 8)
    return done(c)


def trick(f: int) -> Image.Image:
    """It leans right over and knocks the hero with its top storey, then has to set it straight."""
    c = Canvas()
    back = pose(x=7, tilt=0.12, nod=0.28, hx=5, hy=-1, near=(101, 98), far=(42, 92), gape=0.3, blow=0.5, ly=0.0)
    over = pose(x=-3, y=2, sy=0.96, tilt=-0.24, nod=-0.95, hx=-13, hy=0, near=(105, 88), far=(26, 110), gape=0.0, loose=0.45, blow=-0.9, heat=0.3, nl=(88, 120), lx=-0.6, ly=0.6)
    ajar = pose(x=1, tilt=-0.02, nod=-0.2, hx=-6, near=(72, 64), far=(33, 92), ne=-1, gape=0.0, top=0.6, lx=0.4, ly=-0.5)
    p = (mixp(REST, back, 0.45), back, mixp(back, over, 0.3), mixp(back, over, 0.72), over, mixp(over, ajar, 0.35), ajar, mixp(ajar, REST, 0.65))[f]
    paint(c, p, f / 8, 'wide' if f in (3, 4) else 'shut' if f == 5 else 'glare')
    if f in (4, 5):
        chips(c, 20, 74, 0.25 + 0.4 * (f - 4), 4, 5, 46)
    return done(c)


EXTRAS = {'move': move, 'guard': guard, 'trick': trick}
