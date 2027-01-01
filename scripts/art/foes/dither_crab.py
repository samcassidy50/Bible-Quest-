"""
Dither Crab (doubt): a wide coral crab that cannot make up its mind. Its two big claws point opposite
ways like the arms of a signpost and its eyes, on stalks, look different ways. Worried and funny, not
fierce. It only agrees with itself for a moment, when it attacks. Painted by paint_foes.py
(`dither-crab`); AI-drafted, needs human review.

Everything hangs on the shell: claws and eyes are placed from its middle (left is -x, up is -y) and
tilt with it, while the feet stay on the ground. A claw is (x, y, aim, open): its wrist, the way it
points in degrees (0 left, 90 up, 180 right) and how wide it gapes (0..1).
"""

from __future__ import annotations

import math

from PIL import Image

from foe_engine import GX, GY, Canvas, Surf, curve, fine, flash, hexc, lerp, noise, polyline, ramp, tube
from paint_foes import FRAMES, ground_dust, spark

CORAL = ramp('8e2f38', 'c04a46', 'e8705a', 'fb9a78', 'ffc8a4')
FAR = ramp('6e2636', '8e2f38', 'ac4044', 'c85850', 'dc7460')  # legs on the far side
CREAM = ramp('b98a68', 'dcb48c', 'f4dcb4', 'fff0d2', 'fffaea')
SPOT = ramp('1f5f86', '2f86ae', '58b4d0')
EDGE = hexc('44142a')
WHITE = ramp('b8c4d8', 'eef2f8', 'ffffff')
IRIS = hexc('2f86ae')
PUPIL = hexc('1c1226')
MAW = ramp('5a1630', 'a83a4c')
SAND = ramp('a67c46', 'cfa564', 'ecca88', 'fbe8b6')
SAND_EDGE = hexc('6e4c2c')

Pt = tuple[float, float]
Claw = tuple[float, float, float, float]


class At:
    """A centre and two axes: `ang` turns it (radians, clockwise on screen), `flip` mirrors v."""

    def __init__(self, x: float, y: float, ang: float = 0.0, flip: int = 1) -> None:
        self.x, self.y, self.ang, self.flip = x, y, ang, flip
        self.c, self.s = math.cos(ang), math.sin(ang)

    def __call__(self, u: float, v: float) -> Pt:
        v *= self.flip
        return (self.x + u * self.c - v * self.s, self.y + u * self.s + v * self.c)

    def back(self, x: float, y: float) -> Pt:
        dx, dy = x - self.x, y - self.y
        return (dx * self.c + dy * self.s, (-dx * self.s + dy * self.c) * self.flip)


def egg(at: At, u: float, v: float, rx: float, ry: float) -> Surf:
    """An ellipse that turns with `at`, lit like a ball."""
    cx, cy = at(u, v)
    r = max(rx, ry)
    out: Surf = {}
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            a, b = (dx * at.c + dy * at.s) / rx, (-dx * at.s + dy * at.c) / ry
            q = a * a + b * b
            if q <= 1:
                nz = math.sqrt(1 - q)
                out[(x, y)] = (min(rx, ry) * nz, a * at.c - b * at.s, a * at.s + b * at.c, nz, 0.0, 0.0)
    return out


def paint_leg(c: Canvas, hip: Pt, foot: Pt, side: int, tones: list, r: float = 3.0) -> None:
    """A thin bent leg: up and out to the knee, then down to a cream point."""
    kx, ky = lerp(hip[0], foot[0], 0.58) + side * 1.5, lerp(hip[1], foot[1], 0.1) - 4.5
    c.solid(tube([(*hip, r + 0.6), (kx, ky, r)], smooth=0), tones, EDGE)
    shin = tube([(kx, ky, r), (lerp(kx, foot[0], 0.6) + side * 0.8, lerp(ky, foot[1], 0.5), r * 0.75), (foot[0], foot[1] - 1, 1.1)], smooth=3)
    c.solid(shin, tones, EDGE, pick=lambda x, y, t, s, u: CREAM[max(0, t - (tones is FAR))] if y > foot[1] - 4.5 else None)


