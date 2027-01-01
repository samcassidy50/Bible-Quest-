"""
Shiverling (the fear in John 3, 18 and 20): a small shadow puppet cut from dusky blue paper, pinned
together with brass fasteners and held up by a stick, whose body is a folded paper concertina. It is
scared of everything, so it keeps puffing itself up to look scary, and then loses its nerve.
First attack: the concertina springs out, up and over, and snaps back.
Its second, heavy attack throws a huge jagged shadow of itself up behind it and pounces with that;
only the small puppet ever lands.
Painted by paint_foes.py (`shiverling`); AI-drafted, needs human review.

The puppet is posed by its points: `hip`, `neck` (the concertina folds between them), feet and hands
(the limbs bend to reach them). The shadow is one jagged outline, `loom`, standing on the same feet.
"""

from __future__ import annotations

import math
from typing import Optional

from PIL import Image

from foe_engine import GY, Canvas, Color, disc, fine, flash, hexc, lerp, line, noise, poly, polyline, ramp

Pt = tuple[float, float]

PAPER = ramp('27344c', '384a67', '4b6080', '8ba3bf', 'd3e2ee')  # shade, sheet, light, cut edge, pale rim
FAR = ramp('1d273b', '29364e', '34445f', '5f7591', '8fa5bd')  # the limbs on the far side
FOLD = ramp('2b3953', '56708f')  # the two faces of a pleat
EDGE = hexc('10151f')
GLOW = ramp('b9c7d6', 'f4f8fb')  # eyes and mouth: holes with the light coming through
PUPIL = hexc('10151f')
BRASS = ramp('8a5c22', 'f0c65a')
WOOD = ramp('5f4327', 'a67c48', 'd3ab70')
WOOD_EDGE = hexc('2a1c12')
SHADE = ramp('0f1523', '182136', '212d47', '465a7c', '7d95b4')  # the big shadow
SHADE_EDGE = hexc('090c14')


def turn(x: float, y: float, a: float) -> Pt:
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))


def sheet(c: Canvas, pts: set, tones: list[Color], edge: Color = EDGE, rim: int = 1, shade: float = 3) -> None:
    """One flat piece of cut paper: a pale rim where the light catches the cut, a darker lower right."""
    for (x, y) in pts:
        if (x - 1, y) not in pts or (x, y - 1) not in pts:
            col = tones[4]
        elif rim > 1 and ((x - 2, y) not in pts or (x, y - 2) not in pts):
            col = tones[3]
        elif (x + 1, y) not in pts or (x, y + 1) not in pts:
            col = tones[3] if rim > 1 else tones[0]
        elif (x + shade, y + shade) not in pts:
            col = tones[0]
        elif (x - 7, y - 8) not in pts and rim > 1:
            col = tones[2]
        else:
            col = tones[1]
        c.px[(x, y)] = col
        c.edge[(x, y)] = edge


def strip(a: Pt, b: Pt, wa: float, wb: float) -> set:
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1
    nx, ny = -dy / n, dx / n
    q = poly([(a[0] + nx * wa, a[1] + ny * wa), (b[0] + nx * wb, b[1] + ny * wb), (b[0] - nx * wb, b[1] - ny * wb), (a[0] - nx * wa, a[1] - ny * wa)])
    return fine(q | disc(a[0], a[1], wa) | disc(b[0], b[1], wb))


def seam(c: Canvas, pts: set) -> None:
    """A dark line round a piece, so it stands off whatever it lies on."""
    c.put([(x + i, y + j) for x, y in pts for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + i, y + j) in c.px], EDGE, EDGE)


def limb(c: Canvas, pts: set, tones: list[Color]) -> None:
    """An arm or a leg: one dark seam round all of it, and a quiet rim (it is only a few pixels wide)."""
    seam(c, pts)
    sheet(c, pts, [tones[0], tones[1], tones[2], tones[2], tones[3]], shade=2)


def brad(c: Canvas, p: Pt) -> None:
    """A brass paper fastener."""
    x, y = int(round(p[0])), int(round(p[1]))
    c.put([(x - 1, y), (x, y), (x - 1, y - 1), (x, y - 1)], BRASS[0], EDGE)
    c.put([(x - 1, y - 1)], BRASS[1], EDGE)


