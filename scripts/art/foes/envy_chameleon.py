"""
Envy Chameleon (envy): an acid-green chameleon with a tall crest, a tightly curled tail and two cone
eyes that roll separately, one of them always stuck on what somebody else has, off to the left. It
shoots out its long sticky tongue to grab it. Painted by paint_foes.py (`envy-chameleon`); AI-drafted,
needs human review. Its extra moves: a slow rocking walk, fading away until only its outline, stripes
and eyes are left, and whipping round to lash out with its tail.

The chameleon is built in three dimensions so that it can turn round: every point is (a, v, z), with
`a` forward along the body, `v` down and `z` toward its left side, the one we see. `yaw` 0 faces
left, a quarter turn faces us, and a half turn faces right.
"""

from __future__ import annotations

import math
from typing import Callable

from PIL import Image

from foe_engine import GY, Canvas, Color, ball, curve, fine, flash, hexc, lerp, mix, poly, polyline, ramp, spline, tube
from paint_foes import FRAMES, spark

SKIN = ramp('17602c', '2a9430', '5cc832', '9fe83c', 'dafc7c')
FAR = ramp('104a2a', '17602c', '217a30', '2f9634', '48ae3a')  # the limbs on the far side
STRIPE = ramp('b08c0c', 'dcb818', 'f8e02c', 'fff25c', 'fffbb0')
DULL = ramp('5c8416', '86aa1c', 'aecb26', 'cfe040', 'ecf48c')  # the stripes when they are not glowing
BELLY = ramp('6cab4c', '9ccf66', 'c6e88c', 'e6f8b4', 'f8ffdc')
CONE = ramp('1d7448', '2fa35a', '62cf6c', 'a4ec8c', 'e0ffbc')  # the eye cones, a cooler green than the skin
SPINE = ramp('0e5a4a', '17806a', '2fb08c')
EDGE = hexc('0c2a1c')
WHITE = ramp('d8d8a0', 'fffbe4')
PUPIL = hexc('1a1226')
MAW = ramp('5a1030', '8c2044')
TONGUE = ramp('a82c54', 'dc4c74', 'f67c98', 'ffb4c0', 'ffe6ea')
TONGUE_EDGE = hexc('5a1030')
CAMO = ramp('4a8f94', '5faaa8', '7cc4bc', 'a0dcd0', 'c8f0e6')  # what a patch of skin turns before it is gone

KEEP = {EDGE, PUPIL, *STRIPE, *DULL, *WHITE, *CONE}  # what still shows when it has faded

Pt = tuple[float, float]
HIP = (-16.0, -34.0)  # the body tips about its hips


class Rig:
    """Places body and head points on the cell: pitch (positive rears up), then yaw, then position."""

    def __init__(self, x: float, drop: float, yaw: float, pitch: float, head: tuple[float, float, float]) -> None:
        self.x, self.drop = x, drop + 4
        self.cos, self.sin = math.cos(yaw), math.sin(yaw)
        self.pc, self.ps = math.cos(pitch), math.sin(pitch)
        self.hx, self.hy, hp = head
        self.hc, self.hs = math.cos(hp), math.sin(hp)

    def ground(self, a: float, v: float, z: float) -> tuple[float, float, float]:
        """A point that neither tips nor sinks with the body: (x, y, depth toward us)."""
        return (self.x - a * self.cos + z * self.sin, GY + v, a * self.sin + z * self.cos)

    def body(self, a: float, v: float, z: float = 0.0) -> tuple[float, float, float]:
        da, dv = a - HIP[0], v - HIP[1]
        return self.ground(HIP[0] + da * self.pc + dv * self.ps, HIP[1] - da * self.ps + dv * self.pc + self.drop, z)

    def head(self, a: float, v: float, z: float = 0.0) -> tuple[float, float, float]:
        """Head points, about the middle of the skull. The head keeps its own tilt as the body tips."""
        x, y, d = self.body(27 + self.hx, -49 + self.hy)
        a, v = a * self.hc + v * self.hs, -a * self.hs + v * self.hc
        return (x - a * self.cos + z * self.sin, y + v, d + a * self.sin + z * self.cos)


def xy(p: tuple[float, ...]) -> Pt:
    return (p[0], p[1])


