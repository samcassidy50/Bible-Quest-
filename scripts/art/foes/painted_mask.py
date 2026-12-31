"""
The Painted Mask (pretending, mocking): a floating carved theatre mask, all smiles on its turquoise
front and sneering on its plum back, trailing ribbons. Nobody is behind it: edge-on it is only a thin
painted shell. It spins to its sneer and lashes a ribbon; beaten, it cracks into two harmless halves.

The mask is a thin relief turned in depth: both sides and the rim are points (u, v, depth) with a
normal and a paint, turned by `yaw` and drawn nearest first. A guide sheet: the game's sheet is a
smooth redraw (/smooth-foe).
"""

from __future__ import annotations

import math
from functools import lru_cache

from foe_engine import GY, Canvas, ball, ease, flash, hexc, lerp, poly, ramp, spline, wave01
from paint_foes import FRAMES, poof, spark

PAINT = {
    'smile': ramp('0f5560', '178088', '2bb0ac', '63d8c4', 'b4f6dc'),
    'sneer': ramp('35154e', '562277', '7d36a0', 'a558c4', 'd08ce4'),
    'gold': ramp('7a4312', 'b8741c', 'e8a92e', 'ffd75e', 'fff3b4'),
    'coral': ramp('7c1a30', 'b62c3e', 'e84c4a', 'ff7f66', 'ffb89a'),
    'lime': ramp('3f6416', '659422', '96c62e', 'c6ea56', 'ecffa0'),
    'teeth': ramp('a08a6c', 'd2bf98', 'f2e6c4', 'fffaea', 'ffffff'),
    'wood': ramp('6a4024', '966038', 'c08a56', 'dcac78', 'f2cfa0'),
}
HOLE = hexc('140c1c')
FLAT = {'hole': HOLE, 'ink': hexc('2a1030'), 'glint': hexc('fff8d8'), 'ember': hexc('ffb43c')}
EDGE = hexc('22102e')
# Each ribbon: its front, then its darker back.
RED = (ramp('b62c3e', 'e84c4a', 'ff7f66'), ramp('5e1430', '7c1a34', '962440'))
YELLOW = (ramp('d2902a', 'f6c446', 'ffe88c'), ramp('7a4312', '945618', 'ac6a20'))

LIGHT = (-0.5, -0.62, 0.6)
HOME = (59.0, 60.0)  # the middle of the mask at rest
STEP = 0.45  # how finely the relief is sampled, in pixels

# The right half of the mask's outline, from the crest down to the chin.
HALF = [(0, -37), (5, -35), (8, -29), (15, -30.5), (22, -27), (26.5, -18), (27.5, -5), (25, 9), (18.5, 21), (9.5, 30), (0, 33)]
SHAPE = [(x, y) for x, y in spline([(-HALF[1][0], HALF[1][1]), *map(lambda p: (float(p[0]), float(p[1])), HALF)], 4)][4:]
SHAPE = SHAPE + [(-x, y) for x, y in reversed(SHAPE[1:-1])]
THICK = 3.0

# Where the paint has chipped off down to the wood: (u, v, size).
CHIPS = {'smile': [(17, -23, 2.8), (-22, 4, 2.4), (6.5, 27, 2.2)], 'sneer': [(-18, -22, 3.0), (21, 6, 2.4), (-5, 28, 2.0)]}


def rim_distance(u: float, v: float) -> float:
    """How far (u, v) is inside the outline (negative outside)."""
    best, inside = 1e9, False
    for (x1, y1), (x2, y2) in zip(SHAPE, SHAPE[1:] + SHAPE[:1]):
        dx, dy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((u - x1) * dx + (v - y1) * dy) / (dx * dx + dy * dy or 1e-9)))
        best = min(best, math.hypot(u - x1 - t * dx, v - y1 - t * dy))
        if (y1 > v) != (y2 > v) and u < x1 + (v - y1) * dx / dy:
            inside = not inside
    return best if inside else -best


@lru_cache(None)
def field() -> list:
    out = []
    for j in range(int(72 / STEP)):
        for i in range(int(57 / STEP)):
            u, v = -28.5 + i * STEP, -38 + j * STEP
            d = rim_distance(u, v)
            if d > 0:
                out.append((i, j, u, v, d))
    return out


def bump(u: float, v: float, x: float, y: float, rx: float, ry: float) -> float:
    q = ((u - x) / rx) ** 2 + ((v - y) / ry) ** 2
    return (1 - q) ** 2 if q < 1 else 0.0


