"""
Stubborn Mule (wanting my own way): a shaggy grey mule of dust and burrs, ears laid back, jaw stuck
out, hooves dug in. It turns its back on the hero and kicks; beaten, it sits down with a huff and
blows away as dust, leaving its burrs behind. `heavy` is its second attack: it paws the ground,
bristling, then gallops head down and butts. Painted by paint_foes.py (`stubborn-mule`); AI-drafted,
needs human review.

It has to turn right round, so it is a little 3D model: every part is a string of balls hung on a
`Frame`, drawn with a depth buffer. World axes are x (right), up, and depth (toward the viewer), in
pixels; in a Frame they are ahead, up and to the mule's own left. `yaw` 0 looks left, a quarter turn
looks at the viewer, a half turn looks right (rump to the hero).
"""

from __future__ import annotations

import math
from typing import Callable, Optional

from PIL import Image

from foe_engine import BANDS5, GY, LIGHT, Canvas, ball, ease, fine, flash, hexc, lerp, noise, ramp, spline
from paint_foes import FRAMES, spark

COAT = ramp('4b4650', '6c6570', '918990', 'b5acac', 'd8cfc6')
FAR = ramp('38343f', '4b4650', '6c6570', '7f7780', '918990')  # legs on the far side
MANE = ramp('2f2a34', '453e48', '5d5560', '776d74', '918990')
MEAL = ramp('8a7a70', 'b3a392', 'd6c8b2', 'ece2cc', 'faf4e4')  # the pale muzzle
DUST = ramp('86683e', 'a88754', 'c8a872', 'dfc695', 'f2e2bc')
DUST_EDGE = hexc('6a5236')
EARS = ramp('7a5450', 'a87a6c', 'c89c88')
HOOF = ramp('2a2329', '40363c', '5c4e50', '7c6b68', '9c8a82')
BURR = ramp('4c2a12', '7c4a1e', 'a86c2e', 'cc9446', 'e8bc6c')
BURR_EDGE = hexc('2e180a')
EYE = ramp('dcb050', 'fbe9a8', 'fffbe6')
TEETH = ramp('b8a67e', 'e4d6ac', 'fbf4da')
MAW = ramp('3c1420', '6a2430', '8e3a40')
EDGE = hexc('221c28')

V3 = tuple[float, float, float]
Ball4 = tuple[float, float, float, float]
SLOPE = 0.16  # the viewer looks down a little, so near hooves stand lower than far ones


def add(a: V3, b: V3, k: float = 1.0) -> V3:
    return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)


def dot(a: V3, b: V3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def unit(a: V3) -> V3:
    n = math.sqrt(dot(a, a)) or 1.0
    return (a[0] / n, a[1] / n, a[2] / n)


def blend(a: V3, ca: float, b: V3, cb: float) -> V3:
    return (a[0] * ca + b[0] * cb, a[1] * ca + b[1] * cb, a[2] * ca + b[2] * cb)


class Frame:
    """A place with its own ahead, up and left, to hang parts on."""

    def __init__(self, at: V3, ahead: V3, up: V3, left: V3) -> None:
        self.at, self.ahead, self.up, self.left = at, ahead, up, left

    @staticmethod
    def facing(x: float, yaw: float) -> 'Frame':
        c, s = math.cos(yaw), math.sin(yaw)
        return Frame((x, 0.0, 0.0), (-c, 0.0, s), (0.0, 1.0, 0.0), (s, 0.0, c))

    def dir(self, a: float, u: float, s: float) -> V3:
        return add(add(blend(self.ahead, a, self.up, u), self.left, s), (0, 0, 0))

    def __call__(self, a: float, u: float, s: float = 0.0) -> V3:
        return add(self.at, self.dir(a, u, s))

    def sub(self, a: float, u: float, s: float = 0.0, pitch: float = 0.0, yaw: float = 0.0, roll: float = 0.0) -> 'Frame':
        """A frame at a point of this one; pitch lifts the nose, yaw turns to its left, roll tips to its left."""
        cp, sp, cy, sy, cr, sr = math.cos(pitch), math.sin(pitch), math.cos(yaw), math.sin(yaw), math.cos(roll), math.sin(roll)
        ahead, left = blend(self.ahead, cy, self.left, sy), blend(self.left, cy, self.ahead, -sy)
        ahead, up = blend(ahead, cp, self.up, sp), blend(self.up, cp, ahead, -sp)
        up, left = blend(up, cr, left, sr), blend(left, cr, up, -sr)
        return Frame(self(a, u, s), ahead, up, left)


class Model:
    """Collects parts, then paints them nearest-first with dark seams where one passes in front of another."""

    def __init__(self) -> None:
        self.buf: dict = {}  # pixel -> (depth, colour, outline, group)

    def part(
        self,
        pts: list[tuple[V3, float]],
        tones: list,
        group: str = 'coat',
        edge=EDGE,
        lift: float = 0.0,
        pick: Optional[Callable[[V3, int, float], Optional[tuple]]] = None,
        cut: Optional[tuple[V3, V3]] = None,
        smooth: int = 5,
        push: float = 0.0,
    ) -> None:
        """
        A tapered string of balls through (point, radius). `pick(normal, tone, t)` may recolour a pixel
        (t runs 0..1 along the string); `cut` = (point, direction) slices off what lies beyond a plane.
        """
        path = [(p[0], p[1], p[2], r) for p, r in pts]
        if smooth and len(path) > 2:
            path = spline(path, smooth)
        balls: list[tuple[Ball4, float]] = []
        total = sum(math.dist(a[:3], b[:3]) for a, b in zip(path, path[1:])) or 1.0
        run = 0.0
        for a, b in zip(path, path[1:]):
            d = math.dist(a[:3], b[:3])
            n = max(1, int(d / max(0.3, min(a[3], b[3]) * 0.045)))
            for i in range(n):
                t = i / n
                balls.append((tuple(lerp(p, q, t) for p, q in zip(a, b)), (run + d * t) / total))
            run += d
        balls.append((path[-1], 1.0))
        for (x, u, d, r), t in balls:
            r = max(0.35, r)
            if not cut:
                u = max(u, r * 0.9)  # nothing sinks into the ground
            y = GY - u + d * SLOPE
            for py in range(int(y - r) - 1, int(y + r) + 2):
                for px in range(int(x - r) - 1, int(x + r) + 2):
                    nx, ny = (px + 0.5 - x) / r, (py + 0.5 - y) / r
                    q = nx * nx + ny * ny
                    if q > 1:
                        continue
                    nz = math.sqrt(1 - q)
                    depth = d + r * nz + push
                    old = self.buf.get((px, py))
                    if old and old[0] >= depth:
                        continue
                    if cut and dot(add((x + nx * r, u - ny * r, d), cut[0], -1), cut[1]) > 0:
                        continue
                    lit = max(0.0, nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]) + lift
                    tone = sum(1 for b in BANDS5[: len(tones) - 1] if lit > b)
                    col = pick((nx, -ny, nz), tone, t) if pick else None
                    self.buf[(px, py)] = (depth, col or tones[tone], edge, group)

    def paint(self, c: Canvas) -> None:
        for (x, y), (d, col, edge, group) in self.buf.items():
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                o = self.buf.get(q)
                if not o or d <= o[0] or o[3] == 'burr':
                    continue
                step, other = d - o[0], o[3] != group
                if group == 'hair':  # locks of the coat part softly
                    if step > 2.2:
                        col = COAT[0]
                elif {group, o[3]} == {'muzzle', 'jaw'} or step > 5 or (other and step > (1.2 if group in ('eye', 'burr', 'teeth') else 2.6)):
                    col = edge
                    break
            c.px[(x, y)] = col
            c.edge[(x, y)] = edge