def tail_path(r: Rig, heading: float, length: float, start: float, tight: float, yaw: float | None) -> list[tuple[float, float, float]]:
    """
    The tail as a strip that rolls up: straight for the first `start` of its length, then curling
    ever tighter, `tight` times over. `heading` is where it sets off (0 straight back, positive down).
    `yaw` turns it apart from the body, when it swings behind.
    """
    n = 60
    a, v, h = -25.0, -32.0, heading
    x0, y0, _ = r.body(a, v)
    way = r.cos if yaw is None else math.cos(yaw)
    out = []
    for i in range(n + 1):
        t = i / n
        out.append((x0 - (a + 25) * way, y0 + v + 32, lerp(6.6, 1.9, min(1.0, t * 1.12) ** 0.8)))
        bend = max(0.0, (t - start) / (1 - start))
        h += tight * (0.056 + 0.2 * bend**2.1) * (length / n) * (1 if t > start else 0.12)
        a -= math.cos(h) * length / n
        v += math.sin(h) * length / n
    return out


def banded(tones_at: list[Color], period: float, width: float, phase: float = 0.0) -> Callable:
    """Stripes round a tube."""

    def pick(x: int, y: int, tone: int, s: float, u: float):
        return tones_at[tone] if (s + phase + 1.6 * abs(u)) % period < width else None

    return pick


def paint_cone(c: Canvas, x: float, y: float, r: float, look: Pt, mode: str, flip: float = 1.0) -> None:
    """
    One eye: a fat scaly cone with a small bright eye at its tip, pointing wherever it looks.
    Modes: sly (a heavy lid), open, wide, shut (screwed up).
    """
    c.solid(ball(x, y, r, r), CONE, EDGE, lift=0.06)
    lx, ly = look
    tx, ty = x + lx * r * 0.42, y + ly * r * 0.42
    ring = ball(tx, ty, r * 0.74, r * 0.74)
    c.solid(ring, CONE, EDGE, lift=0.16, seam=CONE[0])
    if mode == 'shut':
        k = r * 0.6
        for dy in (-k * 0.75, k * 0.75):
            c.put(polyline([(x - k * flip, y + 0.5), (x + k * flip, y + 0.5 + dy)]), EDGE)
            c.put(polyline([(x - k * flip, y + 1.5), (x + k * flip, y + 1.5 + dy)]), EDGE)
        return
    e = r * {'sly': 0.53, 'open': 0.55, 'wide': 0.68}[mode]
    ex, ey = x + lx * r * 0.5, y + ly * r * 0.5
    eye = fine(ball(ex, ey, e, e))
    c.put(fine(ball(ex, ey, e + 1, e + 1)), EDGE, EDGE)
    c.put(eye, WHITE[1], EDGE)
    c.put(fine(p for p in eye if p[1] > ey + e * 0.45), WHITE[0], EDGE)
    q = e * (0.42 if mode == 'wide' else 0.56)
    px, py = ex + lx * (e - q) * 0.85, ey + ly * (e - q) * 0.85
    c.put(fine(p for p in ball(px, py, q, q) if p in eye), PUPIL, EDGE)
    c.put([(px - q * 0.5, py - q * 0.6)], WHITE[1], EDGE)
    if mode == 'sly':
        lid = fine(p for p in eye if p[1] + 0.5 < ey - e * 0.3 + (p[0] - ex) * 0.25 * flip)
        c.put(lid, CONE[2], EDGE)
        c.put(fine((p[0], p[1]) for p in lid if (p[0], p[1] + 1) in eye and (p[0], p[1] + 1) not in lid), EDGE, EDGE)