def knee(a: Pt, b: Pt, l1: float, l2: float, side: float) -> Pt:
    """Where a two-part limb bends on its way from a to b (`side` picks which way)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1e-6
    along = (d * d + l1 * l1 - l2 * l2) / (2 * d) if d < l1 + l2 else d * l1 / (l1 + l2)
    out = math.sqrt(max(0.0, l1 * l1 - along * along)) if d < l1 + l2 else 0.0
    return (a[0] + dx / d * along - dy / d * out * side, a[1] + dy / d * along + dx / d * out * side)


def leg(c: Canvas, hip: Pt, foot: Pt, tones: list[Color], side: float, toe: float = 0.0) -> None:
    k = knee(hip, foot, 8.5, 8.5, side)
    foot = (foot[0], foot[1] - 1)
    sole = [(3.5, 1), (3.0, -3), (-2, -4), (-9, 0), (-8, 1)]
    shoe = poly([(foot[0] + p[0], foot[1] + p[1]) for p in (turn(u, v, toe) for u, v in sole)])
    limb(c, fine(strip(hip, k, 2.6, 2.2) | strip(k, (foot[0], foot[1] - 1.5), 2.2, 1.8) | shoe), tones)
    brad(c, k)


def arm(c: Canvas, sh: Pt, hand: Pt, ang: float, tones: list[Color], side: float, spread: float = 0.5, size: float = 1.0) -> None:
    """`ang` is where the fingers point: 0 is left, positive turns them up."""
    l = max(10.5, math.hypot(hand[0] - sh[0], hand[1] - sh[1]) / 2)
    e = knee(sh, hand, l, l, side)
    # Three pointed fingers, snipped out with scissors.
    fan: list[Pt] = []
    for a, r in ((-2.2, 3), (-1.55, 4.2), (-1, 10), (-0.5, 4.6), (0, 11.5), (0.5, 4.6), (1, 10), (1.55, 4.2), (2.2, 3)):
        t = math.pi + ang + a * spread if abs(a) <= 1 else math.pi + ang + a
        fan.append((hand[0] + math.cos(t) * r * size, hand[1] + math.sin(t) * r * size))
    limb(c, fine(strip(sh, e, 2.4, 2.2) | strip(e, hand, 2.2, 1.8) | poly(fan)), tones)
    brad(c, e)


def ear(c: Canvas, root: Pt, ang: float, fold: float, k: float, tones: list[Color]) -> None:
    """A long ear in two pieces: `ang` from upright (positive leans back), `fold` how far the tip flops over."""
    def put(u: float, v: float, at: Pt, a: float) -> Pt:
        p = turn(u * k, -v * k, a)
        return (at[0] + p[0], at[1] + p[1])
    mid = put(0, 15, root, ang)
    low = poly([put(-4, -3, root, ang), put(-6, 8, root, ang), put(-5, 15, root, ang), put(5, 15, root, ang), put(5, 7, root, ang), put(4, -3, root, ang)])
    tip = poly([put(-5, -1, mid, ang + fold), put(-3, 7, mid, ang + fold), put(1, 15, mid, ang + fold), put(4, 6, mid, ang + fold), put(5, -1, mid, ang + fold)])
    if abs(fold) < 0.5:
        sheet(c, fine(low | tip), tones, rim=2)
    else:
        sheet(c, low, tones, rim=2)
        sheet(c, tip, tones, rim=2)


def eye(c: Canvas, at: Pt, rx: float, ry: float, mode: str, look: Pt, slant: float, ang: float) -> None:
    """A round hole in the paper. `slant` cuts its top off at an angle (trying to look fierce)."""
    x, y = at
    if mode == 'shut':
        for s in (-1, 1):
            a = (x - rx * 0.62, y + s * ry * 0.5)
            b = (x + rx * 0.62, y)
            if rx > 7:  # the back eye winces the other way: > <
                a, b = (x + rx * 0.62, y + s * ry * 0.5), (x - rx * 0.62, y)
            pts = line(a, b)
            c.put(pts + [(px, py + 1) for px, py in pts], GLOW[1], EDGE)
        return
    hole = disc(x, y, rx, ry)
    if slant:
        sign = 1 if rx < 7 else -1
        hole = fine(p for p in hole if p[1] > y - ry * 0.55 + sign * (p[0] - x) * slant * 0.55)
    c.put([(px + dx, py + dy) for px, py in hole for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))], PAPER[0], EDGE)
    c.put(hole, GLOW[1], EDGE)
    c.put([p for p in hole if (p[0] + 1, p[1] + 2) not in hole], GLOW[0], EDGE)
    r = 2.1 if rx < 7 else 2.5
    px = x + look[0] * (rx - r - 1.2)
    py = y + look[1] * (ry - r - 1.2)
    c.put([p for p in disc(px, py, r, r + 0.4) if p in hole], PUPIL, EDGE)


def head_shape(sx: float, sy: float, bristle: float, gape: float, chin: float = 0.0) -> list[Pt]:
    """The head's cut edge: smooth in front, snipped into tufts behind. `bristle` raises them."""
    b = bristle
    front = [(4, -18), (-4, -19), (-12, -18), (-19, -13), (-23.5, -5), (-24, 3), (-21, 10), (-14, 15 + gape), (-5, 17 + gape), (3, 17 + gape * 0.8)]
    back = [(6, 14), (9 + b, 20 + 2 * b), (13, 12), (20 + 3 * b, 16 + 3 * b), (19, 6), (26 + 5 * b, 6 + 2 * b), (21, -2), (27 + 6 * b, -6 - 3 * b), (18, -10), (21 + 5 * b, -17 - 5 * b), (11, -15)]
    return [(x * sx, y * sy) for x, y in front + back]