def paint_claw(c: Canvas, at: At, gape: float, size: float = 1.0) -> None:
    """A big round pincer along +u: a fat upper finger and a thinner thumb, with blunt cream tips."""
    k = size

    def finger(pts: list, turn: float) -> Surf:
        cs, sn = math.cos(turn), math.sin(turn)
        placed = []
        for u, v, r in pts:
            du = (u - 5) * k
            placed.append((*at(5 * k + du * cs - v * k * sn, du * sn + v * k * cs), r * k))
        return tube(placed, smooth=5)

    def tip(from_u: float):
        return lambda x, y, t, s, u: CREAM[t] if at.back(x, y)[0] > from_u * k else None

    done = c.solid(finger([(6, 4, 5), (13, 6, 4.4), (20, 3.6, 2.2)], 0.62 * gape), CORAL, EDGE, pick=tip(18.5 - 3 * gape))
    done |= c.solid(finger([(5, -3.5, 7), (14, -5.5, 6.2), (22, -2, 3), (24, 0.4, 1.8)], -0.58 * gape), CORAL, EDGE, pick=tip(20 - 3 * gape))
    palm = c.solid(egg(at, 2 * k, 0, 9.5 * k, 9 * k), CORAL, None, seam=False)
    done |= palm
    for p in palm:
        c.edge[p] = EDGE
    c.smooth(CORAL, done)
    if gape < 0.25:  # the line where the two fingers meet
        c.put(polyline([at(10 * k, 1.5 * k), at(22 * k, 1.8 * k)]), EDGE)
    for u, v, r in ((1, -3.4, 2.5), (6.5, -5.5, 1.6)):
        c.put(fine(egg(at, u * k, v * k, r * k, r * k)), SPOT[1], EDGE)
    c.put([at(0.4 * k, -4.2 * k)], SPOT[2], EDGE)


def paint_arm(c: Canvas, shoulder: Pt, wrist: Pt, side: int, aim: float, gape: float, size: float) -> None:
    ex = (shoulder[0] + wrist[0]) / 2 + side * 4
    ey = max(shoulder[1], wrist[1]) + 1.5
    c.solid(tube([(*shoulder, 4.4), (ex, ey, 4.6), (*wrist, 4.6)], smooth=5), CORAL, EDGE)
    a = math.radians(aim)
    dx, dy = -math.cos(a), -math.sin(a)
    paint_claw(c, At(*wrist, math.atan2(dy, dx), side), gape, size)


def paint_eye(c: Canvas, root: Pt, x: float, y: float, r: float, look: Pt, mode: str, side: int) -> None:
    """An eye on its stalk. Modes: worry (lid drooping outward), wide, firm (lid level), shut."""
    c.solid(tube([(*root, 3.2), (lerp(root[0], x, 0.5) + side * 1.2, lerp(root[1], y, 0.5), 2.7), (x, y + 2, 3.1)], smooth=4), CORAL, EDGE)
    at = At(x, y)
    if mode == 'shut':
        c.solid(egg(at, 0, 0, r, r), CORAL, EDGE, lift=0.1)
        c.put(polyline([(x - side * -3.4, y - 3), (x + side * -2.6, y + 0.4), (x + side * 3.4, y + 3.4)]), EDGE)
        c.put(polyline([(x + side * 3.4, y - 2), (x - side * 2.6, y + 1.4)]), EDGE)
        return
    ball_ = c.solid(egg(at, 0, 0, r, r), WHITE, EDGE, bands=(0.12, 0.4))
    px, py = x + look[0] * r * 0.46, y + look[1] * r * 0.46 + (1.6 if mode == 'worry' else 0)
    q = 0.42 if mode == 'wide' else 0.54
    c.put(fine(p for p in egg(At(px, py), 0, 0, r * q, r * q) if p in ball_), IRIS, EDGE)
    c.put(fine(p for p in egg(At(px, py), 0, 0, r * q - 1.3, r * q - 1.3) if p in ball_), PUPIL, EDGE)
    c.put([(px - 1.4, py - 2)], WHITE[2], EDGE)
    if mode == 'wide':
        return
    slope, drop = (0.62 * side, -0.5) if mode == 'worry' else (-0.3 * side, -0.38)
    lid = {p for p in ball_ if p[1] + 0.5 < y + r * drop + (p[0] + 0.5 - x) * slope}
    c.put(fine(lid), CORAL[3], EDGE)
    c.put(fine(p for p in lid if (p[0], p[1] + 1) in ball_ and (p[0], p[1] + 1) not in lid), EDGE)