def paint_leg(c: Canvas, r: Rig, top: tuple[float, float, float], foot: tuple[float, float], knee: float, near: bool, stripe: list[Color]) -> None:
    """A thin leg bent at the knee, ending in a mitten: two fat toes that grip like a clothes peg."""
    tones = SKIN if near else FAR
    a, v, z = top
    x0, y0, _ = r.body(a, v, z * 0.7)
    fx, fy, _ = r.ground(foot[0], -foot[1], z)
    fy -= 2
    d = -1 if r.cos >= 0 else 1
    wide = max(0.45, abs(r.cos))
    kx = (x0 + fx) / 2 - d * knee * wide * -1
    ky = lerp(y0, fy, 0.52) - 0.5
    c.solid(tube([(x0, y0, 6.0), (kx, ky, 4.0), (fx, fy - 4, 3.0)], smooth=5), tones, EDGE, lift=0.04,
            pick=banded(stripe if near else FAR[1:] + FAR[-1:], 9, 2.6, 2))
    # The mitten: the back toe, then the front one over it.
    tip = 3.0 if foot[1] > 0.5 else 0.0
    c.solid(tube([(fx, fy - 2.5, 3.4), (fx - d * 6.0 * wide, fy - 0.8 + tip * 0.4, 3.1)]), tones, EDGE)
    c.solid(tube([(fx, fy - 2.5, 3.6), (fx + d * 7.5 * wide, fy - 1.1 + tip, 3.5)]), tones, EDGE, lift=0.08)


def paint_tongue(c: Canvas, pts: list[Pt], club: float) -> None:
    """The tongue, thin and wet, with a fat sticky club on the end."""
    n = len(pts) - 1
    c.solid(tube([(x, y, lerp(3.0, 2.2, i / n)) for i, (x, y) in enumerate(pts)], smooth=6), TONGUE, TONGUE_EDGE, lift=0.08)
    if club > 0:
        x, y = pts[-1]
        c.solid(ball(x, y, club * 1.05, club), TONGUE, TONGUE_EDGE, lift=0.14)
        c.put([(x - club * 0.45, y - club * 0.5), (x - club * 0.45 + 1, y - club * 0.5), (x - club * 0.45, y - club * 0.5 + 1)], TONGUE[4], TONGUE_EDGE)


REST_FEET = ((17.0, 0.0), (10.0, 0.0), (-13.0, 0.0), (-21.0, 0.0))  # near front, far front, near hind, far hind