def chip(side: str, u: float, v: float) -> bool:
    return any(math.hypot(u - x, (v - y) * 1.3) < r * (1 + 0.35 * math.sin(3 * math.atan2(v - y, u - x) + x)) for x, y, r in CHIPS[side])


def arc(u: float, v: float, x: float, y: float, half: float, bend: float, slant: float, thick: float) -> bool:
    """A painted stroke around (x, y): `bend` lifts its middle, `slant` tips it, and its ends taper."""
    t = (u - x) / half
    return abs(t) < 1 and abs(v - (y - bend * (1 - t * t) + slant * t)) < thick * (1 - 0.7 * t * t)


def smile_side(u: float, v: float, d: float, grin: float, wince: bool) -> tuple[float, str]:
    """Height and paint of the smiling face."""
    a = abs(u)
    z = 3.4 * bump(a, v, 18.5, 5, 9, 8) + 4.5 * bump(u, v, 0, 0, 5, 9) + 2.0 * bump(a, v, 11, -13, 11, 7)
    if d < 3.2:
        return z + 1.6 * math.sin(math.pi * min(1, d / 3.2)), 'gold'
    if math.hypot(u, v + 28) < 3.7:
        return z + 2.5 * bump(u, v, 0, -28, 4, 4), 'coral'
    if -8 < v < 5.5 and a < 0.8 + 3.2 * (v + 8) / 13.5:
        return z + 1.5, 'gold'  # a plain carved wedge for a nose
    if wince:
        # Screwed-up eyes and a wobbly mouth.
        side = a - 11.5
        if abs(side) < 7 and min(abs(v + 5 - (side - 7) * 0.42), abs(v + 5 + (side - 7) * 0.42)) < 1.7:
            return z, 'hole'
        if a < 15 and abs(v - 17 - 2.6 * math.sin(u * 0.62)) < 2.0:
            return z, 'hole'
    else:
        # Laughing crescent holes, with nothing behind them but a glint.
        big = ((a - 11.5) / 8.2) ** 2 + ((v + 4) / 8.4) ** 2
        low = ((a - 11.5) / 8.0) ** 2 + ((v - 1.8) / 6.2) ** 2
        if big < 1 and low > 1:
            side = 11.5 if u > 0 else -11.5
            return z, 'glint' if abs(u - side + 1.4) + abs(v + 9) < 1.9 else 'hole'
        # The grin runs from cheek to cheek, a little too wide.
        w = 18.5 + 3.0 * grin
        t = u / w
        if abs(t) < 1:
            top, low = 11.5 - 9.5 * t * t, 11.5 + (13.5 + 1.5 * grin) * (1 - t * t) - 9.5 * t * t
            if top - 1.6 < v < low + 1.6:
                if not top < v < low:
                    return z + 1.2, 'coral'
                if abs(a % 7.6 - 3.8) < 0.5:
                    return z, 'ink'
                return z + 0.4, 'teeth'
    if arc(a, v, 12, -15.5, 8.5, 4.5, 0.5, 2.0):
        return z + 1.4, 'gold'
    if math.hypot(a - 20.3, v - 3.5) < (3.2 if wince else 2.6):
        return z + 0.6, 'coral'
    if chip('smile', u, v):
        return z - 1.2, 'wood'
    return z, 'smile'


def sneer_side(u: float, v: float, d: float, gape: float, wince: bool) -> tuple[float, str]:
    """Height and paint of the sneering face, seen from behind: +u is on the viewer's left."""
    a = abs(u)
    z = 3.0 * bump(a, v, 10, -11, 12, 7) + 6 * bump(u, v, 0, 1, 5, 10) + 3 * bump(u, v, 17, 6, 8, 8)
    if d < 3.2:
        return z + 1.6 * math.sin(math.pi * min(1, d / 3.2)), 'gold'
    if math.hypot(u, v + 28) < 3.7:
        return z + 2.5 * bump(u, v, 0, -28, 4, 4), 'lime'
    # Narrowed holes, cut straight across the top by the brows; the one over the curled lip is tighter.
    ry = 5.0 if u > 0 else 6.6
    if ((a - 11.5) / 8.2) ** 2 + ((v + 4) / ry) ** 2 < 1 and v > -5.2 - (a - 11.5) * 0.42:
        side = 11.5 if u > 0 else -11.5
        return z, 'ember' if abs(u - side - 1.0) + abs(v + 2.6) < 2.0 else 'hole'
    if abs(a - 11.5) < 10 and abs(v - (-8.6 - (a - 11.5) * 0.46)) < 2.5 - 0.1 * abs(a - 11.5):
        return z + 1.8, 'lime'
    # The mouth: a crooked slash, one corner hitched up in a sneer over blunt, clenched teeth.
    t = (u + 1) / 18.5
    if abs(t) < 1:
        line = 17 - 7.5 * t - 3 * t * t + 2.0 * math.sin(t * 4)
        half = (3.0 + 2.2 * (t + 1) * 0.8 + 2.0 * gape) * (1 - t ** 4) ** 0.6
        if abs(v - line) < half + 1.5:
            if abs(v - line) > half:
                return z + 1.2, 'lime'
            if abs(v - line) < 0.6 + 0.9 * gape:
                return z, 'hole'
            if abs((u + 60) % 6.4 - 3.2) < 0.5:
                return z, 'ink'
            return z + 0.4, 'teeth'
    if u > 0 and arc(u, v, 21, 9, 3.5, 3.4, 1, 1.0) or a < 5 and abs(v + 9.5 - a * 0.7) < 0.7:
        return z - 0.8, 'ink'
    if chip('sneer', u, v):
        return z - 1.2, 'wood'
    return z, 'sneer'