def paint_mouth(c: Canvas, B: At, mode: str) -> None:
    def put(pts: list[Pt]) -> None:
        line = curve([B(*p) for p in pts], 24)
        c.put(line + [(px, py + 1) for px, py in line], EDGE)

    if mode == 'wobble':
        put([(-17, 9.4), (-12.5, 6.2), (-7, 7.8), (-1.5, 9.8), (3, 7)])
    elif mode == 'grit':
        put([(-16, 9.5), (-7, 5.6), (2, 9)])
    elif mode == 'ouch':
        put([(-16, 10.5), (-12, 6.8), (-7.5, 6), (-3, 6.8), (1, 10.5)])
    else:  # 'oh', 'yell'
        rx, ry = (3.8, 3.8) if mode == 'oh' else (8.0, 6.0)
        maw = egg(B, -7, 8.0, rx, ry)
        c.put(fine(maw), MAW[0], EDGE)
        if mode == 'yell':
            c.put(fine(p for p in egg(B, -6, 12, 6, 3.4) if p in maw), MAW[1], EDGE)


Feet = tuple[float, float]  # a foot's push from its place: along, and up


def paint_crab(
    c: Canvas,
    x: float = GX,
    y: float = 90.0,
    tilt: float = 0.0,
    sx: float = 1.0,
    sy: float = 1.0,
    left: Claw = (-33, -6, 10, 0.3),
    right: Claw = (33, -6, 170, 0.3),
    eyes: tuple[Pt, Pt] = ((-13, -36), (7, -36)),
    looks: tuple[Pt, Pt] = ((-1, 0.1), (1, 0.1)),
    mode: str | tuple[str, str] = 'worry',
    mouth: str = 'wobble',
    steps: list[Feet] | None = None,
    stand: float | None = None,
    size: float = 1.0,
) -> None:
    """`tilt` leans the shell (degrees, positive: to the left); `steps` moves the eight feet, left four
    first, front to back; `stand` is the middle of the feet where that is not under the shell."""
    B = At(x, y, math.radians(-tilt))
    mode = (mode, mode) if isinstance(mode, str) else mode
    foot_x = x if stand is None else stand
    steps = steps or [(0, 0)] * 8

    # ── Legs: two far ones, then the near ones, each side.
    for i in (3, 2, 1, 0):
        for s, side in enumerate((-1, 1)):
            dx, up = steps[s * 4 + i]
            reach = (21, 33, 46, 40)[i]
            far = i == 3
            hip = B(side * (10 + 5 * min(i, 2)) * sx, (11, 8, 5, 7)[i] * sy)
            paint_leg(c, hip, (foot_x + side * reach + dx, GY - 1 - up - 3 * far), side, FAR if far else CORAL, 2.5 if far else 3.0)

    # ── Eye stalks grow from behind the shell's front edge.
    for i, side in enumerate((-1, 1)):
        ex, ey = B(eyes[i][0] * sx, eyes[i][1])
        paint_eye(c, B((-10, 3)[i] * sx, -12 * sy), ex, ey, 7.4, looks[i], mode[i], side)

    # ── Shell: coral back with blue spots, a scalloped rim, and a cream front below it.
    rx, ry = 29 * sx, 18.5 * sy

    def front(u: float) -> float:
        """The rim: where the coral shell stops and the cream face starts."""
        return (0.5 - 4.5 * (1 - ((u + 3 * sx) / rx) ** 2)) * sy + 1.3 * abs(math.sin((u / sx + 1) * math.pi / 9))

    def hide(px: int, py: int, tone: int, s: float, t: float):
        u, v = B.back(px + 0.5, py + 0.5)
        d = v - front(u)
        if d > 1:
            return CREAM[max(0, tone - (d < 3))]
        return CORAL[0] if d > 0 else None

    body: Surf = egg(B, 0, 0, rx, ry)
    for side in (-1, 1):  # blunt corners make it wider than a ball
        for p, v in tube([(*B(side * 18 * sx, -3 * sy), 9 * sy), (*B(side * 29 * sx, -4 * sy), 3.6 * sy)], smooth=0).items():
            if p not in body:
                body[p] = v
    shell = c.solid(body, CORAL, EDGE, pick=hide, lift=0.06)
    for u, v, r in ((-16, -9, 2.6), (-3, -12, 3.4), (11, -10, 4.2), (21, -5.5, 2.5), (1, -6.8, 1.6)):
        u, v = u * sx, v * sy
        c.put(fine(p for p in egg(B, u, v, r * 1.25, r * sy) if p in shell), SPOT[1], EDGE)
        c.put(fine(p for p in egg(B, u - 0.5, v - 0.7, r * 1.25 - 1.3, r * sy - 1.2) if p in shell), SPOT[2], EDGE)
    paint_mouth(c, B, mouth)
    c.put(fine(p for p in egg(B, 9 * sx, 7 * sy, 3.2, 1.8) if p in shell), hexc('f8b494'), EDGE)
    c.put(fine(p for p in egg(B, -20 * sx, 5.5 * sy, 2.6, 1.8) if p in shell), hexc('f8b494'), EDGE)

    # ── Arms and claws in front.
    for (wx, wy, aim, gape), side in ((right, 1), (left, -1)):
        paint_arm(c, B(side * 24 * sx, 2 * sy), B(wx, wy), side, aim, gape, size)