def paint_chameleon(
    c: Canvas,
    x: float = 69.0,
    drop: float = 0.0,
    yaw: float = 0.0,
    pitch: float = 0.0,
    head: tuple[float, float, float] = (0.0, 0.0, 0.0),
    look: Pt = (-1.0, 0.0),
    far_look: Pt = (-1.0, 0.0),
    eye: str = 'open',
    far_eye: str = 'open',
    glow: float = 1.0,
    fat: float = 1.0,
    arch: float = 0.0,
    gape: float = 0.0,
    mouth: str = 'smirk',
    tongue: list[Pt] | None = None,
    club: float = 5.6,
    tail: tuple[float, float, float, float] = (-0.45, 92.0, 0.06, 1.05),
    tail_yaw: float | None = None,
    feet: tuple = REST_FEET,
    over: bool = False,
) -> Rig:
    """
    `drop` lowers the body on its legs, `pitch` rears it up, `head` moves and tilts the head (a, v,
    turn; positive lifts the nose), the looks are where the near and far eye point, `glow` lights the
    stripes, `fat` and `arch` swell and hump the body, `gape` opens the mouth, `tongue` is points
    measured from the mouth, `tail` and `tail_yaw` are for `tail_path`, `feet` are (a, lift), `over` puts the tail in front.
    """
    r = Rig(x, drop, yaw, pitch, head)
    stripe = [mix(a, b, glow) for a, b in zip(DULL, STRIPE)]
    side = abs(r.cos)
    face = -1.0 if r.cos >= 0 else 1.0  # which way is forward on the cell
    parts: list[tuple[float, Callable[[], None]]] = []

    def do_tail() -> None:
        path = tail_path(r, *tail, tail_yaw)
        # Inner turns first, so that the tail rolls up inside itself.
        c.solid(tube(path, smooth=0), SKIN, EDGE, lift=0.04, pick=banded(stripe, 11, 3.8, 4))

    parts.append((60 if over else -40, do_tail))

    def do_body() -> None:
        spine = [(21, -41, 9.5), (11, -40 - arch * 0.5, 14.0 * fat), (-2, -39 - arch, 16.5 * fat), (-14, -36 - arch * 0.5, 14.0 * fat), (-25, -32, 7.6)]
        pts = [(*xy(r.body(a, v)), rad) for a, v, rad in spine]
        # A row of little spines along the back.
        if side > 0.5:
            ridge = spline([r.body(a, v - rad)[:2] for a, v, rad in spine], 10)
            for i in range(4, len(ridge) - 3, 4):
                (x1, y1), (x2, y2) = ridge[i - 1], ridge[i + 1]
                dx, dy = x2 - x1, y2 - y1
                ll = math.hypot(dx, dy) or 1
                nx, ny = dy / ll * (1 if dx < 0 else -1), -dx / ll * (1 if dx < 0 else -1)
                if ny > 0:
                    nx, ny = -nx, -ny
                px, py = ridge[i]
                bx, by = dx / ll * 2.8, dy / ll * 2.8
                c.put(poly([(px - bx - nx * 2, py - by - ny * 2), (px + nx * 4.5 - face * 1.5, py + ny * 4.5), (px + bx - nx * 2, py + by - ny * 2)]), SPINE[2], EDGE)
        mid, low = r.body(-2, -39)[:2], 0

        def hide(px: int, py: int, tone: int, s: float, u: float):
            sx = (px + 0.5 - r.x) * face / max(0.4, side)
            sy = py + 0.5 - GY - drop
            if side < 0.5:
                return stripe[tone] if sy % 9 < 3 else None
            # Undo the pitch, to read the pattern in the body's own coordinates.
            da, dv = sx - HIP[0], sy - HIP[1]
            a, v = HIP[0] + da * r.pc - dv * r.ps, HIP[1] + da * r.ps + dv * r.pc
            if v > -31 + 0.016 * (a + 2) ** 2:
                return BELLY[tone]
            t = (v + 56 + arch) / 26  # 0 at the back, 1 low on the flank
            band = (a + 4 * math.sin(max(0.0, t) * 2.6) + 29) % 10.5
            if t < 0.92 and band < 4.4 * (1.05 - 0.75 * t):
                return stripe[tone]
            return None

        skin = c.solid(tube(pts, smooth=8), SKIN, EDGE, pick=hide, lift=0.05)
        for a, v in ((13, -35), (4, -31), (-7, -32), (-16, -36), (2.5, -42), (-8, -43)):
            px, py, _ = r.body(a, v)
            if side > 0.5:
                c.put([p for p in ((px, py), (px + 1, py)) if c.px.get((int(p[0]), int(p[1]))) in SKIN], SKIN[1], EDGE, only=skin)

    parts.append((0, do_body))

    legs = (((12, -32, 9), feet[0], -6.5), ((9, -32, -9), feet[1], -6.5), ((-16, -32, 9), feet[2], 7.0), ((-19, -32, -9), feet[3], 7.0))
    for top, foot, knee in legs:
        depth = top[0] * r.sin + top[2] * r.cos
        near = top[2] * r.cos > 0 if side > 0.5 else depth > 0
        parts.append((depth * 2, lambda top=top, foot=foot, knee=knee, near=near: paint_leg(c, r, top, foot, knee, near, stripe)))

    def do_head() -> None:
        H = r.head
        # The throat, pale and loose.
        c.solid(tube([(*xy(H(-5, 7)), 8.0), (*xy(H(4, 8 + gape * 3)), 6.0)]), BELLY, EDGE)
        if gape > 0:
            j = 12 * gape
            jaw = [(-6, 6, 5.0), (5, 8 + j * 0.55, 4.8), (17, 6.5 + j, 3.8)]
            c.solid(tube([(*xy(H(a, v)), q) for a, v, q in jaw]), SKIN, EDGE)
            maw = poly([xy(H(a, v)) for a, v in ((18, 5), (-5, 5), (-4, 7 + j * 0.2), (6, 6 + j * 0.6), (17.5, 4 + j))])
            c.put(maw, MAW[0], EDGE)
            c.put(fine(p for p in poly([xy(H(a, v)) for a, v in ((16, 6), (0, 5), (4, 5 + j * 0.45), (17, 3 + j * 0.85))]) if p in maw), MAW[1], EDGE)
        if tongue:
            mx, my, _ = H(6, 7 + gape * 5)
            paint_tongue(c, [(mx, my)] + tongue, club)
        # The crest: a tall bony sail swept back off the brow, toothed along its front edge.
        if side > 0.5:
            rim = spline([H(a, v)[:2] for a, v in ((9, -11), (4, -21), (-4, -29.5), (-15, -35))], 8)
            for i in range(5, len(rim) - 2, 5):
                (x1, y1), (x2, y2), (px, py) = rim[i - 1], rim[i + 1], rim[i]
                ll = math.hypot(x2 - x1, y2 - y1) or 1
                dx, dy = (x2 - x1) / ll, (y2 - y1) / ll
                nx, ny = (dy, -dx) if face * dy > 0 else (-dy, dx)
                c.put(poly([(px - dx * 2.6 - nx * 2, py - dy * 2.6 - ny * 2), (px + nx * 3.6, py + ny * 3.6), (px + dx * 2.6 - nx * 2, py + dy * 2.6 - ny * 2)]), SPINE[2], EDGE)
        fin = {}
        for a1, v1, q in ((3, -15, 6), (-1, -19.5, 6), (-5, -23.5, 6), (-10, -27.5, 5.6), (-16, -31, 4), (-15, -23, 5), (-13.5, -15, 6), (-12, -7, 7)):
            surf = tube([(*xy(H(-2, 0)), 10.0), (*xy(H(a1, v1)), q)], smooth=0)
            for p, s in surf.items():
                if p not in fin or s[0] > fin[p][0]:
                    fin[p] = s
        for p, s in tube([(*xy(H(0, 0)), 12.0), (*xy(H(9, 2)), 9.4), (*xy(H(15, 3.2)), 6.8)]).items():
            if p not in fin or s[0] > fin[p][0]:
                fin[p] = s
        x0, y0, _ = H(0, 0)

        def crest(px: int, py: int, tone: int, s: float, u: float):
            dx, dy = (px + 0.5 - x0) * face / max(0.35, side), py + 0.5 - y0
            a, v = dx * r.hc - dy * r.hs, dx * r.hs + dy * r.hc
            # Stripes fanning out from behind the eye.
            far = math.hypot(a - 3, v + 1)
            if v < -9 and far > 13 and abs((math.degrees(math.atan2(-v - 1, a - 3)) - 66) % 23 - 11.5) * far / 57 < 1.9:
                return stripe[tone]
            return None

        skull = c.solid(fin, SKIN, EDGE, lift=0.07, pick=crest)
        # The mouth: one long sly line, curling up under the eye.
        sly = {'smirk': ((21, 3.5), (15, 6.6), (7, 8.4), (-1, 8.0), (-7, 4.4), (-8, 1.4)), 'flat': ((21, 4), (14, 6.6), (6, 7.2), (-2, 6.8), (-7, 7.6)),
               'grim': ((21, 5.5), (14, 5.0), (7, 6.8), (0, 5.4), (-7, 9.4)), 'purse': ((21, 4.5), (17, 6.0), (13, 6.8))}[mouth]
        for sign in (1, -1):
            pts = []
            for a, v in sly:
                px, py, depth = H(a, v, sign * 11 * math.sqrt(max(0.0, 1 - (max(0, a) / 21) ** 2)))
                if depth - r.head(0, 0)[2] > -1:
                    pts.append((px, py))
            if len(pts) > 1 and (gape <= 0.01 or sign * r.cos < 0):
                if sign * r.cos < 0 and side > 0.5:
                    continue
                c.put([p for p in curve(pts) if (int(p[0]), int(p[1])) in skull], EDGE)
        if gape > 0:
            c.put([p for p in curve([xy(H(a, v)) for a, v in ((19, 7.5), (8, 9), (-4, 8))]) if p in skull], EDGE)
        nx, ny, _ = H(19, -1.0, 4)
        c.put([(nx, ny)], EDGE)

    at = r.body(27, -49)[2]
    parts.append((at * 0.5 + 12, do_head))

    def do_eye(near: bool) -> None:
        z = 10.5 if near else -10.5
        turn = abs(r.sin)
        a, v = (1.0, -5.5) if near else (8.5, -11.0)
        v = lerp(v, -7.0, turn)
        if r.cos < -0.5:  # facing right, the other eye is the near one
            a, v = (8.5, -11.0) if near else (1.0, -5.5)
        px, py, _ = r.head(a, v, z)
        big = (z * r.cos > 0) or turn > 0.7
        paint_cone(c, px, py, 9.4 if big else 7.8, look if near else far_look, eye if near else far_eye, -face)

    for near in (True, False):
        front = (10.5 if near else -10.5) * r.cos + 6 * abs(r.sin)
        parts.append((at * 0.5 + 12 + (1 if front > 0 else -1), lambda near=near: do_eye(near)))

    for _, paint in sorted(parts, key=lambda p: p[0]):
        paint()
    return r