def paint(
    c: Canvas,
    hip: Pt = (66, 105),
    neck: Pt = (64, 92),
    bow: float = 0.0,
    feet: tuple[Pt, Pt] = ((59, 119), (74, 119)),
    toes: tuple[float, float] = (0.0, 0.0),
    knees: tuple[float, float] = (1.0, 1.0),
    hands: Optional[tuple[Pt, Pt]] = None,
    point: tuple[float, float] = (0.9, 0.9),
    spread: float = 0.5,
    grip: float = 1.0,
    elbows: tuple[float, float] = (1.0, -1.0),
    ang: float = 0.0,
    sx: float = 1.0,
    sy: float = 1.0,
    bristle: float = 0.0,
    ears: tuple[float, float] = (0.1, 0.2),
    flop: tuple[float, float] = (0.2, 0.2),
    ear_k: float = 1.0,
    eyes: str = 'wide',
    big: float = 1.0,
    look: Pt = (-0.5, 0.0),
    slant: float = 0.0,
    mouth: str = 'wobble',
    gape: float = 0.0,
    shiver: int = 0,
    girth: float = 1.0,
    stick: Optional[Pt] = (88, 118),
) -> None:
    """`hands`: (far, near) in cell points. `ang`: the head, positive tips it forward (left)."""
    def head(u: float, v: float) -> Pt:
        p = turn(u * sx, v * sy - 14 * sy, -ang)
        return (neck[0] + p[0], neck[1] + p[1])

    # The concertina's spine, from hip to neck.
    dx, dy = neck[0] - hip[0], neck[1] - hip[1]
    n = math.hypot(dx, dy) or 1
    mid = ((hip[0] + neck[0]) / 2 - dy / n * bow, (hip[1] + neck[1]) / 2 + dx / n * bow)

    def spine(t: float) -> tuple[Pt, Pt]:
        x = (1 - t) ** 2 * hip[0] + 2 * t * (1 - t) * mid[0] + t * t * neck[0]
        y = (1 - t) ** 2 * hip[1] + 2 * t * (1 - t) * mid[1] + t * t * neck[1]
        tx = 2 * (1 - t) * (mid[0] - hip[0]) + 2 * t * (neck[0] - mid[0])
        ty = 2 * (1 - t) * (mid[1] - hip[1]) + 2 * t * (neck[1] - mid[1])
        d = math.hypot(tx, ty) or 1
        return (x, y), (-ty / d, tx / d)

    chest = spine(0.72)[0]
    far_sh, near_sh = (chest[0] - 4, chest[1]), (chest[0] + 5, chest[1] + 1)
    if hands is None:
        hands = (head(-15, 13), head(-3, 15))

    if stick:
        rod = line((hip[0] + 2, hip[1] - 4), stick)
        c.put([(x + i, y) for x, y in rod for i in (0, 1, 2)], WOOD[1], WOOD_EDGE)
        c.put(rod, WOOD[2], WOOD_EDGE)
        c.put([(x + 2, y) for x, y in rod], WOOD[0], WOOD_EDGE)
    arm(c, far_sh, hands[0], point[0], FAR, elbows[0], spread, grip)
    leg(c, (hip[0] - 4, hip[1]), feet[0], FAR, knees[0], toes[0])
    ear(c, head(-7, -13), ears[0] - ang, flop[0], ear_k * 0.94, FAR)

    # Pleats: strips that take turns to catch the light, wide at the folds and narrow between them.
    folds = 4 if n < 40 else 5
    nodes = []
    for i in range(folds * 2 + 1):
        t = i / (folds * 2)
        p, q = spine(t)
        w = (12.5 - 2.5 * t) * girth * (1.0 if i % 2 else 0.74)
        nodes.append(((p[0] + q[0] * w, p[1] + q[1] * w), (p[0] - q[0] * w, p[1] - q[1] * w)))
    c.put(disc(hip[0], hip[1], 9 * girth, 5), FOLD[0], EDGE)
    for i, ((a, b), (d, e)) in enumerate(zip(nodes, nodes[1:])):
        face = poly([a, b, e, d])
        c.put(face, FOLD[i % 2], EDGE)
    for i, (a, b) in enumerate(nodes):
        if i % 2:
            c.put(line(a, b), PAPER[3] if n > 16 else PAPER[2], EDGE)

    leg(c, (hip[0] + 5, hip[1]), feet[1], PAPER, knees[1], toes[1])
    brad(c, (hip[0] + 5, hip[1]))

    skull = poly([head(*p) for p in head_shape(1, 1, bristle, gape)])
    # A dark seam, so the head stands off the concertina.
    seam(c, skull)
    sheet(c, skull, PAPER, rim=2, shade=4)
    ear(c, head(9, -12), ears[1] - ang, flop[1], ear_k, PAPER)

    # Little cuts in the cheek, as puppet makers do.
    for u, v in ((13, 2), (15, 7)):
        a, b = head(u, v), head(u + 4, v - 2)
        c.tint(line(a, b), PAPER[3])

    # The face.
    if mouth == 'wobble':
        pts = [head(-16 + i * 3.4, 11 + (1.2 if (i + shiver) % 2 else -1)) for i in range(6)]
        c.put([q for p in polyline(pts) for q in (p, (p[0], p[1] + 1)) if q in skull], GLOW[1], EDGE)
    elif mouth == 'smile':  # sheepish: all on one side
        pts = [head(u, v) for u, v in ((-15, 10), (-12, 12), (-7, 13), (-2, 12), (2, 9))]
        c.put([q for p in polyline(pts) for q in (p, (p[0], p[1] + 1)) if q in skull], GLOW[1], EDGE)
    elif mouth == 'small':
        c.put([p for p in disc(*head(-8, 12), 2.2, 2.6) if p in skull], GLOW[1], EDGE)
    else:  # 'roar': a hole with zigzag teeth
        low = 11 + gape
        up = [(-19, 7.5), (-16, 11), (-13, 8), (-9.5, 12), (-6, 8.5), (-2, 12), (1, 8), (5, 7)]
        down = [(3, low), (0, low - 3), (-3, low + 2), (-7, low - 2), (-10, low + 2), (-14, low - 2), (-17, low)]
        hole = [p for p in poly([head(*p) for p in up + down]) if p in skull]
        c.put(hole, GLOW[1], EDGE)
        hs = set(hole)
        c.put([p for p in hole if (p[0], p[1] + 2) not in hs], GLOW[0], EDGE)
    eye(c, head(-14, -3), 6.4 * big, 7.6 * big, eyes, look, slant, ang)
    eye(c, head(3, -4), 8.2 * big, 9.4 * big, eyes, look, slant, ang)

    arm(c, near_sh, hands[1], point[1], PAPER, elbows[1], spread, grip)