# ── Parts ──────────────────────────────────────────────────────────────────────────────────────


def tuft(m: Model, root: V3, tip: V3, r: float = 3.0, tones: list = COAT, group: str = 'coat', dusty: float = 0.55, sag: float = 1.5) -> None:
    """A lock of shaggy hair whose end has turned to dust."""
    mid = add(blend(root, 0.45, tip, 0.55), (0, 1, 0), -sag * 0.3)
    m.part([(root, r), (mid, r * 0.8), (tip, 0.5)], tones, group, pick=lambda n, tone, t: DUST[min(4, tone + 1)] if t > dusty else None, lift=0.05, smooth=3)


def shag(m: Model, root: V3, tip: V3, r: float = 4.0, tint: int = 1) -> None:
    """A flat, pointed lock lying on the coat: darker than it, with a dusty end."""
    mid = blend(root, 0.5, tip, 0.5)
    m.part([(root, r), (mid, r * 0.62), (tip, 0.4)], COAT, 'hair', smooth=3,
           pick=lambda n, tone, t: DUST[1 if n[0] > 0.2 else 2] if t > 0.74 else COAT[tint + (n[0] < -0.1)])


def burr(m: Model, at: V3, out: V3, r: float = 3.0) -> None:
    """A prickly seed ball stuck in the coat."""
    o = add(at, out, r * 0.35)
    for i in range(10):
        a = (i + 0.5) / 10 * math.tau
        m.part([(o, 1.2), (add(o, (math.cos(a), math.sin(a), 0.2), r + 1.5), 0.6)], BURR[1:4], 'burr', BURR_EDGE, smooth=0)
    m.part([(add(o, (0, 0, 1.0)), r + 0.3)], BURR, 'burr', BURR_EDGE, lift=0.06, pick=lambda n, tone, t: BURR[0] if tone < 4 and int(n[0] * 3 + 9) % 2 == int(n[1] * 3 + 9) % 2 and n[2] < 0.93 else None)


def leg(m: Model, hip: V3, ankle: V3, sole: V3, bend: V3, l1: float, l2: float, r: tuple[float, float, float], tones: list, group: str) -> None:
    """A leg that bends at the knee to reach `ankle`, a dusty shaggy fetlock and a hoof pointing along `sole`."""
    way = add(ankle, hip, -1)
    d = math.sqrt(dot(way, way))
    w = unit(way)
    a = max(-l1, min(l1, (l1 * l1 - l2 * l2 + d * d) / (2 * d)))
    h = math.sqrt(max(0.0, l1 * l1 - a * a)) if d < l1 + l2 else 0.0
    if d > l1 + l2:
        a = d * l1 / (l1 + l2)
    out = unit(add(bend, w, -dot(bend, w)))
    knee = add(add(hip, w, a), out, h)
    m.part([(hip, r[0]), (blend(hip, 0.45, knee, 0.55), (r[0] + r[1]) / 2), (knee, r[1]), (ankle, r[2])], tones, group, smooth=4)
    # The hoof: a flared block, flat underneath.
    end = add(ankle, sole, 7.5)
    m.part([(add(ankle, sole, 2.0), r[2] + 0.2), (add(ankle, sole, 6.5), r[2] + 2.0)], HOOF, 'hoof' + group, cut=(end, sole), lift=0.08, smooth=0)
    # Feathering over the hoof.
    side = unit((sole[1], -sole[0], 0.0))
    for k in (-1.0, -0.35, 0.35, 1.0):
        root = add(add(ankle, side, k * r[2] * 0.6), (0, 0, 1.6))
        tuft(m, add(root, sole, -2.5), add(add(root, sole, 4.6 - abs(k)), side, k * 3.2), 2.3, tones, group, dusty=0.35, sag=0)