def ang(deg: float, k: float = 1.0) -> Pt:
    """A look: 0 is left (what it wants), 90 up, 180 back, -90 down."""
    return (-math.cos(math.radians(deg)) * k, -math.sin(math.radians(deg)) * k)


def done(c: Canvas) -> Image.Image:
    c.outline()
    return c.image()


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    if state == 'idle':
        s, k = math.sin(f / 8 * math.tau), math.cos(f / 8 * math.tau)
        paint_chameleon(
            c, drop=0.9 - 0.9 * k, fat=1 + 0.02 * s, head=(0.6 * s, 0.5 * s, 0.03 * s),
            look=ang(-45 * f), far_look=ang(14 * s), far_eye='sly', glow=0.5 - 0.5 * k,
            tail=(-0.45 - 0.05 * k, 92, 0.06, 1.05 + 0.09 * k),
        )
    elif state == 'attack':
        lock = dict(look=ang(0), far_look=ang(0))
        roll = (-0.35, 80, 0.0, 1.4)  # the tail wound tight, out of the way
        poses = (
            dict(x=69, drop=4, head=(-2, 1, -0.05), tail=(-0.55, 90, 0.05, 1.1), look=ang(-60), far_look=ang(0), far_eye='sly'),
            dict(x=74, drop=1, pitch=0.35, head=(-3, 1, 0.0), look=ang(-25), far_look=ang(0), mouth='flat', tail=roll),
            dict(x=80, drop=0, pitch=0.66, head=(-9, 2, 0.06), eye='wide', far_eye='wide', mouth='purse', fat=1.06, tail=roll, **lock),
            dict(x=78, drop=0, pitch=0.6, head=(-3, 0, 0.16), eye='wide', far_eye='wide', gape=0.9, tongue=[(40, 73), (27, 76)], tail=roll, **lock),
            dict(x=79, drop=0, pitch=0.6, head=(-5, 0, 0.24), eye='wide', far_eye='wide', gape=1.25, tongue=[(32, 74), (12, 78)], club=7.0, tail=roll, **lock),
            dict(x=77, drop=0, pitch=0.5, head=(-5, 0, 0.12), gape=0.95, tongue=[(41, 84), (33, 77), (25, 86), (17, 84)], tail=roll, **lock),
            dict(x=73, drop=0, pitch=0.25, head=(-2, 0, 0.04), gape=0.6, tongue=[(23, 83)], club=5.4, tail=roll, look=ang(-20), far_look=ang(-20)),
            dict(x=69, drop=2, head=(-1, 1, 0.04), eye='sly', far_eye='sly', look=ang(0), far_look=ang(0)),
        )
        paint_chameleon(c, **poses[f])
        if f == 4:
            for x, y, big in ((5, 66, True), (16, 64, False), (4, 90, True), (17, 91, False)):
                spark(c, x, y, big)
    elif state == 'hurt':
        paint_chameleon(c, **(
            dict(x=75, drop=0, pitch=0.2, tail=(-0.5, 88, 0.0, 1.2), head=(-5, 1, 0.35), eye='shut', far_eye='shut', gape=0.7, arch=3),
            dict(x=76, drop=3, pitch=0.1, tail=(-0.5, 84, 0.0, 1.35), head=(-6, 2, 0.2), eye='shut', far_eye='shut', gape=0.4, arch=4, glow=0.0),
            dict(x=75, drop=5, tail=(-0.5, 84, 0.0, 1.4), head=(-6, 3, -0.05), eye='shut', far_eye='shut', mouth='grim', arch=5, glow=0.0),
            dict(x=70, drop=2, head=(-2, 1, 0), eye='open', far_eye='sly', look=ang(120), far_look=ang(0), mouth='grim', glow=0.0),
        )[f])
    im = done(c)
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