def signs(a: float, open_: float = 0.3) -> dict:
    """The signpost: leaning left (a = 1) the left claw points low and the right one high; -1 swaps them."""
    def claw(h: float) -> tuple[float, float, float]:
        return (lerp(33, 29, h), lerp(1, -17, h), lerp(-14, 42, h))

    l, r = claw(0.5 - 0.5 * a), claw(0.5 + 0.5 * a)
    return dict(tilt=7 * a, left=(-l[0], l[1], l[2], open_), right=(r[0], r[1], 180 - r[2], open_))


def sand(c: Canvas, grains: list[tuple[float, float, float]]) -> None:
    for x, y, r in grains:
        c.solid(egg(At(x, y), 0, 0, r, r), SAND, SAND_EDGE, bands=(0.15, 0.45, 0.8), seam=False)


def clack(c: Canvas, x: float, y: float) -> None:
    """The snap of the claws: short strokes flying off it, and sparks."""
    for a in (-62, -28, 28, 62):
        ca, sa = -math.cos(math.radians(a)), math.sin(math.radians(a))
        c.put(polyline([(x + ca * 4, y + sa * 13), (x + ca * 10, y + sa * 23)]), hexc('fff2a8'), hexc('b87a1c'))
    spark(c, x - 3, y, big=True)


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        a = math.cos(f / n * math.tau)
        b = math.cos((f - 1) / n * math.tau)  # the eyes follow a beat late
        paint_crab(c, x=GX - 3.5 * a, y=90 - 1.5 * abs(math.sin(f / n * math.tau)), stand=GX,
                   **signs(a, 0.28 + 0.22 * abs(a)),
                   eyes=((-13, -35 + 3 * b), (7, -35 - 3 * b)),
                   looks=((-0.95, 0.35 * b), (0.95, -0.35 * b)))
    elif state == 'attack':
        frames = (
            # This way? No, that way? ... THIS way!
            dict(x=61, y=92, stand=64, **signs(1.3, 0.5), eyes=((-14, -32), (6, -36)), looks=((-1, 0.2), (1, -0.2))),
            dict(x=68, y=92, stand=66, **signs(-1.3, 0.5), eyes=((-13, -36), (8, -32)), looks=((-1, -0.2), (1, 0.2)), mouth='oh'),
            dict(x=76, y=86, stand=70, tilt=-13, sx=0.96, sy=1.06, left=(-36, -14, 66, 0.9), right=(30, -25, 92, 0.9),
                 eyes=((-12, -35), (6, -37)), looks=((-0.9, 0.2), (-0.9, 0.2)), mode='wide', mouth='oh'),
            dict(x=74, y=89, stand=71, tilt=3, sx=1.03, left=(-38, -5, 14, 1.0), right=(-22, -31, 24, 1.0),
                 eyes=((0, -36), (20, -33)), looks=((-1, 0.2), (-1, 0.2)), mode='firm', mouth='yell'),
            dict(x=77, y=93, stand=75, tilt=9, sx=1.08, sy=0.93, left=(-38, 2, 6, 0.0), right=(-36, -20, -10, 0.0),
                 eyes=((-3, -35), (17, -33)), looks=((-1, 0.2), (-1, 0.2)), mode='firm', mouth='yell'),
            dict(x=75, y=92, stand=74, tilt=6, sx=1.04, sy=0.96, left=(-36, 2, 6, 0.0), right=(-32, -21, -6, 0.0),
                 eyes=((-2, -36), (18, -34)), looks=((-1, 0.2), (-1, 0.2)), mode='firm', mouth='grit'),
            # It decided something! It is as surprised as anyone.
            dict(x=67, y=89, stand=65, tilt=-4, left=(-32, -8, 20, 0.3), right=(26, -22, 105, 0.35),
                 eyes=((-13, -38), (7, -38)), looks=((-0.2, 0.2), (0.2, 0.2)), mode='wide', mouth='oh'),
            dict(x=63, y=90, stand=64, **signs(0.5, 0.35), eyes=((-13, -36), (7, -37)), looks=((-0.8, 0.1), (0.8, -0.1))),
        )
        paint_crab(c, **frames[f])
        if f == 4:
            clack(c, 13, 82)
    else:
        paint_crab(c, **(
            dict(x=72, y=87, stand=67, tilt=-15, left=(-31, -16, 62, 0.9), right=(29, -16, 128, 0.9), eyes=((-12, -34), (11, -33)), mode='shut', mouth='yell'),
            dict(x=71, y=91, stand=68, tilt=-10, sx=1.05, sy=0.92, left=(-31, -8, 48, 0.6), right=(31, -8, 142, 0.6), eyes=((-12, -31), (11, -29)), mode='shut', mouth='yell'),
            dict(x=69, y=95, stand=67, tilt=-4, sx=1.05, sy=0.88, left=(-32, -2, 62, 0.0), right=(32, -2, 118, 0.0), eyes=((-12, -27), (8, -26)), mode='shut', mouth='ouch'),
            dict(x=66, y=92, stand=66, left=(-33, -3, 28, 0.15), right=(32, -4, 142, 0.15), eyes=((-13, -33), (7, -29)), looks=((-0.9, 0.3), (0, 0)), mode=('worry', 'shut'), mouth='ouch'),
        )[f])
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