def head(m: Model, h: Frame, ears: tuple[float, float], eye: str, look: tuple[float, float], jaw: tuple[float, float], bray: float, flare: float, brow: float) -> None:
    """
    `ears` are the angles of its left and right ear (0 flat back, 1.5 straight up), `jaw` pushes the
    lower jaw (down, sideways) as it chews, `bray` opens the mouth.
    """
    m.part([(h(-1, 0), 10.5), (h(6, 0), 10.0), (h(14, -0.5), 8.0)], COAT, 'head')
    m.part([(h(13, -0.4), 7.8), (h(21, 0), 8.2)], MEAL, 'muzzle', smooth=0)
    # The jaw hangs under it and juts out past the lip.
    j = h.sub(2, -5, jaw[1], pitch=-0.5 * bray - jaw[0] * 0.05)
    m.part([(j(0, 0), 8.0), (j(11, -2.5), 6.0), (j(21, -4.0), 6.2), (j(28, -2.8), 5.8)], COAT, 'jaw',
           pick=lambda n, tone, t: MEAL[tone] if t > 0.5 else None)
    if bray > 0.1:
        m.part([(j(10, 3), 4.5), (j(20, 2.5), 4.6)], MAW, 'maw', lift=0.1, smooth=0)
        for s in (-3.0, 0.0, 3.0):
            m.part([(h(27.5, -6, s), 1.7), (h(27.8, -8.5, s), 1.7)], TEETH, 'teeth', lift=0.3, smooth=0)
    for s in (-2.6, 1.6):  # two blunt bottom teeth stick up over the lip
        m.part([(j(31.0, 1.0, s), 1.9), (j(31.6, 5.0, s), 1.9)], TEETH, 'teeth', lift=0.3, smooth=0)
    for s in (-1, 1):
        m.part([(h(27.6, 3.8, s * 4.2), 1.5 + flare), (h(26.2, 5.0, s * 5.8), 1.0 + flare * 0.6)], [MAW[0]], 'muzzle', smooth=0, push=1.5)
        # A chin and cheek of shaggy hair.
        tuft(m, h(1, -7, s * 5), h(-3, -17, s * 6), 3.6, group='jaw')
        tuft(m, h(6, -8, s * 5), h(4, -17, s * 6), 3.0, group='jaw')
    tuft(m, j(20, -6), j(17, -13.5), 3.0, MEAL, 'jaw', dusty=0.45)
    tuft(m, j(15, -6), j(11, -12), 2.6, COAT, 'jaw')

    # Eyes: heavy lids, level and sulky.
    for s in (1, -1):
        e = h(8.5, 6.0, s * 5.8)
        r = 6.2 if eye == 'wide' else 5.8
        gaze = unit(h.dir(0.75 + look[0], look[1], s * 0.62))
        lid = unit(h.dir(0.25 if eye != 'wide' else 0.0, 1.0, s * -0.35))
        drop = {'sulk': 0.12, 'wide': 0.86, 'shut': -0.5, 'low': -0.1, 'glare': 0.42}[eye]

        def pick(n: V3, tone: int, t: float, gaze=gaze, lid=lid, drop=drop):
            up = dot(n, lid)
            if up > drop:
                return COAT[max(2, min(4, tone + 1))] if up > drop + 0.22 else EDGE
            if eye == 'shut':
                return COAT[max(1, tone)]
            if dot(n, gaze) > (0.93 if eye == 'wide' else 0.86):
                return EDGE
            return EYE[2] if up > -0.55 else EYE[1]

        m.part([(e, r)], COAT, 'eye', pick=pick)
        # A bristly brow pressed down on it.
        a = h(3.5, 12.6 + (2.5 if eye in ('wide', 'glare') else 0) + brow, s * 8.4)
        b = h(14.0, 10.2 + (3.5 if eye in ('wide', 'glare') else 0) - brow, s * 3.8)
        if eye != 'shut':
            m.part([(a, 1.6), (blend(a, 0.5, b, 0.5), 2.3), (b, 1.5)], MANE, 'brow', smooth=2, push=1.0)

    # Ears: long, and laid back.
    for s, up in ((1, ears[0]), (-1, ears[1])):
        d = lambda k, w=0.0, q=0.0, s=s, up=up: h(-3 - math.cos(up) * k + math.sin(up) * w, 8 + math.sin(up) * k + math.cos(up) * w, s * (5.5 + k * 0.22 + q))
        m.part([(d(0), 3.2), (d(9), 4.6), (d(19), 3.8), (d(29, -1.5), 0.9)], COAT, 'ear' + str(s),
               pick=lambda n, tone, t: DUST[min(4, tone + 1)] if t > 0.86 else None)
        m.part([(d(5, 0, 2.6), 1.6), (d(11, 0, 3.4), 2.4), (d(19, 0, 2.6), 1.9), (d(24, -0.6, 1.6), 0.7)], EARS, 'ear' + str(s), push=0.4)
    # Forelock.
    for s, a, u in ((-3, 5, 13.5), (0.5, 8, 13.5), (3.5, 3, 13.0)):
        tuft(m, h(-1, 9.5, s), h(a, u - 1.5, s * 1.5), 3.0, MANE, 'mane', dusty=0.62)