# ── The big shadow ─────────────────────────────────────────────────────────────────────────────

LOOM = [  # its outline, 1 unit = its height, from the feet up the front and down the back
    (-0.06, 0.0), (-0.2, 0.1), (-0.27, 0.26), (-0.23, 0.42), (-0.28, 0.54), (-0.27, 0.67), (-0.2, 0.77),
    (-0.235, 0.9), (-0.19, 1.0), (-0.11, 0.9), (-0.07, 0.8), (0.05, 0.8), (0.1, 0.9), (0.2, 0.99), (0.215, 0.88), (0.19, 0.76),
    (0.33, 0.74), (0.25, 0.63), (0.38, 0.55), (0.26, 0.46), (0.37, 0.34), (0.26, 0.28), (0.32, 0.15), (0.19, 0.13), (0.08, 0.0),
]
LOOM_EARS = (6, 7, 8, 9, 11, 12, 13, 14)  # the edges that stay clean: its ears must read


def loom(c: Canvas, foot: Pt = (66, 120), h: float = 150, wide: float = 1.0, lean: float = 0.0, tick: float = 0.0, jag: float = 1.0,
         claws: tuple[Pt, Pt] = ((-0.48, 0.72), (0.48, 0.74)), point: tuple[float, float] = (1.1, 2.0),
         gape: float = 1.0, eyes: str = 'fierce', holes: float = 0.0, reach: float = 1.0) -> None:
    """
    The shadow it throws. `lean` bends it over to the left more and more toward the top; `jag` is how
    ragged its edge is and `tick` (0..1, looping) how far the flicker has run; `holes` tears it.
    """
    def at(u: float, v: float) -> Pt:
        return (foot[0] + u * h * wide - lean * h * v ** 1.6, foot[1] - v * h)

    def ragged(pts: list[Pt], amp: float, salt: int) -> list[Pt]:
        """Every stretch of the edge torn into teeth that flicker in and out."""
        out: list[Pt] = []
        for i, (a, b) in enumerate(zip(pts, pts[1:] + pts[:1])):
            out.append(a)
            d = math.hypot(b[0] - a[0], b[1] - a[1])
            k = max(1, int(d // 9))
            if i == len(pts) - 1:
                break
            for j in range(k):
                t = (j + 0.5) / k
                s = noise(i, j, salt)
                if i in LOOM_EARS:
                    continue
                push = amp * (2.6 + 1.6 * math.sin((tick + s) * math.tau)) * (0.6 + 0.8 * s)
                out.append((lerp(a[0], b[0], t) + (b[1] - a[1]) / d * push, lerp(a[1], b[1], t) - (b[0] - a[0]) / d * push))
                if j < k - 1:
                    t = (j + 1) / k
                    out.append((lerp(a[0], b[0], t), lerp(a[1], b[1], t)))
        return out

    body = set(poly(ragged([at(u, v) for u, v in LOOM], -jag, 3)))
    # Trim away barbs too thin to be paper.
    near = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))
    core = {(x, y) for x, y in body if all((x + i, y + j) in body for i, j in near)}
    shape = {(x + i, y + j) for x, y in core for i, j in near}
    for i, (sh, (hu, hv)) in enumerate(zip(((-0.17, 0.47), (0.2, 0.47)), claws)):
        a, b = at(*sh), at(hu * reach, hv)
        side = -1 if i == 0 else 1
        l = max(0.2 * h, math.hypot(b[0] - a[0], b[1] - a[1]) / 2)
        e = knee(a, b, l, l, side)
        shape |= strip(a, e, 0.055 * h, 0.04 * h) | strip(e, b, 0.04 * h, 0.03 * h)
        fan = []
        for t, r in ((-2.2, 0.04), (-1.3, 0.055), (-0.85, 0.15), (-0.55, 0.06), (-0.28, 0.17), (0, 0.065), (0.28, 0.17), (0.55, 0.06), (0.85, 0.15), (1.3, 0.055), (2.2, 0.04)):
            w = math.pi + point[i] + t
            fan.append((b[0] + math.cos(w) * r * h, b[1] + math.sin(w) * r * h))
        shape |= poly(fan)
    if holes:
        for i in range(9):
            u, v = at(*((0.2 + 0.1 * noise(i, 1, 5), 0.14 + 0.03 * i) if i % 2 else (-0.22 + 0.06 * noise(i, 1, 5), 0.12 + 0.03 * i)))
            r = holes * h * (0.03 + 0.035 * noise(i, 3, 5))
            shape -= poly([(u - r, v), (u - r * 0.2, v - r * 1.7), (u + r, v - r * 0.2), (u + r * 0.3, v + r * 1.5)])
    # One piece: whatever the tears cut loose is dropped.
    start = next(p for p in sorted(shape, key=lambda p: abs(p[0] - at(0.02, 0.62)[0]) + abs(p[1] - at(0.02, 0.62)[1])))
    whole, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q in shape and q not in whole:
                whole.add(q)
                todo.append(q)
    shape = fine(p for p in whole if p[1] < GY)
    sheet(c, shape, SHADE, SHADE_EDGE, rim=2, shade=4)

    # Its face, a bigger and angrier copy of the puppet's.
    def cut(pts: list[Pt]) -> None:
        hole = [p for p in poly([at(u, v) for u, v in pts]) if p in shape]
        hs = set(hole)
        c.put(hole, GLOW[1], SHADE_EDGE)
        c.put([p for p in hole if (p[0], p[1] + 2) not in hs], GLOW[0], SHADE_EDGE)
    if eyes == 'fierce':
        cut([(-0.195, 0.735), (-0.09, 0.675), (-0.1, 0.63), (-0.15, 0.615), (-0.195, 0.655)])
        cut([(-0.045, 0.675), (0.1, 0.755), (0.115, 0.68), (0.075, 0.625), (0.0, 0.62)])
    else:  # startled: round and uneven
        for u, v, r in ((-0.16, 0.67, 0.05), (0.04, 0.68, 0.065)):
            x, y = at(u, v)
            c.put([p for p in disc(x, y, r * h, r * h * 1.1) if p in shape], GLOW[1], SHADE_EDGE)
            c.put([p for p in disc(x, y, 0.018 * h, 0.022 * h) if p in shape], PUPIL, SHADE_EDGE)
    g = 0.05 * gape
    cut([(-0.2, 0.575), (-0.16, 0.535), (-0.13, 0.57), (-0.09, 0.525), (-0.05, 0.565), (-0.005, 0.525), (0.03, 0.565), (0.1, 0.59),
         (0.06, 0.53 - g), (0.03, 0.545 - g), (-0.01, 0.495 - g), (-0.05, 0.525 - g), (-0.09, 0.485 - g), (-0.13, 0.52 - g), (-0.17, 0.5 - g)])