def move(f: int) -> Image.Image:
    c = Canvas()

    def step(off: float, home: float) -> Pt:
        p = (f / 8 + off) % 1
        if p < 0.625:
            return (home + lerp(6, -6, p / 0.625), 0.0)
        t = (p - 0.625) / 0.375
        return (home + lerp(-6, 6, t), 7 * math.sin(t * math.pi))

    rock = math.sin(f / 4 * math.tau)
    paint_chameleon(
        c, x=67 - 2.6 * rock, drop=1 + abs(rock), pitch=0.05 * rock, head=(1.5 * rock, 0, -0.06 * rock),
        look=ang(50 * math.sin(f / 8 * math.tau)), far_look=ang(0), far_eye='sly',
        feet=(step(0, 15), step(0.5, 10), step(0.5, -14), step(0, -20)),
    )
    return done(c)


def patch(x: int, y: int) -> float:
    """Which patch of skin a pixel is in, as 0..1: the order in which the patches change."""
    best, out = 1e9, 0.0
    gx, gy = x // 13, y // 13
    for j in range(gy - 1, gy + 2):
        for i in range(gx - 1, gx + 2):
            h = (i * 7 + j * 13) % 11
            d = (x - (i * 13 + 2 + h * 0.8)) ** 2 + (y - (j * 13 + 2 + (h * 5 % 11) * 0.8)) ** 2
            if d < best:
                best, out = d, ((i * 5 + j * 3) % 7) / 6
    return out