def paint_mule(
    c: Canvas,
    x: float = 68.0,
    yaw: float = 0.36,
    pitch: float = 0.1,
    hip: float = 41.0,
    hop: float = 0.0,
    squash: float = 1.0,
    neck: tuple[float, float] = (0.0, 0.0),
    nod: float = -0.42,
    turn: float = 0.2,
    tilt: float = 0.0,
    ears: tuple[float, float] = (0.35, 0.2),
    eye: str = 'sulk',
    look: tuple[float, float] = (0.0, -0.1),
    jaw: tuple[float, float] = (0.0, 0.0),
    bray: float = 0.0,
    flare: float = 0.0,
    brow: float = 0.0,
    tail: tuple[float, float] = (0.0, 0.0),
    fore: tuple = ((25, 0), (35, 0)),
    hind: tuple = ((-16, 0), (-5, 0)),
    kick: float = 0.0,
    ruffle: float = 0.0,
    sit: bool = False,
    bristle: float = 0.0,
) -> Frame:
    """
    `hip` is how high its haunches are and `pitch` how far the chest is lifted above them; `neck` moves
    the head (ahead, up), `nod` lifts the nose, `turn` looks round to its left. `fore` and `hind` are the (ahead,
    up) places of the left and right hooves, `kick` turns the hind soles from down (0) to straight back (1).
    `tail` is (swing to its left, lift). `bristle` makes the burrs stand out, with more along its back. Returns the head's frame.
    """
    m = Model()
    g = Frame.facing(x, yaw)
    g.at = (x, hop, 0.0)
    b = g.sub(-20, hip, pitch=pitch)
    q = squash

    # ── Body: big shaggy barrel, haunches to chest.
    m.part([(b(-1, 0), 17.0 * q), (b(17, -1), 17.5 * q), (b(38, 1), 15.5 * q)], COAT)
    # ── Neck and head.
    n0, n1 = b(41, 7), b(53 + neck[0], 25 + neck[1])
    m.part([(n0, 12.5), (blend(n0, 0.5, n1, 0.5), 10.5), (n1, 9.5)], COAT)
    h = g.sub(0, 0, pitch=nod + pitch * 0.4, yaw=turn, roll=tilt)
    h.at = add(n1, h.dir(2, 3, 0))
    head(m, h, ears, eye, look, jaw, bray, flare, brow)
    # Mane: a scruffy crest from the poll to the withers.
    for i in range(6):
        t = i / 5
        r = add(blend(n1, 1 - t, n0, t), blend(b.up, 1.0, b.ahead, -0.75), 9.5 + 2.0 * t)
        for s in (-1, 1):
            tuft(m, add(r, b.left, s * 1.5), add(add(r, blend(b.up, 5 + 5 * noise(i, 8, s) + ruffle * 4, b.ahead, -3.5 - 5 * noise(i, 6, s))), b.left, s * (2.5 + noise(i, 4, s) * 3)), 3.8, MANE, 'mane', dusty=0.66, sag=0)

    # ── Coat: locks hanging off the belly, chest and flanks.
    for s in (-1, 1):
        # A ragged skirt along the belly, then a few locks on the flank, swept back.
        for i, (a, ln) in enumerate(((-2, 13), (3, 18), (10, 13), (14, 20), (22, 15), (27, 19), (35, 13))):
            root = b(a + 2 * (s < 0), -8 * q, s * 9.5 * q)
            shag(m, root, add(add(root, b.dir(-7 + ruffle * 4, 0, s * (1 + ruffle * 3))), (0, -1, 0), ln), 5.8)
        for i, (a, u, w, ln) in enumerate(((13, 5, 16.6, 9), (22, 1, 17.4, 9), (33, 4, 15, 9), (-7, 5, 14.5, 9), (49, 1, 6, 9), (46, 8, 9.5, 8))):
            root = b(a, u * q, s * (w - 1.8) * q)
            shag(m, root, add(add(root, b.dir(-5.5, 0, s * (2.6 + ruffle * 4))), (0, -1, 0), ln), 3.4)
        # Rough hair along the back and over the rump.
        for a, u, ln in ((34, 13.5, 8), (25, 14.5, 9), (14, 14.5, 8), (4, 14.5, 9), (-7, 12, 9)) if pitch < 0.45 else ():
            root = b(a - 2 * (s < 0), u * q, s * 3.5)
            shag(m, root, add(root, b.dir(-ln, 3.4 + ruffle * 4 - (5 if a < 0 else 0), s * 1.5)), 3.4, 2)
    for a, u, s, r in ((6, 8, 14.5, 3.4), (26, -3, 17, 3.0), (-9, -1, 13.5, 2.8), (43, 14, 11, 2.8), (17, 14, -10, 3.0), (30, 0, -16, 3.0), (2, 2, -16.5, 3.2), (-15, 8, 4, 2.8), (44, 0, -13, 2.6)):
        burr(m, b(a, u * q, s * q), unit(b.dir(0, u * 0.6, s)), r * (1 + 0.25 * bristle))
    if bristle > 0:
        for i, a in enumerate((38, 29, 20, 10, 0, -9)):
            s = 3.0 if i % 2 else -2.0
            burr(m, b(a, (15.0 if a > -5 else 12.0) + 3.5 * bristle, s), unit(b.dir(0, 1, 0)), (2.4 + 0.5 * (i % 3)) * (0.6 + 0.5 * bristle))

    # ── Tail: a thin rope with a dusty tassel.
    t0 = b(-15, 8)
    sw, up = tail
    pts = [t0, add(t0, g.dir(-7, 1 + up * 6, sw * 3)), add(t0, g.dir(-11, -7 + up * 15, sw * 9)), add(t0, g.dir(-12, -16 + up * 26, sw * 15))]
    m.part(list(zip(pts, (3.0, 2.2, 2.0, 2.4))), COAT, 'tail')
    ending = unit(add(pts[3], pts[2], -1))
    cross = unit(add(g.dir(-1, 0.2, 0.2), ending, -dot(g.dir(-1, 0.2, 0.2), ending)))
    for k in (-1, 1, 0):
        tuft(m, add(pts[3], cross, k * 1.4), add(add(pts[3], ending, 12 - abs(k) * 2.5), cross, k * 4.0), 3.2, MANE, 'tail', dusty=0.45, sag=0)

    # ── Legs.
    facing_us = b.left[2] > 0
    down = (0.0, -1.0, 0.0)
    for i, s in enumerate((1, -1)):
        near = (s > 0) == facing_us or abs(b.left[2]) < 0.45
        tones, grp = COAT if near else FAR, ('L' if s > 0 else 'R')
        fa, fu = fore[i]
        leg(m, b(37, -4, s * 8), g(fa, fu + 7.5, s * 9), down if fu <= 0 or not kick else unit(g.dir(-0.2, -1, 0)), g.dir(1, 0.2, 0), 17, 17, (8.0, 5.2, 4.3), tones, 'fore' + grp)
        ha, hu = hind[i]
        sole = unit(g.dir(-math.sin(kick * math.pi / 2), -math.cos(kick * math.pi / 2), 0))
        if sit:
            sole = unit(g.dir(1, 0.1, 0))
        if sit:
            leg(m, b(3, -4, s * 12), g(ha, hu + 5, s * 15), sole, g.dir(0.2, 1, 0), 17, 19, (12.5, 8.0, 4.8), tones, 'hind' + grp)
        else:
            leg(m, b(0, -2, s * 9), g(ha, hu + 7.5, s * 10), sole, g.dir(-1, 0.1, 0), 18, 19, (11.0, 5.6, 4.4), tones, 'hind' + grp)
    m.paint(c)
    c.smooth(COAT, list(c.px), 1)
    return h