def move(f: int) -> Image.Image:
    """Scuttles on, stops to wonder, takes a step back, and goes on after all."""
    c = Canvas()
    walk = (0.0, 0.25, 0.5, 0.75, 0.75, 0.5, 0.5, 0.75)[f]  # how far through a stride the feet are
    lean = (0.5, 0.9, 1.0, 0.3, -0.5, -1.0, -0.7, 0.0)[f]
    steps = []
    for s in range(2):
        for i in range(4):
            t = (walk + 0.5 * ((i + s) % 2)) % 1.0
            # Half the stride pushes back along the ground, half swings forward through the air.
            steps.append((lerp(-5, 5, t * 2), 0) if t < 0.5 else (lerp(5, -5, t * 2 - 1), 6 * math.sin((t * 2 - 1) * math.pi) + 1.5))
    bob = (0, 3, 0, 3, -2, 1, -1, 2)[f]
    paint_crab(c, x=GX - 4 * lean, y=90 - bob, stand=GX, steps=steps, **signs(lean, 0.3),
               eyes=((-13 + 2 * lean, -36), (7 + 2 * lean, -36)), looks=((-1, 0), (lerp(1, -1, max(0, lean)), 0)),
               mode='wide' if f in (4, 5) else 'worry', mouth='oh' if f in (4, 5) else 'wobble')
    c.outline()
    return c.image()


def guard(f: int) -> Image.Image:
    """Shuts both claws in front of its face like a gate, and peeps over with one eye."""
    c = Canvas()
    shut = dict(y=95, sy=0.92, sx=1.02, left=(-16, 7, 88, 0.0), right=(5, 7, 92, 0.0), size=1.22)
    paint_crab(c, **(
        dict(y=92, left=(-32, -8, 60, 0.6), right=(31, -8, 120, 0.6), eyes=((-13, -35), (7, -35)), looks=((-1, 0), (-1, 0)), mode='wide', mouth='oh'),
        dict(y=93, left=(-25, -2, 80, 0.35), right=(18, -2, 100, 0.35), size=1.1, eyes=((-13, -31), (7, -31)), looks=((-1, 0), (-1, 0)), mode='wide', mouth='oh'),
        {**shut, 'y': 97, 'sy': 0.86, 'eyes': ((-14, -18), (6, -18)), 'mode': 'shut'},
        dict(**shut, eyes=((-14, -19), (4, -33)), looks=((0, 0), (-1, 0.2)), mode=('shut', 'worry')),
        dict(**shut, eyes=((-14, -19), (5, -36)), looks=((0, 0), (0, 0.5)), mode=('shut', 'wide')),
        dict(**shut, eyes=((-14, -19), (6, -34)), looks=((0, 0), (1, 0.2)), mode=('shut', 'worry')),
        dict(y=93, left=(-25, 0, 78, 0.22), right=(17, 0, 104, 0.15), size=1.1, eyes=((-13, -29), (7, -34)), looks=((-1, 0), (1, 0))),
        dict(y=91, left=(-32, -5, 34, 0.25), right=(31, -7, 142, 0.25), eyes=((-13, -34), (7, -36))),
    )[f])
    c.outline()
    return c.image()