def splat(c: Canvas, at: Pt) -> None:
    """The shadow knocked flat: a jagged puddle on the ground."""
    pts = []
    for i in range(18):
        a = i / 18 * math.tau
        r = (1.0 if i % 2 else 0.66) + 0.1 * noise(i, 1, 9)
        pts.append((at[0] + math.cos(a) * 70 * r, min(GY - 0.5, at[1] - 7 + math.sin(a) * 15 * r)))
    sheet(c, poly(pts), SHADE, SHADE_EDGE)


def scraps(c: Canvas, at: Pt, k: float, n: int = 7, salt: int = 0, spread: float = 46) -> None:
    """Torn bits of the shadow fluttering down. `k` 0..1."""
    for i in range(n):
        a = lerp(-0.2, math.pi + 0.2, (i + 0.5) / n)
        r = spread * (0.55 + 0.45 * k) * (0.8 + 0.4 * noise(i, 1, salt))
        x, y = at[0] + math.cos(a) * r, min(GY - 3, at[1] - math.sin(a) * r * (1.25 - 0.5 * k) + 16 * k)
        s = (6.6 - 4.0 * k) * (0.7 + 0.6 * noise(i, 2, salt))
        t = noise(i, 3, salt) * 6 + k * 2
        sheet(c, poly([(x + math.cos(t + j * 2.1) * s, y + math.sin(t + j * 2.1) * s * (1.3 if j else 0.8)) for j in range(3)]), SHADE, SHADE_EDGE)


# ── Frames ─────────────────────────────────────────────────────────────────────────────────────