# ── Dust ───────────────────────────────────────────────────────────────────────────────────────


def puff(c: Canvas, x: float, y: float, r: float, seam: bool = False) -> None:
    if r > 0.8:
        c.solid(ball(x, y, r, r * 0.92), DUST[1:], DUST_EDGE, bands=(0.12, 0.4, 0.75), seam=seam)


def dug_in(c: Canvas, spots: list[tuple[float, float]], size: float = 1.0) -> None:
    """Little banks of dust pushed up in front of the hooves."""
    for i, (x, y) in enumerate(spots):
        for dx, r in ((-5, 2.4), (-1.5, 3.2), (3, 2.2)):
            pts = ball(x + dx * size, y, r * 1.25 * size, r * size)
            c.solid({p: v for p, v in pts.items() if p[1] < y + 1}, DUST[1:], DUST_EDGE, bands=(0.1, 0.35, 0.7), seam=False)


def motes(c: Canvas, x: float, y: float, n: int, spread: tuple[float, float], salt: int) -> None:
    for i in range(n):
        px, py = int(x + (noise(i, 1, salt) - 0.5) * spread[0]), int(y + (noise(i, 2, salt) - 0.5) * spread[1])
        if px < 126 and (px, py) not in c.px:
            c.put([(px, py), (px + 1, py)] if i % 3 == 0 else [(px, py)], DUST[2 + i % 2])


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        a = f / n * math.tau
        paint_mule(
            c, pitch=0.2 + 0.015 * math.sin(a), hip=37 + 0.8 * math.sin(a), neck=(0, 0.8 * math.sin(a - 0.6)),
            ears=((0.3, 0.3, 0.75, 0.35, 0.3, 0.3, 0.3, 0.3)[f], (0.15, 0.15, 0.15, 0.15, 0.15, 0.6, 0.25, 0.15)[f]),
            jaw=(1.2 - 1.2 * math.cos(2 * a), 2.2 * math.sin(2 * a)), tail=(0.7 * math.sin(a), 0.28 + 0.28 * math.sin(a + 0.8)),
        )
        dug_in(c, [(23, GY - 1), (41, GY + 1), (61, GY - 1), (79, GY + 1)], 1.15)
    elif state == 'attack':
        attack(c, f)
    elif state == 'hurt':
        paint_mule(c, x=(71, 73, 70, 69)[f], pitch=(0.34, 0.28, 0.24, 0.21)[f], hip=(35, 34, 36, 37)[f], nod=(0.15, 0.0, -0.2, -0.38)[f], neck=((-4, 2), (-4, 0), (-2, 0), (0, 0))[f],
                   ears=((1.1, 0.8), (0.7, 0.9), (0.4, 0.4), (0.3, 0.15))[f], eye='shut' if f < 3 else 'low', bray=(0.7, 0.45, 0.1, 0)[f],
                   ruffle=(1.0, 0.8, 0.4, 0.1)[f], tail=((0.4, 1.2), (-0.4, 1.0), (0.2, 0.6), (0, 0.3))[f],
                   fore=((25, 0), (35, 0)) if f else ((26, 0), (37, 7)))
        for i in range((5, 5, 3, 0)[f]):
            k = 0.4 + 0.3 * f
            puff(c, 82 + 32 * noise(i, 1, 4) + 5 * k, 58 - 16 * k - 16 * noise(i, 2, 4), (3.8 - i % 2) * (1.15 - 0.3 * f))
    else:
        death(c, f)
        return c.image()
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