def fade(c: Canvas, amount: float, drift: int) -> None:
    """Skin goes patch by patch: another colour, then every other pixel, then a few drifting glints."""
    tones = {t: i for r in (SKIN, FAR, BELLY, SPINE) for i, t in enumerate(r)}
    for (x, y), col in list(c.px.items()):
        if col in KEEP:
            continue
        t = amount * 2 - patch(x, y)
        if t <= 0:
            continue
        c.px[(x, y)] = CAMO[tones.get(col, 2)]
        gone = t > 0.66 and (x + y * 2 + drift) % 9 != 0
        if gone or (t > 0.33 and (x + y) % 2):
            del c.px[(x, y)]


def guard(f: int) -> Image.Image:
    c = Canvas()
    amount = (0.3, 0.55, 0.8, 1, 1, 1, 0.65, 0.3)[f]
    low = (2, 4, 6, 6, 6, 6, 4, 2)[f]
    look = (ang(30), ang(60), ang(0), ang(0), ang(60), ang(-50), ang(-20), ang(0))[f]
    paint_chameleon(c, drop=low, head=(-2, 1, 0), look=look, far_look=ang(0), far_eye='sly', tail=(-0.55, 92, 0.05, 1.12))
    c.outline()
    fade(c, amount, 3 * (f - 3))
    return c.image()


def trick(f: int) -> Image.Image:
    c = Canvas()
    poses = (
        dict(x=71, drop=5, head=(-3, 1, 0), eye='sly', far_eye='sly', tail=(-0.6, 92, 0.04, 1.2)),
        dict(x=70, drop=4, yaw=0.75, tail=(-0.8, 92, 0.15, 1.1), tail_yaw=0.0),
        dict(x=68, drop=3, yaw=1.75, tail=(-1.0, 92, 0.3, 1.2), tail_yaw=0.5),
        dict(x=69, drop=2, yaw=2.65, tail=(-1.0, 92, 0.35, 1.3), tail_yaw=2.6),
        dict(x=74, drop=2, pitch=-0.2, yaw=math.pi, eye='wide', far_eye='wide', tail=(-0.5, 88, 0.41, 2.25)),
        dict(x=71, drop=3, yaw=math.pi, tail=(-0.5, 92, 0.2, 1.3)),
        dict(x=70, drop=3, yaw=1.6, tail=(-0.8, 92, 0.15, 1.15), tail_yaw=2.5),
        dict(x=70, drop=2, yaw=0.5, eye='sly', far_eye='sly', tail_yaw=0.3),
    )
    paint_chameleon(c, **poses[f])
    if f == 4:
        for x, y, big in ((6, 64, True), (15, 57, False), (6, 109, True), (17, 105, False)):
            spark(c, x, y, big)
    return done(c)


EXTRAS = {'move': move, 'guard': guard, 'trick': trick}