def puffed(p: float, x: float = 0.0, **more) -> dict:
    """p 0: shrunk into itself, hands at its mouth. p 1: drawn up tall, arms out, trying to be scary."""
    neck = (64 + x - 1 * p, lerp(97, 82, p))
    far = (lerp(50, 26, p) + x, lerp(99, 66, p))
    near = (lerp(62, 103, p) + x + 64 * p * (1 - p), lerp(101, 66, p * p))  # swings out round the face
    return dict(
        dict(
            hip=(66 + x, lerp(108, 104, p)), neck=neck, hands=(far, near), point=(lerp(0.7, 1.1, p), lerp(0.7, 2.1, p)), spread=lerp(0.25, 0.6, p),
            sx=lerp(0.9, 1.06, p), sy=lerp(0.88, 1.05, p), bristle=p, ears=(lerp(-0.5, -0.15, p), lerp(0.95, 0.2, p)), flop=(lerp(-1.1, -0.1, p), lerp(1.1, 0.1, p)),
            ear_k=lerp(0.86, 1.0, p), elbows=(1.0, -1.0) if p < 0.35 else (-1.0, 1.0), feet=((58, 119), (74, 119)), knees=(-1.0, 1.0),
        ),
        **more,
    )


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    if state == 'idle':
        p = (0.3, 0.55, 0.85, 1.0, 0.95, 0.5, 0.08, 0.0)[f]
        x = (-1, 1, -1, 1, -1, 1, -1, 1)[f]
        paint(c, **puffed(
            p, x, shiver=f,
            look=((-0.9, 0.1), (-0.9, -0.1), (-0.6, 0.1), (-0.6, 0.1), (0.9, 0.0), (0.9, 0.2), (0.7, 0.3), (-0.8, 0.3))[f],
            slant=(0, 0, 0.5, 0.9, 0, 0, 0, 0)[f], big=(1, 1, 1, 1, 1.06, 1.1, 1.04, 1)[f],
            mouth=('wobble', 'wobble', 'roar', 'roar', 'small', 'wobble', 'wobble', 'wobble')[f], gape=(0, 0, 1, 3, 0, 0, 0, 0)[f],
        ))
    elif state == 'attack':
        if f == 0:  # presses its concertina flat
            paint(c, **puffed(0.0, 2, hip=(68, 110), neck=(67, 104), sx=1.06, sy=0.8, eyes='wide', look=(-0.9, 0), ears=(-0.9, 1.2), girth=1.15, hands=(( 46, 112), (88, 112)), point=(0.0, 3.1)))
        elif f == 1:  # and lets it out
            paint(c, **puffed(0.8, 3, neck=(70, 74), hands=((42, 86), (98, 84)), point=(-0.5, 3.6), look=(-0.8, 0), slant=0.5, mouth='wobble', elbows=(-1, 1)))
        elif f == 2:  # up tall
            paint(c, hip=(68, 104), neck=(76, 51), bow=3, sx=1.0, sy=1.05, bristle=0.8, hands=((42, 38), (110, 38)), point=(1.2, 2.0), spread=0.6, elbows=(-1, 1), ears=(0.2, 0.5), flop=(0.2, 0.3), ear_k=0.8,
                  look=(-0.8, 0.5), slant=0.8, mouth='roar', gape=2, girth=0.9)
        elif f == 3:  # leaning back, at the top of its stretch
            paint(c, hip=(69, 104), neck=(87, 54), bow=9, ang=-0.12, sx=1.0, sy=1.05, bristle=1.0, hands=((52, 32), (115, 54)), point=(1.3, 2.5), spread=0.7, elbows=(-1, 1), ears=(0.1, 0.35), flop=(0.3, 0.5), ear_k=0.75,
                  look=(-0.8, 0.6), slant=1.0, mouth='roar', gape=4, girth=0.9)
        elif f == 4:  # over and down on the hero
            paint(c, hip=(76, 105), neck=(47, 75), bow=-20, ang=0.3, sx=1.08, sy=1.02, bristle=1.0, hands=((14, 92), (22, 105)), point=(-0.25, -0.15), spread=0.7, grip=1.1, elbows=(1, 1), ears=(1.2, 1.5), flop=(0.3, 0.2), ear_k=0.9,
                  look=(-0.9, 0.3), slant=1.0, mouth='roar', gape=6, girth=0.95, feet=((62, 119), (86, 119)), stick=(100, 118))
        elif f == 5:  # eyes open: oh no, it touched something
            paint(c, hip=(76, 105), neck=(53, 77), bow=-15, ang=0.18, sx=1.0, sy=1.0, bristle=0.5, hands=((22, 92), (33, 104)), point=(0.3, 0.2), spread=0.6, elbows=(1, 1), ears=(0.4, 0.9), flop=(0.3, 0.5),
                  look=(-0.7, 0.2), big=1.1, mouth='small', feet=((62, 119), (86, 119)), stick=(98, 118))
        elif f == 6:  # snaps shut
            paint(c, **puffed(0.0, 4, hip=(72, 110), neck=(71, 104), sx=1.08, sy=0.78, eyes='shut', ears=(-1.0, 1.3), girth=1.2, hands=((52, 110), (70, 111)), feet=((62, 119), (80, 119)), stick=(94, 118)))
        else:
            paint(c, **puffed(0.12, 1, look=(0.8, 0.1), big=1.06, shiver=1))
    else:
        paint(c, **(
            puffed(0.4, 5, hip=(70, 105), neck=(78, 90), ang=-0.25, eyes='shut', mouth='roar', gape=3, hands=((46, 74), (106, 84)), point=(0.9, 2.6), elbows=(-1, 1), bristle=1.0, ears=(0.1, 0.9), flop=(0.4, 0.5), feet=((56, 117), (75, 119)), toes=(0.5, 0)),
            puffed(0.2, 6, hip=(71, 107), neck=(78, 95), ang=-0.18, eyes='shut', mouth='roar', gape=2, hands=((54, 86), (100, 92)), point=(0.9, 2.6), elbows=(-1, 1), bristle=0.5, ears=(-0.3, 1.1), flop=(-0.5, 0.8)),
            puffed(0.0, 4, ang=0.05, eyes='shut', mouth='wobble', bristle=0.2),
            puffed(0.1, 1, eyes='wide', look=(-0.8, 0.2), mouth='wobble', shiver=1),
        )[f])
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


TALL = 150  # how high the shadow stands once it is charged


def small(x: float = 0.0, **more) -> dict:
    """The puppet at its shadow's foot, arms up like the shadow's: this is all there really is."""
    return puffed(0.0, x, **dict(dict(hands=((40 + x, 84), (90 + x, 84)), point=(1.1, 2.0), spread=0.6, elbows=(-1, 1), grip=0.9, slant=0.7, look=(-0.7, 0.1), ears=(-0.2, 0.3), flop=(-0.2, 0.3), ear_k=0.75), **more))