def curve_of(u: float, v: float) -> float:
    """The bend of the shell itself: it bulges toward its smile."""
    return 7.0 * (1 - (u / 28) ** 2) - 2.5 * (v / 34) ** 2


def crack(v: float) -> float:
    """Where the crack runs, as u for a height v."""
    return 3.6 * (abs((v + 38) / 11 % 2 - 1) * 2 - 1) + 1.5 * math.sin(v * 0.7)


@lru_cache(None)
def relief(side: str, look: float, wince: bool) -> list:
    """The points of one side: (u, v, z, normal, paint)."""
    sign = 1 if side == 'smile' else -1
    face = smile_side if side == 'smile' else sneer_side
    grid = {}
    for i, j, u, v, d in field():
        h, paint = face(u, v, d, look, wince)
        round_ = 1.6 * min(1.0, d / 3.0)  # the edge is rolled over
        grid[i, j] = (u, v, curve_of(u, v) + sign * (THICK / 2 - 1.6 + round_ + h * (1 if sign > 0 else 0.8)), paint)
    out = []
    for (i, j), (u, v, z, paint) in grid.items():
        def at(a: int, b: int) -> float:
            return grid.get((i + a, j + b), (0, 0, z))[2]
        gu, gv = (at(1, 0) - at(-1, 0)) / (2 * STEP), (at(0, 1) - at(0, -1)) / (2 * STEP)
        n = math.sqrt(gu * gu + gv * gv + 1) * sign
        out.append((u, v, z, -gu / n, -gv / n, 1 / n, paint))
    return out


@lru_cache(None)
def rim() -> list:
    """The edge of the shell, all the way round."""
    out = []
    for (x1, y1), (x2, y2) in zip(SHAPE, SHAPE[1:] + SHAPE[:1]):
        ln = math.hypot(x2 - x1, y2 - y1)
        for i in range(int(ln / STEP) + 1):
            t = min(1.0, i * STEP / ln)
            u, v = lerp(x1, x2, t), lerp(y1, y2, t)
            for k in range(8):
                out.append((u, v, curve_of(u, v) + (k / 7 - 0.5) * THICK, (y2 - y1) / ln, -(x2 - x1) / ln, 0.0, 'gold'))
    return out


class Pose:
    """Where the mask is and how it is turned (degrees): yaw 0 smiles at the viewer, +90 smiles left."""

    def __init__(self, x: float = HOME[0], y: float = HOME[1], yaw: float = 0.0, roll: float = 0.0, pitch: float = 0.0,
                 size: tuple[float, float] = (1.0, 1.0)) -> None:
        self.x, self.y, self.size = x, y, size
        self.cy, self.sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        self.cr, self.sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
        self.cp, self.sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

    def turn(self, u: float, v: float, z: float) -> tuple[float, float, float]:
        x, z = u * self.cy - z * self.sy, u * self.sy + z * self.cy
        y, z = v * self.cp - z * self.sp, v * self.sp + z * self.cp
        return x * self.cr - y * self.sr, x * self.sr + y * self.cr, z

    def at(self, u: float, v: float, z: float = 0.0) -> tuple[float, float, float]:
        x, y, z = self.turn(u * self.size[0], v * self.size[1], z)
        return self.x + x, self.y + y, z


