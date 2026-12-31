"""
Crowned Serpent (the "prince of this world" of John 12-17): a long dark snake playing king in a
tarnished gold crown far too big for it. The crown keeps sliding down over its eyes, and its own tail
has to come round and push it back up. It strikes blind, and when beaten the crown rolls away and
crumbles, and what is left is a very small, very ordinary snake.
Painted by paint_foes.py (`crowned-serpent`); AI-drafted, needs human review.

`slip` is the number that matters: 0 is the crown up and both sly eyes showing, 1 is the crown down
on the snout. The whole snake is drawn about its foot at (FX, GY) and can shrink by `k`.
"""

from __future__ import annotations

import math

from PIL import Image

from foe_engine import GY, Canvas, Color, Surf, ball, curve, fine, flash, hexc, lerp, mix, noise, poly, polyline, ramp, tube
from paint_foes import FRAMES, SMOKE, SMOKE_EDGE, spark

SKIN = ramp('150d24', '221638', '33244e', '493a69', '4f8590')  # plum, with a teal sheen where the light falls
BAND = ramp('0c222d', '10343d', '174c53', '236a6b', '5aaba2')  # deep teal diamonds down its back
BELLY = ramp('6a5374', '9a809c', 'c6adbd', 'e8d6d6', 'f8ecea')
EDGE = hexc('0d0818')
EYE = ramp('b88a1c', 'f2d848', 'fffbd0')
MAW = ramp('4a0f2c', '7d1f40')
TONGUE = ramp('b02a50', 'f0597a')
FANG = hexc('f6f0e4')
GOLD = ramp('4a3314', '765420', 'a47d2e', 'c4a046', 'e4cb78')
INSIDE = ramp('33210f', '4a3314', '654a1e')
PATINA = hexc('5f8a70')
GEM = ramp('5e1a3a', '9a2f56', 'e07a96')
GOLD_EDGE = hexc('24160c')
PLAIN = ramp('4c3d22', '6f5c30', '938044', 'b7a45e', 'd8c884')  # the ordinary little snake
PLAIN_EDGE = hexc('2a2012')

FX = 72.0
POINTS = 6
Pt = tuple[float, float]


class At:
    """A place to hang parts: a centre, a turn (positive tips the nose down) and a scale."""

    def __init__(self, x: float, y: float, ang: float = 0.0, k: float = 1.0) -> None:
        self.x, self.y, self.ang, self.k = x, y, ang, k
        self.c, self.s = math.cos(ang), math.sin(ang)

    def __call__(self, u: float, v: float) -> Pt:
        u, v = u * self.k, v * self.k
        return (self.x + u * self.c + v * self.s, self.y - u * self.s + v * self.c)

    def back(self, x: float, y: float) -> Pt:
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


# ── The crown ──────────────────────────────────────────────────────────────────────────────────

RX, RY = 18.5, 5.0  # the ring at the brim
BAND_H, TALL = 7.5, 20.0  # the band, and the tips of the points


def _ring(h: float) -> float:
    return RX * (1 + 0.24 * h / TALL)  # it flares toward the points


def _turns(theta: float, spin: float) -> tuple[int, float]:
    """Which point of the crown this angle belongs to, and how far from its middle (0..1)."""
    t = theta / math.tau * POINTS + spin
    i = math.floor(t)
    return int(i) % POINTS, abs((t - i) * 2 - 1)


def _tall(i: int) -> float:
    return TALL * 0.8 if i == 1 else TALL  # one point has snapped off short


def _rim(i: int, off: float) -> float:
    return BAND_H + (_tall(i) - BAND_H) * max(0.0, 1 - off * 1.12) ** 1.15