def heavy(state: str, f: int) -> Image.Image:
    """The second attack: a huge shadow with a very small puppet under it. Cells have room added all round."""
    c = Canvas()
    if state == 'charge':
        if f == 0:  # gathers itself
            paint(c, **puffed(0.0, 1, hip=(67, 110), neck=(66, 103), sx=1.05, sy=0.82, eyes='shut', girth=1.15, ears=(-0.9, 1.2)))
        elif f < 4:
            loom(c, h=(0, 100, 130, 158)[f], wide=(0, 1.35, 1.12, 0.96)[f], tick=f / 4, jag=(0, 0.7, 1.0, 1.3)[f], gape=(0, 0.2, 0.6, 1.3)[f])
            paint(c, **small((0, 1, -1, 1)[f], shiver=f))
        else:
            i = f - 4
            a = math.sin(i / 4 * math.tau)
            loom(c, h=TALL + 3 * a, wide=1.0 - 0.02 * a, lean=0.02 * math.cos(i / 4 * math.tau), tick=i / 4, gape=1.0 + 0.2 * a)
            paint(c, **small((-1, 1, -1, 1)[i], shiver=i))
    elif state == 'heavy':
        if f == 0:  # shadow and puppet duck together
            loom(c, foot=(68, 120), h=108, wide=1.4, lean=0.1, tick=0.1, jag=1.2, gape=0.5, claws=((-0.36, 0.4), (0.38, 0.42)), point=(0.1, 3.0))
            paint(c, **puffed(0.0, 2, hip=(68, 110), neck=(67, 104), sx=1.05, sy=0.8, slant=0.9, look=(-0.9, 0), hands=((44, 110), (90, 110)), point=(0, 3.1), ears=(-0.9, 1.2), girth=1.15))
        elif f == 1:  # rears back
            loom(c, foot=(70, 120), h=160, wide=0.98, lean=-0.16, tick=0.4, jag=1.4, gape=1.7, claws=((-0.5, 0.88), (0.32, 0.9)), point=(1.3, 2.0))
            paint(c, **small(4, hip=(70, 105), neck=(74, 92), ang=-0.2, hands=((52, 72), (102, 78)), mouth='roar', gape=3))
        elif f in (2, 3):  # in the air: the shadow streams over it like a wave, claws out
            i = f - 2
            loom(c, foot=(106, 116), h=(138, 142)[i], wide=1.0, lean=(0.52, 0.48)[i], tick=i / 2, jag=1.5, gape=1.6, claws=((-0.52, (0.46, 0.5)[i]), (0.3, (0.9, 0.86)[i])), point=(-0.3, 1.0))
            paint(c, hip=(84, 100), neck=(66, 92), ang=0.12, sx=0.92, sy=0.9, bristle=0.6, hands=((36, (92, 95)[i]), (48, (107, 104)[i])), point=(0.1, 0.0), spread=0.7, elbows=(1, 1),
                  ears=(1.0, 1.3), flop=(0.2, (0.2, 0.5)[i]), ear_k=0.8, look=(-0.9, 0.2), slant=0.9, mouth='roar', gape=3, feet=((98, (110, 107)[i]), (102, (104, 108)[i])), toes=(1.9, 1.9), knees=(1, -1), stick=(112, 92))
        elif f == 4:  # flat on its face, and the shadow in shreds
            splat(c, (62, 118))
            scraps(c, (64, 104), 0.1, n=8, salt=4, spread=78)
            paint(c, hip=(88, 101), neck=(64, 108), bow=-3, ang=0.3, girth=0.85, sx=1.08, sy=0.8, eyes='shut', mouth='roar', gape=2, bristle=0.8, hands=((24, 104), (33, 113)), point=(0.1, 0.0), spread=0.8, elbows=(1, 1),
                  ears=(0.7, 1.2), flop=(0.5, 0.5), ear_k=0.85, feet=((93, 84), (105, 90)), toes=(1.9, 2.3), knees=(1, 1), stick=(117, 102))
        elif f == 5:  # one eye up: where did it go?
            scraps(c, (64, 104), 0.55, n=8, salt=4, spread=70)
            paint(c, hip=(78, 110), neck=(66, 103), ang=0.1, sx=0.98, sy=0.88, look=(0.1, -0.8), mouth='small', hands=((42, 112), (54, 114)), point=(0.0, 0.0), elbows=(1, 1),
                  ears=(-0.6, 1.1), flop=(-0.9, 1.0), ear_k=0.86, feet=((62, 119), (84, 119)), stick=(100, 118))
        elif f == 6:  # sheepish: very small, a hand behind its head
            scraps(c, (64, 104), 1.0, n=8, salt=4, spread=60)
            paint(c, **puffed(0.0, 2, sx=0.88, sy=0.86, ang=0.08, big=0.88, look=(0.95, 0.5), mouth='smile', hands=((50, 108), (88, 78)), point=(-0.8, 1.0), elbows=(1, 1), ears=(-1.0, 1.3), flop=(-1.0, 1.1)))
        else:
            paint(c, **puffed(0.1, 1, eyes='wide', look=(-0.8, 0.3), mouth='smile', ears=(-0.7, 1.05)))
    else:
        # Struck while charged: knocked back, the shadow torn and startled, then it pulls itself together.
        h = (146, 130, 120, 118, 124, 134, 144, TALL)[f]
        loom(c, foot=((72, 76, 75, 72, 70, 68, 67, 66)[f], 120), h=h, wide=(0.95, 0.85, 0.78, 0.74, 0.86, 0.96, 1.0, 1.0)[f], lean=(-0.16, -0.18, -0.1, 0.0, 0.04, 0.02, 0.0, 0.02)[f], tick=(0.2, 0.6, 0.1, 0.5, 0.0, 0.3, 0.6, 0.0)[f],
             jag=(1.8, 1.9, 1.6, 1.2, 1.1, 1.0, 1.0, 1.0)[f], gape=(1.6, 1.2, 0.3, 0.1, 0.3, 0.7, 0.9, 1.0)[f], reach=(0.84, 0.86, 1, 1, 1, 1, 1, 1)[f], eyes='round' if f < 5 else 'fierce', holes=(0.7, 1.0, 0.8, 0.6, 0.3, 0, 0, 0)[f])
        if f < 3:
            paint(c, **puffed(0.1, (7, 10, 9)[f], ang=(-0.3, -0.22, -0.05)[f], eyes='shut', mouth=('roar', 'roar', 'wobble')[f], gape=(3, 2, 0)[f], hands=(((48, 80), (108, 88)), ((54, 86), (110, 92)), ((58, 100), (72, 101)))[f],
                              point=((0.9, 2.6), (0.9, 2.6), (0.7, 0.7))[f], elbows=(-1, 1) if f < 2 else (1, -1), feet=((62, 119), (80, 119)), stick=(98, 118)))
        elif f == 3:
            paint(c, **puffed(0.0, 6, look=(0.6, -0.8), big=1.08, mouth='small', stick=(94, 118), feet=((62, 119), (78, 119))))
        elif f == 4:
            paint(c, **puffed(0.0, 4, look=(-0.8, 0), slant=0.4, shiver=1, hands=((48, 96), (88, 98)), point=(0.9, 2.1), elbows=(-1, 1)))
        else:
            paint(c, **small((2, 1, 1)[f - 5], shiver=f))
    c.erase([p for p in c.px if p[1] >= GY])  # nothing sinks into the ground
    c.outline()
    im = c.image(208, 40, 64)
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