def attack(c: Canvas, f: int) -> None:
    """Snort; swing round; rump to the hero, looking back; tuck; KICK; drop; swing back; dig in again."""
    pose = (
        dict(pitch=0.0, hip=39, neck=(0, -5), nod=-0.6, ears=(0.05, 0.0), flare=0.9, eye='low', tail=(0, 0.9), brow=0.8),
        dict(x=66, yaw=1.45, pitch=0.12, hip=42, neck=(-4, 0), nod=-0.3, turn=0.0, ears=(0.8, 0.8), eye='glare', look=(1.4, 0), brow=1.2, tail=(0.8, 0.8), fore=((20, 6), (16, 0)), hind=((-18, 0), (-20, 0))),
        dict(x=72, yaw=2.72, pitch=0.02, hip=37, neck=(-6, 4), nod=-0.1, turn=-1.35, ears=(0.3, 0.3), eye='glare', look=(1.2, 0), fore=((20, 0), (24, 0)), hind=((-14, 0), (-20, 0)), tail=(0, 0.6), brow=1.0),
        dict(x=70, yaw=2.75, pitch=-0.36, hip=58, neck=(-9, 5), nod=-0.15, turn=-0.95, ears=(0.2, 0.2), eye='wide', fore=((15, 0), (20, 0)), hind=((-15, 32), (-19, 28)), kick=0.55, tail=(0, 1.3), bray=0.2),
        dict(x=75, yaw=2.72, pitch=-0.42, hip=60, neck=(-11, 6), nod=0.05, turn=-0.95, ears=(0.1, 0.0), eye='wide', bray=0.9, fore=((13, 0), (18, 0)), hind=((-56, 56), (-55, 42)), kick=1.0, tail=(0.5, 1.25), ruffle=0.8),
        dict(x=72, yaw=2.7, pitch=-0.16, hip=49, neck=(-7, 3), nod=-0.1, turn=-0.95, ears=(0.3, 0.3), eye='glare', look=(0.8, 0), brow=1.0, fore=((17, 0), (22, 0)), hind=((-28, 16), (-32, 11)), kick=0.5, tail=(0, 1.2), bray=0.2),
        dict(x=68, yaw=1.6, pitch=0.12, hip=40, neck=(-4, 0), nod=-0.3, turn=-0.25, ears=(0.5, 0.5), eye='glare', look=(1.4, 0), brow=1.2, fore=((16, 0), (20, 5)), hind=((-18, 0), (-20, 0)), tail=(-0.8, 0.6)),
        dict(yaw=0.5, pitch=0.23, hip=35, neck=(0, 1), nod=-0.3, ears=(0.4, 0.3), tail=(0.4, 0.5)),
    )[f]
    paint_mule(c, **pose)
    if f == 0:
        for x, y, r in ((9, 99, 3.0), (17, 104, 3.8), (8, 107, 2.0)):
            puff(c, x, y, r)
    if f == 4:
        for x, y in ((11, 48), (7, 64), (13, 80)):
            spark(c, x, y, big=True)
    if f in (1, 6):
        for sx in (-1, 1):
            for d, up, r in ((38, 7, 2.6), (33, 4, 4.0), (27, 3, 3.0)):
                puff(c, 66 + sx * d, GY - up, r)
    if f == 7:
        dug_in(c, [(24, GY - 1), (42, GY + 1), (62, GY - 1), (80, GY + 1)], 1.15)


def lumps(x: float, y: float, size: float, salt: int) -> float:
    """Soft 0..1 noise in lumps about `size` pixels wide."""
    gx, gy = x / size, y / size
    ix, iy = math.floor(gx), math.floor(gy)
    tx, ty = ease(gx - ix), ease(gy - iy)
    top = lerp(noise(ix, iy, salt), noise(ix + 1, iy, salt), tx)
    return lerp(top, lerp(noise(ix, iy + 1, salt), noise(ix + 1, iy + 1, salt), tx), ty)


def crumble(c: Canvas, k: float, fray: float) -> None:
    """Turns the painted mule to dust: from the rump forward, its edge fraying (k = 0..1)."""
    light = {col: DUST[min(4, i)] for tones in (COAT, FAR, MANE, MEAL, HOOF) for i, col in enumerate(tones)}
    for (x, y), col in list(c.px.items()):
        v = 0.22 * lumps(x, y, 9, 5) + 0.78 * (1 - x / 128)
        if v < k:
            c.erase([(x, y)])
        elif v < k + fray and col in light:
            c.put([(x, y)], light[col], DUST_EDGE)
    left = set(c.px)
    while left:  # crumbs too small to read are already dust
        todo = [left.pop()]
        crumb = list(todo)
        while todo:
            x, y = todo.pop()
            for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if p in left:
                    left.remove(p)
                    todo.append(p)
                    crumb.append(p)
        if len(crumb) < 70:
            c.erase(crumb)


def death(c: Canvas, f: int) -> None:
    """Stagger, drop, sit down with a thump, one last huff; then the wind takes it, all but its burrs."""
    sit = dict(x=70, yaw=0.5, pitch=0.72, hip=17, neck=(-7, 1), fore=((17, 0), (24, 0)), hind=((4, 1), (8, 1)), sit=True)
    pose = (
        dict(x=71, pitch=0.12, hip=35, nod=-0.1, ears=(0.9, 0.6), eye='wide', bray=0.4, tail=(0, 0.9)),
        dict(x=71, yaw=0.45, pitch=0.5, hip=25, neck=(-4, 1), nod=-0.1, ears=(1.1, 0.9), eye='wide', fore=((16, 0), (23, 0)), hind=((-3, 0), (4, 0)), tail=(0, 1.3)),
        dict(sit, hip=15, nod=-0.55, ears=(0.2, 0.0), eye='shut', squash=1.05, tail=(0.6, 0.3)),
        dict(sit, nod=0.02, ears=(-0.3, -0.35), eye='shut', flare=1.0, tail=(0.6, 0.0)),
        dict(sit, nod=-0.35, ears=(-0.45, -0.5), eye='low', tail=(0.6, 0.0)),
        dict(sit, nod=-0.4, ears=(-0.5, -0.55), eye='low', tail=(0.6, 0.0)),
        None,
        None,
    )[f]
    if pose:
        h = paint_mule(c, **pose)
        if f >= 4:
            crumble(c, (0.33, 0.415)[f - 4], (0.12, 0.16)[f - 4])
        if f == 2:
            for x, r in ((112, 4.2), (119, 2.8), (24, 3.2), (17, 2.0)):
                puff(c, x, GY - r, r)
        if f == 3:
            for d, r in ((8, 1.8), (13, 3.0), (20, 4.8)):
                p = h(27 + d, 2 + d * 0.1, 2)
                puff(c, p[0], GY - p[1] + p[2] * SLOPE, r)
    # What the wind carries off: soft puffs that thin out, up and away from the hero.
    if f == 6:
        dug_in(c, [(44, GY), (58, GY), (72, GY)], 1.5)
    if f >= 4:
        t = f - 4
        for i in range(13 if t < 3 else 7):
            k = (i + noise(i, 1, 9)) / (13 if t < 3 else 7)
            x = (88, 76, 52, 70)[t] + (30, 42, 62, 42)[t] * k
            y = 104 - 48 * noise(i, 2, 9) - 14 * t * (0.4 + k)
            size = (4.0 + 3.4 * noise(i, 5, 9)) * (0.9, 1.0, 0.85, 0.42)[t] * (1.15 - 0.5 * k)
            puff(c, min(x, 118), y, size)
    c.outline()
    if f >= 3:
        motes(c, 78 + 5 * (f - 3), 66 - 5 * (f - 3), (6, 22, 30, 24, 9)[f - 3], (80, 80), f)
    if f >= 5:  # the burrs drop where it sat
        b = Model()
        for i, (x, size, start) in enumerate(((50, 2.6, 6), (66, 3.2, 6), (80, 2.5, 6), (97, 3.0, 5))):
            if f >= start:
                fall = (13, 3, 0)[f - 5]
                burr(b, (x, size + 1.4 + fall, 0), (0, 0, 1), size)
        d = Canvas()
        b.paint(d)
        d.outline()
        c.px.update(d.px)