def crown_half(c: Canvas, at: At, spin: float, front: bool, gone: float = 0.0) -> None:
    """The far (inner) or near half of the crown. `at` is the middle of the brim; `gone` crumbles it (0..1)."""
    tips = []
    for i in range(POINTS):
        th = ((i + 0.5 - spin) / POINTS * math.tau) % math.tau
        if (math.sin(th) >= -0.02) == front:
            tips.append((i, at(math.cos(th) * _ring(TALL), -TALL + RY * math.sin(th))))
    reach = int((RX + TALL + 8) * at.k)
    sign = 1 if front else -1
    for y in range(int(at.y) - reach, int(at.y) + reach):
        for x in range(int(at.x) - reach, int(at.x) + reach):
            u, v = at.back(x + 0.5, y + 0.5)
            h, cs = -v, 0.0
            for _ in range(6):  # find the height on the ring's wall that shows at this pixel
                cs = u / _ring(max(0.0, min(TALL, h)))
                h = sign * RY * math.sqrt(max(0.0, 1 - cs * cs)) - v
            if h < 0 or abs(cs) > 1:
                continue
            th = math.acos(max(-1.0, min(1.0, cs))) * sign
            i, off = _turns(th, spin)
            top = _rim(i, off)
            if h > top:
                continue
            if gone and 0.45 * noise(x // 3, y // 3, 11) + 0.6 * (1 - h / TALL) < gone:
                continue
            if not front:
                c.put([(x, y)], INSIDE[1 if cs < 0.1 else 2] if h > 2 else INSIDE[0], GOLD_EDGE)
                continue
            tone = 3 if cs < -0.45 else 4 if cs < -0.2 else 3 if cs < 0.3 else 2 if cs < 0.75 else 1
            if h < 1.6:
                tone = max(0, tone - 2)  # the brim's lower lip
            elif abs(h - BAND_H) < 0.75:
                tone = max(0, tone - 2)  # the line where the points spring from the band
            elif h < 2.8:
                tone = min(4, tone + 1)
            col: Color = GOLD[tone]
            # Tarnish: green in the corners between the points, and one dull patch.
            if off > 0.72 and BAND_H + 0.7 < h < BAND_H + 3.2 or (i == 2 and off < 0.5 and 10 < h < 13):
                col = mix(PATINA, GOLD[tone], 0.25)
            # A stone below each point; one socket is empty.
            q = math.hypot(off / POINTS * math.pi * _ring(h) / 2.6, (h - 4.6) / 2.2)
            if q < 1:
                hollow = i == 4
                col = GOLD[0] if hollow or q > 0.72 else GEM[1]
                if not hollow and h > 5.0 and q < 0.6:
                    col = GEM[2]
            c.put([(x, y)], col, GOLD_EDGE)
    if gone > 0.25:
        return
    for i, (x, y) in tips:
        if i == 1:
            continue  # this one lost its ball long ago
        c.solid(ball(x, y, 2.7 * at.k), GOLD if front else INSIDE + [GOLD[2], GOLD[2]], GOLD_EDGE, lift=0.1)


def crown_whole(c: Canvas, at: At, spin: float, gone: float = 0.0) -> None:
    crown_half(c, at, spin, False, gone)
    crown_half(c, at, spin, True, gone)


# ── The snake ──────────────────────────────────────────────────────────────────────────────────


def length_of(c: Canvas, surf: Surf, back_sign: float, belly_at: float, phase: float = 0.0, k: float = 1.0) -> None:
    """One length of snake: teal diamonds down the back, plated belly on the other side."""
    period = 13.0

    def pick(x: int, y: int, tone: int, s: float, u: float):
        side = u * back_sign
        if side < -belly_at:
            if int(s / k + phase) % 4 == 0:
                return BELLY[max(0, tone - 2)]
            return BELLY[max(1, min(4, tone))]
        d = abs((s / k + phase) % period - period / 2) / 4.4 + abs(side - 0.3) / 0.62
        return BAND[tone] if d < 1 else None

    c.solid(surf, SKIN, EDGE, pick=pick)


def paint_snake(
    c: Canvas,
    head: Pt = (50.0, 56.0),
    ang: float = 0.0,
    bow: Pt = (0.0, 0.0),
    slip: float = 0.4,
    tip: float = 0.0,
    spin: float = 0.0,
    off: Pt = (0.0, 0.0),
    push: float = 0.0,
    wag: float = 0.0,
    jaw: float = 0.0,
    tongue: float = 0.0,
    curl: float = 0.0,
    eye: str = 'sly',
    squash: float = 0.0,
    k: float = 1.0,
    shift: float = 0.0,
    crown: bool = True,
) -> None:
    """
    `head` is where the head is, `ang` tips it (positive: nose down), `bow` bends the neck, `slip`
    lets the crown down, `tip`, `spin` and `off` turn, twirl and shift it, `push` brings the tail round
    to shove the crown up, `jaw` opens the mouth, `tongue` flicks (`curl` bends its fork).
    """
    foot = At(FX, GY, 0.0, k)

    def p(x: float, y: float, r: float) -> tuple[float, float, float]:
        a = foot(x - FX, y + (112 - y) * 0.12 * squash - GY)
        return (a[0] + shift, a[1], r * k)

    hx, hy = p(*head, 0)[:2]
    H = At(hx, hy, ang, k)
    # Where the crown sits: round the brow, or down on the snout.
    K = At(*H(2.0 - 3.0 * slip + off[0], -12.8 + 10.3 * slip + off[1]), ang - 0.2 + 0.34 * slip + tip, k)

    # ── The far side of both coils.
    length_of(c, tube([p(40, 107, 7), p(56, 101, 7), p(84, 101, 7), p(104, 107, 7)], smooth=5), -1, 9, 2, k)

    # ── Tail: lies curled behind, or comes up to nudge the back of the crown.
    b = foot.back(*K(RX - 1.5, 3.5))
    bx, by = b[0] + FX, b[1] + GY
    rest = [(100, 110, 6.4), (112, 106, 5.0), (118 + wag, 95, 3.9), (113 + wag * 2, 86, 2.9), (106 + wag * 3, 88, 1.9), (107 + wag * 3, 93, 1.2)]
    up = [(100, 110, 6.4), (112, 104, 5.0), (119, 88, 4.2), (116, 67, 3.6), (lerp(bx, 114, 0.62), lerp(by, 56, 0.6), 3.1), (bx, by, 2.2)]
    half = [(100, 110, 6.4), (113, 105, 5.0), (120, 90, 4.0), (117, 73, 3.4), (108, 64, 2.8), (98, 66, 1.8)]  # on its way, clear of the neck
    a, b, t = (rest, half, push * 2) if push <= 0.5 else (half, up, push * 2 - 1)
    length_of(c, tube([p(*(lerp(m, n, t) for m, n in zip(q, w))) for q, w in zip(a, b)]), -1, 9, 5, k)

    # ── The near side of the lower coil, then the upper coil lying on it.
    length_of(c, tube([p(38, 107, 7), p(43, 110.6, 7.6), p(58, 112, 8), p(72, 112.2, 8), p(88, 111.8, 8), p(101, 110.4, 7.4), p(106, 107, 6.8)], smooth=5), -1, 0.6, 4, k)
    length_of(c, tube([p(52, 96, 6), p(66, 92, 6), p(92, 95, 6)], smooth=5), -1, 9, 1, k)

    # ── Neck: up from the middle of the coils to the back of the head.
    nx, ny = head[0] + 11 * math.cos(ang), head[1] + 3 - 11 * math.sin(ang)
    neck = tube(
        [
            p(74, 97, 7.2),
            p(lerp(86, nx, 0.12) + bow[0] * 0.6, lerp(90, ny, 0.26), 7.0),
            p(lerp(86, nx, 0.4) + bow[0], lerp(90, ny, 0.62) + bow[1], 6.4),
            p(lerp(86, nx, 0.78) + bow[0] * 0.5, lerp(90, ny, 0.93) + bow[1], 6.0),
            p(nx, ny, 6.2),
            p(head[0] + 3, head[1] + 1, 6.2),
        ]
    )
    length_of(c, neck, 1, 0.3, 3, k)
    length_of(c, tube([p(51, 97, 6.4), p(56, 100, 6.8), p(72, 101.6, 7.2), p(88, 100, 6.8), p(94, 96, 6.2)], smooth=5), -1, 0.62, 8, k)

    if crown:
        crown_half(c, K, spin, False)
    paint_head(c, H, jaw, tongue, curl, eye)
    if crown:
        crown_half(c, K, spin, True)


def paint_head(c: Canvas, H: At, jaw: float, tongue: float, curl: float, eye: str) -> None:
    """A broad flat head turned a little toward us: long snout, sly half-shut eyes, a crooked smile."""
    drop = 11 * jaw
    lip = [(-20.5, 4.4), (-14, 6.6), (-4, 6.4), (5, 5.0), (10, 1.4)]
    if jaw > 0.05:
        low = [(9, 5 + drop * 0.3), (0, 8 + drop * 0.8), (-9, 9 + drop), (-17, 7 + drop * 0.95)]
        c.solid(tube([(*H(8, 6), 4 * H.k), (*H(-3, 8 + drop * 0.75), 4 * H.k), (*H(-15, 7 + drop * 0.95), 3 * H.k)], smooth=4), BELLY, EDGE)
        maw = poly([H(*q) for q in lip + low])
        c.put(maw, MAW[0], EDGE)
        c.put(fine(q for q in egg(H, -5, 8 + drop * 0.75, 9, 1 + 3.2 * jaw) if q in maw), MAW[1], EDGE)
    if tongue > 0:
        n = 5 + 8 * tongue
        a, b = (-17, 7 + drop * 0.45), (-18 - n, 8 + drop * 0.4 - curl * 3)
        pts = [H(*a), H(lerp(a[0], b[0], 0.5), a[1] + 1.6), H(*b)]
        c.put(curve(pts), TONGUE[1], TONGUE[0])
        c.put(curve([(q[0], q[1] + 1) for q in pts[:2]]), TONGUE[0], TONGUE[0])
        for d in (-1, 1):
            c.put(polyline([H(*b), H(b[0] - 3.4, b[1] + d * 2.6 - curl * 2)]), TONGUE[1], TONGUE[0])
    skull: Surf = {}
    for part in (egg(H, 1, -1.0, 14, 9.6), egg(H, -9, 1.0, 12.4, 5.9)):
        for q, v in part.items():
            if q not in skull or v[0] > skull[q][0]:
                skull[q] = v
    head = c.solid(skull, SKIN, EDGE, lift=0.05)
    # Teal cheek mark, the same as the ones along its back.
    c.put(fine(q for q in poly([H(5, 1.5), H(9, -1.5), H(12.5, 1), H(9, 4.4)]) if q in head), BAND[2], EDGE)
    if jaw <= 0.05:
        # Shut: a pale chin under a long smirk that curls up at the corner.
        lip = [(-23, 1.6), (-16, 3.4), (-7, 4.4), (2, 3.6), (7.5, 0.4)]
        chin = poly([H(*q) for q in lip + [(7, 5), (2, 12), (-23, 12)]])
        c.put(fine(q for q in chin if q in head), BELLY[2], EDGE)
        c.put(fine(q for q in chin if q in head and (q[0], q[1] + 2) not in head), BELLY[1], EDGE)
    c.put([q for q in curve([H(*q) for q in lip]) if q in head], EDGE)
    c.put([H(-18.4, 0.4), H(-15.6, -1.0)], EDGE)
    if jaw > 0.3:
        for u, ln in ((-16.5, 4.5), (-9.5, 3.6)):  # two stubby, clean teeth
            c.put(poly([H(u - 1.4, 5.6), H(u + 1.6, 5.8), H(u + 0.2, 6 + ln)]), FANG, EDGE)
    elif jaw <= 0.05:
        c.put(polyline([H(7.5, 0.4), H(8.2, -1.6)]), EDGE)  # the smile's upper corner
    paint_eye(c, H, -10.6, -2.2, 4.0, eye, True)
    paint_eye(c, H, 0.0, -1.6, 5.2, eye, False)


def paint_eye(c: Canvas, H: At, u: float, v: float, r: float, mode: str, far: bool) -> None:
    if mode in ('shut', 'dizzy'):
        d = 1 if far else -1  # squeezed tight: > <
        a = [(u - d * r * 0.8, v - r * 0.6), (u + d * r * 0.6, v + 0.4), (u - d * r * 0.8, v + r * 0.75)]
        for d in (0, 0.9):
            c.put(polyline([H(q[0], q[1] + d) for q in a]), BELLY[4], EDGE)
        return
    white = fine(egg(H, u, v, r, r * 0.95))
    c.put(fine(egg(H, u, v, r + 1, r * 0.95 + 1)), EDGE, EDGE)
    c.put(white, EYE[1], EDGE)
    c.put([q for q in white if H.back(*q)[1] > v + r * 0.4], EYE[0])
    w = 0.9 if mode == 'wide' else 1.0
    c.put(fine(q for q in egg(H, u - r * 0.1, v + 0.3, w, r) if q in white), EDGE)
    c.put([H(u + r * 0.5, v + (-0.35 if mode == 'wide' else 0.1) * r)], EYE[2])
    if mode == 'wide':
        return
    # Heavy lids that slope down toward the snout.
    slope = 0.22 if not far else 0.0
    lid = [q for q in white if H.back(q[0] + 0.5, q[1] + 0.5)[1] < v - r * 0.35 - (H.back(*q)[0] - u) * slope]
    c.put(fine(lid), SKIN[3], EDGE)
    c.put(fine(q for q in lid if (q[0], q[1] + 1) in white and (q[0], q[1] + 1) not in lid), EDGE)


# ── Its little true self, and the end of the crown ─────────────────────────────────────────────


def plain_snake(c: Canvas, x: float, size: float, f: int) -> None:
    """A tiny brown snake wriggling away to the right."""
    n = 15
    pts = []
    for i in range(n):
        t = i / (n - 1)
        wave = math.sin(t * math.tau * 1.6 - f * 1.9) * 3.0 * (1 - 0.75 * t)
        pts.append((x - 32 * size * (1 - t), GY - (5.4 + wave) * size, (0.7 + 1.5 * min(1, t * 2)) * size))
    c.solid(tube(pts, smooth=3), PLAIN, PLAIN_EDGE)
    H = At(pts[-1][0] + 2 * size, pts[-1][1] - 0.8 * size, 0, size)
    c.solid(egg(H, 0, 0, 4.6, 3.0), PLAIN, PLAIN_EDGE, lift=0.12, seam=False)
    c.put([H(1.2, -1.2)], PLAIN_EDGE)
    if size > 0.8:
        c.put(polyline([H(5, 0.6), H(8, 0.2)]), TONGUE[1])


def gold_dust(c: Canvas, x: float, k: float, heap: float) -> None:
    """The crown gone to dust: a low heap, and motes drifting up from it."""
    if heap > 0:
        c.solid({q: v for q, v in egg(At(x, GY), 0, 0, 17 * heap, 6 * heap).items() if q[1] < GY}, GOLD[:4], GOLD_EDGE, bands=(0.2, 0.5, 0.85))
    for i in range(12):
        a = noise(i, 1, 5)
        px, py = x + (noise(i, 2, 5) - 0.5) * (30 + 18 * k), GY - 4 - (6 + 30 * a) * k
        if a > k * 0.75:
            c.put([(px, py)] + ([(px + 1, py)] if i % 3 == 0 else []), GOLD[3 + i % 2])


def puff(c: Canvas, x: float, y: float, r: float) -> None:
    c.solid(ball(x, y, r), SMOKE, SMOKE_EDGE, bands=(0.1, 0.35, 0.7), seam=False)


# ── Frames ─────────────────────────────────────────────────────────────────────────────────────


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        # The crown slides down, down… over the eyes; the tail comes round, shoves it up, and goes back.
        a = f / n * math.tau
        paint_snake(
            c,
            head=(50 + 2.6 * math.sin(a), 57 + 1.2 * math.cos(2 * a)),
            bow=(2.4 * math.sin(a - 1.1), 0),
            ang=0.05 * math.sin(a - 0.5),
            slip=(0.06, 0.16, 0.34, 0.6, 0.92, 0.86, 0.34, 0.0)[f],
            tip=(0, 0, 0, 0.02, 0.05, 0.0, -0.1, -0.05)[f],
            push=(0.15, 0, 0, 0.1, 0.5, 1, 1, 0.5)[f],
            wag=math.sin(a),
            tongue=(0, 0.5, 1, 0.8, 0, 0, 0, 0)[f],
            curl=(0, 0.6, -0.6, 0.8, 0, 0, 0, 0)[f],
        )
    elif state == 'attack':
        # Sink; rise; rear up tall; shoot forward with the crown left behind; bite as it drops over the eyes;
        # recoil blind; shove it up; settle.
        frames = (
            dict(head=(58, 66), bow=(5, 0), ang=0.1, slip=0.25, squash=1.0),
            dict(head=(64, 50), bow=(7, 0), ang=-0.12, slip=0.05, jaw=0.35),
            dict(head=(70, 47), bow=(4, 0), ang=-0.22, slip=0.0, tip=-0.14, jaw=0.9, eye='wide', wag=1),
            dict(head=(37, 61), bow=(3, -9), ang=0.24, slip=0.0, tip=-0.46, off=(7, -1), jaw=1.0, eye='wide', wag=-1),
            dict(head=(29, 83), bow=(-6, -14), ang=0.26, slip=0.85, tip=0.02, off=(7, 0), spin=0.22, jaw=1.0, eye='wide', wag=-2, squash=0.5),
            dict(head=(38, 73), bow=(2, -8), ang=0.05, slip=1.05, tip=-0.22, spin=0.7, wag=1),
            dict(head=(47, 62), bow=(2, -2), slip=0.8, tip=0.1, spin=0.9, push=1),
            dict(head=(50, 57), bow=(0, 0), slip=0.12, tip=-0.05, spin=1.0, push=0.5),
        )
        paint_snake(c, **frames[f])
        if f == 4:
            for x, y, big in ((5, 88, True), (3, 97, False), (6, 106, True), (16, 113, False)):
                spark(c, x, y, big=big)
    elif state == 'hurt':
        paint_snake(
            c,
            head=((66, 60), (69, 64), (62, 61), (54, 58))[f],
            ang=(-0.35, -0.2, -0.05, 0)[f],
            bow=((8, 0), (9, 0), (5, 0), (2, 0))[f],
            slip=(-0.12, 0.2, 0.6, 0.3)[f],
            tip=(0.4, -0.35, 0.18, -0.05)[f],
            spin=(0.2, 0.5, 0.8, 1.0)[f],
            jaw=(0.6, 0.35, 0, 0)[f],
            eye='shut' if f < 3 else 'sly',
            wag=(2, -2, 1, 0)[f],
            squash=(0.6, 1, 0.5, 0)[f],
        )
    else:
        death(c, f)
        return c.image()
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


def death(c: Canvas, f: int) -> None:
    """Off comes the crown; with it goes everything that made the snake look big."""
    if f < 4:
        k = (1.0, 0.84, 0.6, 0.38)[f]
        shift = (0, 5, 14, 20)[f]
        paint_snake(
            c, k=k, shift=shift, crown=False, head=((60, 60), (62, 66), (60, 66), (58, 66))[f], ang=(-0.15, 0.1, 0, 0)[f],
            bow=((6, 0), (8, 0), (5, 0), (3, 0))[f], jaw=(0.7, 0.3, 0, 0)[f], eye='wide', squash=(0.4, 1, 0.6, 0.4)[f], wag=(2, -2, 1, 0)[f],
        )
        if f:  # the big look goes up in smoke around it
            for d in (-1, 1):
                for u, up, r in ((0, 4, 4.4), (6, 5, 3.4), (2, 10, 3.0)):
                    puff(c, FX + shift + d * (44 * k + u - 4), GY - up, r * (1.1 - 0.15 * f))
    elif f < 7:
        plain_snake(c, (92, 106, 118)[f - 4], (1.0, 0.85, 0.6)[f - 4], f)
    c.outline()
    if f < 7:
        # The crown topples forward, bounces and rolls away to the left, then rests and falls to dust.
        x, y, a = ((36, 31, 0.5), (32, 84, 1.7), (31, 101, 3.2), (27, 94, 4.9), (29, 105, 6.283), (29, 105, 6.283), (29, 105, 6.283))[f]
        gone = (0, 0, 0, 0, 0, 0.5, 1.0)[f]
        if f < 6:
            m = At(x, y, a)  # its middle; the brim hangs below that
            crown_whole(c, At(*m(0, 9), a), 0.09 * f, gone)
        if f >= 4:
            gold_dust(c, 29, (0.15, 0.45, 0.75)[f - 4], (0, 0.8, 0.9)[f - 4])
        c.outline()
    else:
        gold_dust(c, 29, 1.0, 0.45)
        c.outline()