def trick(f: int) -> Image.Image:
    """Digs a claw in under itself and flings up a fan of sand."""
    c = Canvas()
    up = (31, -18, 138, 0.3)
    paint_crab(c, **(
        dict(x=65, y=92, stand=65, tilt=4, left=(-32, 2, -30, 0.5), right=(31, -14, 145, 0.3), looks=((-0.5, 0.9), (1, 0))),
        dict(x=68, y=93, stand=66, tilt=8, left=(-28, 0, -72, 0.6), right=up, eyes=((-15, -33), (6, -36)), looks=((-0.4, 1), (0.3, 1)), mouth='grit'),
        dict(x=72, y=93, stand=68, tilt=8, left=(-24, 3, -128, 0.0), right=up, eyes=((-15, -32), (5, -36)), looks=((-1, 0.2), (-1, 0.2)), mode='firm', mouth='grit'),
        dict(x=68, y=92, stand=67, tilt=2, left=(-31, 5, -34, 0.2), right=(32, -12, 148, 0.3), looks=((-1, 0.2), (-1, 0.2)), mode='firm', mouth='yell'),
        dict(x=75, y=88, stand=72, tilt=-10, left=(-30, -12, 40, 0.5), right=(27, -16, 112, 0.4), eyes=((-13, -36), (8, -35)), looks=((-1, 0), (-1, 0)), mode='firm', mouth='yell'),
        dict(x=75, y=89, stand=72, tilt=-11, left=(-29, -18, 66, 0.5), right=(27, -15, 116, 0.4), eyes=((-13, -36), (8, -35)), looks=((-1, 0.1), (-1, 0.1)), mode='wide', mouth='oh'),
        dict(x=70, y=90, stand=69, tilt=-4, left=(-31, -11, 34, 0.3), right=(30, -10, 138, 0.3), looks=((-1, 0.3), (1, -0.2)), mouth='oh'),
        dict(x=62, y=90, stand=64, **signs(0.5, 0.35), eyes=((-13, -36), (7, -37)), looks=((-0.8, 0.1), (0.8, -0.1))),
    )[f])
    c.outline()
    top = Canvas()
    if f in (1, 2, 3):
        heap = ((38, 2.6), (31, 3.2), (45, 2.2)) if f < 3 else ((36, 3.4), (28, 4.2), (20, 3.4), (13, 2.4))
        sand(top, [(x, GY - r - (0 if f < 3 else (34 - x) * 0.25 if x < 34 else 0), r) for x, r in heap])
    elif f in (4, 5, 6):
        # Thrown up and to the left from where the claw dug, then falling; a few grains are left lying.
        t = (0.62, 1.0, 1.25)[f - 4]
        grains = []
        for i in range((26, 22, 9)[f - 4]):
            a = math.radians(lerp(14, 80, (i * 0.618) % 1.0))
            d = (18 + 46 * noise(i, 7, 2)) * t
            x = 41 - math.cos(a) * d * 0.9
            y = GY - 4 - math.sin(a) * d * 1.25 + (0, 7, 34)[f - 4]
            r = (4.4, 3.4, 2.0)[f - 4] * (0.6 + 0.6 * noise(i, 9, 4))
            if x > r + 3 and y < GY - r:
                grains.append((x, y, r))
        if f == 4:
            grains += [(40, GY - 5, 4.6), (32, GY - 4, 4.0), (47, GY - 3, 3.0)]
        else:
            grains += [(x, GY - 2, r) for x, r in ((14, 1.8), (24, 2.4), (35, 2.0))]
        sand(top, sorted(grains, key=lambda g: g[2]))
    top.outline()
    c.px.update(top.px)
    return c.image()


EXTRAS = {'move': move, 'guard': guard, 'trick': trick}