# ── The second attack: a head-down ram ─────────────────────────────────────────────────────────


def low(nod: float = -1.1, dip: float = 1.0, **more) -> dict:
    """Head down behind its forehead, ears flat along the neck."""
    return {**dict(neck=(6 * dip, -27 * dip), nod=nod, turn=0.12, ears=(nod + 0.55, nod + 0.7), eye='low', look=(0.2, 0.35), flare=0.6, brow=0.8), **more}


# One stroke of the pawing hoof (the near one): lifted ahead, set down, scraped back, swung up again.
PAW = ((33, 9), (32, 0), (12, 0), (17, 11))


def pawing(k: int) -> dict:
    a = k / 4 * math.tau
    return low(
        nod=-1.05 + 0.06 * math.sin(a), pitch=0.02 + 0.03 * math.cos(a), hip=41 - 1.2 * math.cos(a), ruffle=0.75 + 0.2 * math.sin(a), bristle=1.0,
        fore=(PAW[k], (33, 0)), hind=((-20, 0), (-8, 0)), tail=(0.5 * math.sin(a), 1.0 + 0.2 * math.cos(a)), flare=(0.5, 0.7, 1.1, 0.8)[k],
    )


def scraped(c: Canvas, k: float, size: float = 1.0) -> None:
    """Dust thrown back from the pawing hoof (k = 0..1), low and settling behind it."""
    for i in range(6):
        t = (i + 1) / 6
        puff(c, 60 + (14 + 34 * k) * t, GY + 1 - (4 + 20 * k * t * (1.5 - k) * (0.6 + 0.6 * noise(i, 3, 2))), (5.2 - 2.6 * t) * size * (1.1 - 0.7 * k))


def snort(c: Canvas, h: Frame, k: float) -> None:
    """Dust from both nostrils, blown down and ahead."""
    p = h(29, 3)
    x, y = p[0], GY - p[1] + p[2] * SLOPE
    for i, (dx, dy, r) in enumerate(((-6, 3, 2.6), (-12, 1, 3.6), (-10, 8, 2.8), (-18, 5, 2.4))):
        puff(c, x + dx * (0.6 + k), min(GY - 2, y + dy * (0.6 + 0.6 * k)), r * (1.15 - 0.6 * k))


def heavy(state: str, f: int) -> Image.Image:
    c = Canvas()
    if state == 'charge':
        charge(c, f)
    elif state == 'heavy':
        ram(c, f)
    else:
        charged_hurt(c, f)
    c.outline()
    im = c.image(208, 40, 64)
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


def charge(c: Canvas, f: int) -> None:
    """Head goes down, a hoof comes up, the coat bristles; then it paws and snorts until its next turn."""
    if f < 4:
        pose = (
            dict(pitch=0.14, hip=38, neck=(1, -6), nod=-0.6, ears=(0.0, -0.1), eye='low', bristle=0.15, tail=(0.2, 0.6)),
            low(-0.85, 0.55, pitch=0.08, hip=39, fore=((30, 7), (34, 0)), hind=((-18, 0), (-7, 0)), ruffle=0.3, bristle=0.45, tail=(0.4, 0.9)),
            low(-1.0, 0.85, pitch=0.04, hip=40, fore=((14, 0), (33, 0)), hind=((-20, 0), (-8, 0)), ruffle=0.6, bristle=0.75, tail=(0.2, 1.1), flare=0.9),
            low(-1.05, 1.0, pitch=0.03, hip=41, fore=((18, 9), (33, 0)), hind=((-20, 0), (-8, 0)), ruffle=0.8, bristle=1.0, tail=(-0.3, 1.1), flare=1.1),
        )[f]
        h = paint_mule(c, **pose)
        if f in (2, 3):
            scraped(c, (0.3, 0.75)[f - 2], 0.85)
        if f == 3:
            snort(c, h, 0.3)
        return
    k = f - 4
    h = paint_mule(c, **pawing(k))
    if k != 1:
        scraped(c, {2: 0.25, 3: 0.6, 0: 0.95}[k])
    if k >= 2:
        snort(c, h, (0.15, 0.75)[k - 2])