def paint_mask(c: Canvas, pose: Pose, grin: float = 0.0, gape: float = 0.0, wince: bool = False, split: float = -99.0,
               half: int = 0, pivot: tuple[float, float] = (0.0, 0.0)) -> None:
    """
    Draws the mask. The crack is open from the crest down to `split`; `half` (-1 or 1) draws only the
    piece on that side of it, turning about `pivot`.
    """
    near: dict = {}
    for pts in (relief('smile', grin, wince), relief('sneer', gape, wince), rim()):
        for u, v, z, nx, ny, nz, paint in pts:
            nx, ny, nz = pose.turn(nx, ny, nz)
            if nz < -0.05:
                continue
            gap = u - crack(v)
            if half and gap * half < 0:
                continue
            if half and abs(gap) < 1.6:
                paint = 'wood'
            elif not half and v < split and abs(gap) < min(1.7, 0.4 + 0.035 * (split - v)):
                paint = 'hole'
            x, y, d = pose.at(u - pivot[0], v - pivot[1], z)
            p = (math.floor(x), math.floor(y))
            if p not in near or d > near[p][0]:
                near[p] = (d, nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2] + 0.75 * max(0.0, nx) ** 2, paint)
    for (x, y), (d, lit, paint) in near.items():
        # A dark line where a nearer part stands in front of a further one.
        if any((q := near.get(p)) and q[0] - d > 3.5 for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
            c.put([(x, y)], EDGE, EDGE)
        elif paint in FLAT:
            c.put([(x, y)], FLAT[paint], EDGE)
        else:
            c.put([(x, y)], PAINT[paint][sum(1 for b in (0.12, 0.38, 0.72, 0.93) if lit > b)], EDGE)


def ribbon(c: Canvas, pts: list, tones: tuple = RED, width: float = 4.0, slant: float = 0.75) -> None:
    """
    A flat ribbon along the points. Its width always lies the same way, `slant` radians off square to its
    run, like a stroke of a broad pen: it swells, thins to its edge, and shows its darker back as it waves.
    """
    path = spline([(float(x), float(y)) for x, y in pts], 12)
    n = len(path) - 1
    run = math.atan2(path[-1][1] - path[0][1], path[-1][0] - path[0][0]) + math.pi / 2 + slant
    wx, wy = math.cos(run), math.sin(run)
    pieces = []
    for i, ((x1, y1), (x2, y2)) in enumerate(zip(path, path[1:])):
        face = ((x2 - x1) * wy - (y2 - y1) * wx) / (math.hypot(x2 - x1, y2 - y1) or 1)
        a, b = (width * min(1.0, 0.35 + 3 * k / n) for k in (i, i + 1))
        q = poly([(x1 - wx * a, y1 - wy * a), (x2 - wx * b, y2 - wy * b), (x2 + wx * b, y2 + wy * b), (x1 + wx * a, y1 + wy * a)])
        core = poly([(x2 - 1, y2 - 1), (x2 + 1, y2 - 1), (x2 + 1, y2 + 1), (x2 - 1, y2 + 1)])
        pieces.append((face, q | core))
    # The back goes down first, so a fold always lies under the front.
    for face, q in sorted(pieces, key=lambda p: p[0] >= 0):
        c.put(q, tones[0 if face >= 0 else 1][(abs(face) > 0.4) + (abs(face) > 0.93)], EDGE)


def knot(c: Canvas, x: float, y: float, r: float = 3.4) -> None:
    c.solid(ball(x, y, r), PAINT['coral'], EDGE)


def flowing(x: float, y: float, dx: float, dy: float, length: float, phase: float, amp: float = 4.0, waves: float = 1.25) -> list:
    """Points of a ribbon streaming from (x, y) toward (dx, dy), with a ripple running down it."""
    ln = math.hypot(dx, dy)
    dx, dy = dx / ln, dy / ln
    out = []
    for i in range(10):
        t = i / 9
        off = amp * min(1.0, 2.2 * t) * math.sin((waves * t - phase) * math.tau)
        out.append((x + dx * length * t - dy * off, y + dy * length * t + dx * off))
    return out


TIE = (25.5, -12.0)  # where the ribbons are tied, on both sides


def paint_all(c: Canvas, pose: Pose, phase: float, lash: list | None = None, stream: float = 1.0, wide: float = 1.0, **face) -> tuple:
    """The mask with its ribbons: two streaming off each side, or, on the near side, the one it lashes with."""
    ties = sorted((pose.at(s * TIE[0], TIE[1], curve_of(*TIE)) for s in (-1, 1)), key=lambda p: p[0])
    (lx, ly, _), (rx, ry, _) = ties
    ribbon(c, flowing(rx - 2, ry, 1, 0.5 / stream, 36 * stream, phase, 5.2 * wide), RED)
    ribbon(c, flowing(rx - 2, ry + 1, 0.5 * stream, 1, 56, phase + 0.35, 5.4 * wide), YELLOW)
    if lash is None:
        ribbon(c, flowing(lx + 1, ly + 1, -0.1, 1, 62, phase + 0.6, 4.6 * wide), RED, slant=-0.75)
    paint_mask(c, pose, **face)
    knot(c, rx, ry)
    if lash is not None:
        ribbon(c, [(lx, ly), *lash], RED, 6.2)
    knot(c, lx, ly)
    return lx, ly


def frame(state: str, f: int):
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        # It bobs, grinning; then lets itself turn a little too far, and hurries back to the smile.
        a = wave01(f, n)
        yaw = (12, 9, 16, 48, 92, 132, 94, 46)[f]
        pose = Pose(HOME[0], HOME[1] - 2.5 * a, yaw, roll=(-3, -5, -4, 0, 5, 8, 5, 0)[f])
        paint_all(c, pose, f / n, grin=(0.4, 0.8, 1.0, 0.5, 0, 0, 0, 0.2)[f])
    elif state == 'attack':
        x, y, yaw, roll, lash = (
            (62, 61, 24, 6, None),
            (69, 59, 4, 14, None),
            (74, 57, -84, 8, None),
            (76, 57, -160, 10, [(40, 35), (31, 22), (41, 10), (56, 15), (70, 8), (84, 13)]),
            (71, 62, -158, -10, [(37, 50), (28, 63), (17, 58), (6, 68)]),
            (70, 62, -164, -7, [(37, 60), (29, 74), (20, 70), (11, 82)]),
            (66, 61, -262, -2, None),
            (61, 60, -336, -1, None),
        )[f]
        paint_all(c, Pose(x, y, yaw, roll), f / n * 2, lash, stream=(0.9, 0.75, 0.9, 0.55, 0.75, 0.75, 0.9, 1.0)[f], wide=1.2 if 2 <= f <= 5 else 1.0,
                  grin=(0.2, 1.0, 0, 0, 0, 0, 0, 0.2)[f], gape=(0, 0, 0, 0.6, 1.0, 0.6, 0, 0)[f])
        if f == 4:
            for ox, oy, big in ((6, 52, True), (12, 80, True), (22, 76, False)):
                spark(c, ox, oy, big=big)
    elif state == 'hurt':
        k = (1.0, 0.75, 0.4, 0.1)[f]
        paint_all(c, Pose(HOME[0] + 7 * k, HOME[1] - 2 * k, 14 - 26 * k, 16 * k), 0.1 + 0.2 * f, stream=1 - 0.25 * k, wide=1 + 0.4 * k, wince=True)
    else:
        death(c, f)
        return c.image()
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


def death(c: Canvas, f: int) -> None:
    """A crack runs down it, it drops in two halves, and a puff takes them while the ribbons flutter down."""
    x, y = HOME[0] + 3, HOME[1]
    if f < 2:
        paint_all(c, Pose(x, y + f, 4, (6, 2)[f]), 0.2 * f, wince=True, split=(0, 40)[f])
    else:
        k = ease(min(1.0, (f - 1) / 3.5))
        for i, (sx, sy, tones) in enumerate(((30, 44, RED), (92, 40, YELLOW), (100, 56, RED))):
            fall = (f - 2) / 5
            if f == 7 and i != 1:
                continue
            top = min(GY - 8, sy + (GY - 12 - sy) * fall * (1.1 if i != 1 else 0.98))
            sway = 6 * math.sin((fall * 1.4 + i * 0.3) * math.tau)
            ribbon(c, [(sx + sway + 15 * t, top + 4 * math.sin((t * 0.7 + 0.15 * f) * math.tau) - 5 * t) for t in (-1, -0.6, -0.2, 0.2, 0.6, 1)],
                   tones, 3.4)
        if f < 6:
            for s in (-1, 1):
                drop = (0, 0.12, 0.5, 1.0, 1.0)[f - 1]
                roll = s * (0, 10, 34, 74, 80)[f - 1]
                pitch = (0, 0, 20, 48, 52)[f - 1]
                paint_mask(c, Pose(x + s * (13 + (0, 5, 11, 15, 15)[f - 1]), lerp(y, GY - 14, drop), 4, roll, pitch), wince=True, half=s, pivot=(s * 13, 0))
    c.outline()
    if f >= 5:
        for i, px in enumerate((36, 62, 90)):
            poof(c, px, GY - 20 - 4 * (i == 1), (0.12, 0.45, 0.8)[f - 5], (1.35, 1.25, 1.0)[f - 5], salt=3 + i)
    c.outline()