# ── Moves of its own ───────────────────────────────────────────────────────────────────────────


def move(f: int) -> Image.Image:
    """It creeps along on tiptoe with its hands at its mouth, knees knocking, and has to look behind it."""
    c = Canvas()
    t = f / 8

    def step(q: float) -> tuple[Pt, float]:  # back along the ground, then a high, careful step
        q %= 1.0
        if q < 0.5:
            return (lerp(-9, 9, q * 2), 0.0), 0.25
        k = (q - 0.5) * 2
        return (lerp(9, -9, k), -11 * math.sin(k * math.pi)), -0.35 * math.sin(k * math.pi)

    (fx, fy), ft = step(t)
    (nx, ny), nt = step(t + 0.5)
    bob = abs(math.sin(t * math.tau))  # up as the feet pass, down as each one lands
    p = 0.12 + 0.12 * bob
    shake = 1 if f % 2 else -1
    paint(c, **puffed(
        p, shake * 0.7, hip=(66, 106 - 3 * bob), neck=(62 + shake * 0.7, 95 - 4 * bob), ang=0.08,
        feet=((62 + fx, 119 + fy), (72 + nx, 119 + ny)), toes=(ft, nt), knees=(-1.0, -1.0), shiver=f,
        look=((-0.9, 0.1), (-0.9, 0.2), (-0.9, 0.0), (-0.6, 0.0), (0.9, 0.0), (0.95, 0.1), (0.9, 0.1), (-0.4, 0.1))[f], big=1.08 if 4 <= f <= 6 else 1.0,
        ears=(-0.5 + 0.12 * shake, 0.9 - 0.12 * shake), stick=(88 + 4 * math.sin(t * math.tau), 116 - 3 * bob),
    ))
    c.erase([q for q in c.px if q[1] >= GY])
    c.outline()
    return c.image()


def trick(f: int) -> Image.Image:
    """It shuts its eyes and slaps wildly with both hands; one of them is bound to hit something."""
    c = Canvas()
    if f == 0:  # don't come any closer!
        paint(c, **puffed(0.3, 4, hands=((40, 84), (52, 100)), point=(1.0, 0.8), look=(-0.9, 0), big=1.08, shiver=0))
    elif f == 1:  # eyes shut, both hands up
        paint(c, **puffed(0.4, 7, ang=-0.15, eyes='shut', hands=((50, 62), (104, 72)), point=(1.3, 2.2), elbows=(-1, 1), spread=0.6, mouth='wobble', shiver=1))
    else:
        # Round and round go the arms, one down while the other is up, the whole puppet running at the hero.
        high, mid, low = ((30, 56), 0.9), ((15, 80), 0.1), ((22, 103), -0.5)
        far, near = ((high, ((92, 62), 1.9)), (mid, ((88, 48), 1.6)), (low, ((13, 82), 0.1)), (high, low), (((40, 100), -0.2), ((60, 104), 0.0)), (((50, 100), 0.7), ((62, 102), 0.7)))[f - 2]
        x = (2, -3, -7, -6, -2, 0)[f - 2]
        wild = f < 6
        paint(c, **puffed(
            0.35 if wild else 0.1, x, hip=(70 + x * 0.4, 106), neck=(62 + x, 93 if wild else 97), bow=-4 if wild else 0, ang=(0.1, 0.16, 0.24, 0.18, 0.05, 0.0)[f - 2],
            eyes='shut' if wild else 'wide', mouth='roar' if wild else 'wobble', gape=(2, 4, 6, 4, 0, 0)[f - 2], bristle=0.8 if wild else 0.1,
            hands=(far[0], near[0]), point=(far[1], near[1]), elbows=((-1, 1), (-1, -1), (1, -1), (-1, 1), (1, 1), (1, -1))[f - 2], spread=0.65 if wild else 0.3, grip=1.1 if wild else 1.0,
            ears=((0.5, 1.2), (0.9, 1.0), (0.6, 1.3), (0.9, 1.1), (-0.5, 1.0), (-0.5, 0.95))[f - 2], flop=(0.3, 0.3) if wild else (-1.0, 1.0),
            look=(-0.7, 0.3) if f == 6 else (0.7, 0.1), big=1.1 if f == 6 else 1.0, shiver=f,
            feet=((58 + x, 119 - (4 if f % 2 and wild else 0)), (76 + x * 0.5, 119 - (0 if f % 2 or not wild else 4))), stick=(94 + x * 0.5, 118),
        ))
        if f == 4:  # slap!
            for a in (2.2, 2.9, 3.6):
                r0, r1 = 10, 15
                c.put(line((14 + math.cos(a) * r0, 80 - math.sin(a) * r0), (14 + math.cos(a) * r1, 80 - math.sin(a) * r1)), GLOW[1], EDGE)
    c.erase([q for q in c.px if q[1] >= GY])
    c.outline()
    return c.image()


EXTRAS = {'move': move, 'trick': trick}