def ram(c: Canvas, f: int) -> None:
    """Crouch, draw back, gallop on the spot (2-3), BUTT with its forehead, stagger, sit dazed, sulk."""
    pose = (
        low(-1.05, 0.85, x=70, pitch=-0.02, hip=36, fore=((24, 0), (34, 0)), hind=((-20, 0), (-8, 0)), ruffle=0.7, bristle=1.0, tail=(0, 0.6)),
        low(-1.05, 0.6, x=80, pitch=0.02, hip=31, fore=((36, 0), (43, 0)), hind=((-18, 0), (-6, 0)), ruffle=0.5, bristle=1.0, tail=(0, 0.3), eye='sulk'),
        low(-1.1, 0.8, x=66, pitch=0.06, hip=42, hop=7, fore=((44, 6), (50, 12)), hind=((-50, 9), (-45, 3)), kick=0.7, ruffle=1.0, bristle=1.0, tail=(0.2, 1.0), eye='sulk'),
        low(-1.1, 0.7, x=66, pitch=-0.04, hip=45, hop=2, fore=((6, 10), (0, 5)), hind=((2, 3), (11, 0)), ruffle=0.8, bristle=1.0, tail=(-0.2, 1.4), eye='sulk'),
        low(-1.0, 1.0, x=56, pitch=0.0, hip=40, fore=((30, 0), (38, 0)), hind=((-46, 0), (-36, 0)), ruffle=1.0, bristle=1.0, tail=(0, 1.5), eye='shut', neck=(15, -15)),
        dict(x=65, pitch=0.16, hip=35, neck=(-5, -2), nod=-0.2, tilt=0.25, ears=(0.8, 0.1), eye='shut', fore=((27, 0), (36, 0)), hind=((-18, 0), (-6, 0)), ruffle=0.5, bristle=0.5, tail=(0.4, 0.8)),
        dict(x=70, yaw=0.5, pitch=0.72, hip=17, neck=(-6, 0), nod=-0.4, tilt=-0.22, ears=(0.9, -0.3), eye='wide', look=(1.6, 0.1), fore=((17, 0), (24, 0)), hind=((4, 1), (8, 1)), sit=True, tail=(0.6, 0.0)),
        dict(x=69, pitch=0.28, hip=33, neck=(0, -1), nod=-0.5, ears=(0.2, 0.05), eye='sulk', tail=(0.3, 0.2)),
    )[f]
    h = paint_mule(c, **pose)
    if f == 0:
        snort(c, h, 0.3)
    if f == 1:
        dug_in(c, [(27, GY - 1), (36, GY + 1)], 1.3)
    if f in (2, 3):  # a trail of dust behind the hooves
        for i in range(9):
            t = noise(i, 1, 6)
            puff(c, 100 + 42 * t + 4 * (f - 2), GY - 3 - 14 * noise(i, f, 6) * (0.4 + t), 5.8 - 3.4 * t)
    if f == 4:
        for x, y, r in ((0, 48, 5.0), (-5, 55, 3.8), (7, 44, 3.4), (-13, 113, 5.0), (-20, 109, 3.6), (-4, 116, 3.8), (-24, 101, 2.4), (-13, 47, 2.4)):
            puff(c, x, y, r)  # dust knocked out of it by the blow
        for x, y in ((-14, 66), (-20, 77), (-14, 87), (-25, 63)):
            spark(c, x, y, big=True)
        for i in range(4):
            puff(c, 108 + i * 8, GY - 3 - 3 * (i % 2), 4.6 - 0.8 * i)
    if f == 5:
        for i in range(5):
            puff(c, 2 + 24 * noise(i, 1, 3), 104 - 18 * noise(i, 2, 3), 4.4 - 2 * noise(i, 3, 3))
    if f == 6:  # seeing specks: a ring of dust round its ears
        for i in range(5):
            a = i / 5 * math.tau + 0.4
            puff(c, 60 + 25 * math.cos(a), 17 + 6 * math.sin(a), 2.4 + 0.7 * math.sin(a))


def charged_hurt(c: Canvas, f: int) -> None:
    """Struck while charged: head thrown up, shoved back, dust everywhere; then the head goes down again."""
    pose = (
        dict(x=74, pitch=0.3, hip=36, neck=(-4, 0), nod=0.1, ears=(1.0, 0.7), eye='shut', bray=0.7, fore=((30, 8), (38, 12)), hind=((-16, 0), (-5, 0)), ruffle=1.0, bristle=1.0, tail=(0.4, 1.4)),
        dict(x=79, pitch=0.26, hip=33, neck=(-5, -2), nod=-0.05, ears=(0.8, 0.9), eye='shut', bray=0.5, fore=((32, 0), (40, 3)), ruffle=1.0, bristle=0.9, tail=(-0.4, 1.1)),
        dict(x=78, pitch=0.2, hip=35, neck=(-3, -4), nod=-0.3, ears=(0.4, 0.5), eye='shut', bray=0.15, fore=((29, 0), (37, 0)), ruffle=0.7, bristle=0.8, tail=(0.3, 0.8)),
        dict(x=75, pitch=0.16, hip=37, neck=(0, -8), nod=-0.55, ears=(0.0, -0.1), eye='low', ruffle=0.5, bristle=0.7, tail=(0, 0.6)),
        low(-0.8, 0.5, x=72, pitch=0.1, hip=39, ruffle=0.5, bristle=0.8, tail=(0.2, 0.8)),
        low(-0.95, 0.8, x=70, pitch=0.06, hip=40, fore=((29, 6), (34, 0)), hind=((-18, 0), (-7, 0)), ruffle=0.6, bristle=0.9, tail=(0.4, 1.0)),
        dict(pawing(2), x=68),
        pawing(3),
    )[f]
    h = paint_mule(c, **pose)
    if f < 4:
        k = f / 3
        for i in range(9):  # dust beaten out of its coat
            t = noise(i, 1, 8)
            puff(c, 88 + 42 * t + 12 * k, 62 - 30 * noise(i, 2, 8) - 16 * k, (6.4 - 2.4 * noise(i, 3, 8)) * (1 - 0.62 * k))
    if f in (6, 7):
        scraped(c, (0.25, 0.6)[f - 6])
        snort(c, h, (0.15, 0.75)[f - 6])
