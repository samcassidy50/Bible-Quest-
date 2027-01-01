"""
Grudge Snail (grudges, blame, old guilt): a sulky plum-coloured snail under heavy brows, dragging a
big spiral shell with stones piled and mortared onto it. It will not put one of them down, and moss
has grown in the gaps. It rears up under the weight and drops the front of its shell on the hero.
Extra moves: it drags itself along, shuts itself in behind a stone door, and flicks a stone off its
pile (and at once puts another in its place). Painted by paint_foes.py (`grudge-snail`); AI-drafted,
needs human review.

The shell is a place (`At`) with a turn: positive tips its front down. The stones, moss, lip and
door are all given in shell coordinates (left is -x, up is -y), so they ride along with it.
"""

from __future__ import annotations

import math

from PIL import Image

from foe_engine import BANDS5, GY, LIGHT, Canvas, Surf, curve, fine, flash, hexc, lerp, poly, ramp, tube, union
from paint_foes import FRAMES, WHITE, spark

SKIN = ramp('3a2540', '5a3b59', '7c5573', 'a07a92', 'caa5b6')
FAR = ramp('2f1e34', '472e48', '624360', '7c5573', '936b85')  # the eye stalk on the far side
SOLE = ramp('6d4658', '9a6a74', 'c4938f', 'dfb6a6', 'f2d6c0')
BROW = ramp('1f1226', '35203d', '4f3357')
SKIN_EDGE = hexc('1f1024')
SHELL = ramp('5b3419', '8d5a28', 'bd853b', 'dfb25c', 'f6dd96')
SHELL_EDGE = hexc('2e180e')
LIP = ramp('9a6b3a', 'c99a58', 'ecc987', 'fbe9bd')
STONES = (
    ramp('3f4859', '616d80', '8996a6', 'b3bfc9', 'dde5e8'),  # blue-grey
    ramp('534a4c', '7a6e6c', 'a29690', 'c8beb2', 'ebe4d6'),  # warm grey
    ramp('343c4e', '525d72', '74829a', '9dabbd', 'c8d4dc'),  # slate
)
STONE_EDGE = hexc('1e2230')
MORTAR = ramp('8b8070', 'b5a993', 'd8cdb5')
MOSS = ramp('2f4a1c', '4d7326', '76a035', 'a9cb55')
MOSS_EDGE = hexc('1c2e12')
EYE = ramp('cdb98c', 'f8edc8', 'ffffff')
PUPIL = hexc('1c1018')
MAW = ramp('3a1022', '6e2338')
GLINT = ramp('e8902a', 'ffd84e', 'fff6c0')
DUST = ramp('8d7a68', 'b8a68f', 'dccdb4', 'f4ead6')
DUST_EDGE = hexc('5a4a3f')
DARK = hexc('1a0f1c')

Pt = tuple[float, float]

R = 35.0  # the shell's radius at its mouth; each turn inward divides it by COIL
COIL = 1.66
MOUTH = math.radians(122)  # where the spiral ends, lower front (angles run clockwise on screen)


class At:
    """A place to hang parts: a centre and a turn (positive tips the left end down)."""

    def __init__(self, x: float, y: float, ang: float = 0.0) -> None:
        self.x, self.y, self.ang = x, y, ang
        self.c, self.s = math.cos(ang), math.sin(ang)

    def __call__(self, u: float, v: float) -> Pt:
        return (self.x + u * self.c + v * self.s, self.y - u * self.s + v * self.c)

    def sub(self, u: float, v: float, ang: float = 0.0) -> 'At':
        return At(*self(u, v), self.ang + ang)

    def back(self, x: float, y: float) -> Pt:
        dx, dy = x - self.x, y - self.y
        return (dx * self.c - dy * self.s, dx * self.s + dy * self.c)


def lump(at: At, rx: float, ry: float, square: float = 2.0) -> Surf:
    """An ellipse that turns with `at`, lit like a ball; `square` above 2 makes it blockier."""
    r = math.hypot(rx, ry) if square > 2 else max(rx, ry)
    out: Surf = {}
    for y in range(int(at.y - r) - 1, int(at.y + r) + 2):
        for x in range(int(at.x - r) - 1, int(at.x + r) + 2):
            a, b = at.back(x + 0.5, y + 0.5)
            a, b = a / rx, b / ry
            q = abs(a) ** square + abs(b) ** square
            if q > 1:
                continue
            e = square - 1
            na, nb = math.copysign(abs(a) ** e, a), math.copysign(abs(b) ** e, b)
            m = math.hypot(na, nb)
            if m > 1:
                na, nb = na / m, nb / m
            nz = math.sqrt(max(0.0, 1 - na * na - nb * nb))
            out[(x, y)] = (min(rx, ry) * nz, na * at.c + nb * at.s, -na * at.s + nb * at.c, nz, 0.0, 0.0)
    return out


def rim(a: float) -> float:
    """The shell's radius at angle `a` (shell coordinates): widest at its mouth, then closing in."""
    return R * COIL ** (-(((a - MOUTH) % math.tau) / math.tau))


def on_rim(deg: float, out: float = 0.0) -> Pt:
    a = math.radians(deg)
    r = rim(a) + out
    return (math.cos(a) * r, math.sin(a) * r)


def rest(ang: float) -> float:
    """How high the shell's centre is when it lies on the ground at this turn."""
    at = At(0, 0, ang)
    return GY - 1 - max(at(*on_rim(d))[1] for d in range(0, 360, 4))


# ── The shell and its load ─────────────────────────────────────────────────────────────────────


def paint_spiral(c: Canvas, at: At) -> set:
    """A coiled tube: every turn is rounded, with a dark line where one turn meets the next."""
    done = set()
    for y in range(int(at.y - R) - 2, int(at.y + R) + 3):
        for x in range(int(at.x - R) - 2, int(at.x + R) + 3):
            u, v = at.back(x + 0.5, y + 0.5)
            r, a = math.hypot(u, v), math.atan2(v, u)
            out = rim(a)
            if r > out:
                continue
            turn = math.log(out / max(r, 0.5)) / math.log(COIL)
            i = int(turn)
            outer = out * COIL**-i
            wide = outer * (1 - 1 / COIL)
            t = (outer - r) / wide  # 0 at the outside of this turn, 1 at the inside
            if r < 2.6:
                col = SHELL[1]
            elif i > 0 and outer - r < 1.15:
                col = SHELL_EDGE if i < 3 else SHELL[0]
            else:
                across = (1 - 2 * t) * 0.85
                nx, ny = u / max(r, 1) * across + u / R * 0.35, v / max(r, 1) * across + v / R * 0.35
                nz = math.sqrt(max(0.05, 1 - nx * nx - ny * ny))
                wx, wy = nx * at.c + ny * at.s, -nx * at.s + ny * at.c
                lit = wx * LIGHT[0] + wy * LIGHT[1] + nz * LIGHT[2] + 0.06
                tone = sum(1 for b in BANDS5 if lit > b)
                # Growth lines on the big outer turn.
                ring = (((a - MOUTH) % math.tau) / math.tau * 13) % 1
                if i == 0 and ring < 0.13 and 0.1 < t < 0.9:
                    tone = max(0, tone - 1)
                col = SHELL[tone]
            c.put([(x, y)], col, SHELL_EDGE)
            done.add((x, y))
    return done


# The pile: (angle on the rim, height over it, half width, half height, own turn, colour, row).
PILE = (
    (-20, 4.0, 7.0, 5.5, 1.15, 2, 0),
    (-148, 4.0, 7.5, 5.5, -1.0, 2, 0),
    (-52, 5.0, 9.0, 6.5, 0.62, 1, 0),
    (-119, 5.0, 9.5, 6.5, -0.5, 1, 0),
    (-85, 5.0, 9.5, 6.5, 0.08, 0, 0),
    (-62, 15.5, 8.0, 5.5, 0.35, 2, 1),
    (-105, 15.5, 10.5, 5.8, -0.16, 0, 1),
)
TOP = (-87, 25.5, 7.8, 5.0, 0.12, 1, 2)
TUFTS = ((-134, 8.5, 2.6), (-101, 9.5, 3.0), (-69, 9.0, 2.8), (-36, 7.0, 2.6), (-82, 20.0, 2.4), (-125, 1.0, 2.2), (-66, 0.0, 2.4))


def stone(c: Canvas, at: At, w: float, h: float, tones: list) -> None:
    body = c.solid(lump(at, w, h, 2.9), tones, STONE_EDGE, lift=0.04)
    # A chipped corner and a crack: simple, big marks.
    c.put([at(w * 0.3, -h * 0.3), at(w * 0.3 + 1, -h * 0.3 + 1), at(w * 0.3 + 1, -h * 0.3 + 2)], tones[1], STONE_EDGE, only=body)
    c.put([at(-w * 0.45, h * 0.3), at(-w * 0.45 + 1, h * 0.3)], tones[1], STONE_EDGE, only=body)


def tuft(c: Canvas, at: At, r: float) -> None:
    """Moss: a cushion with a couple of drips."""
    blob = union(lump(at, r + 0.8, r * 0.8), lump(at.sub(-r * 0.9, r * 0.5), r * 0.62, r * 0.62), lump(at.sub(r * 0.8, r * 0.7), r * 0.6, r * 0.8))
    c.solid(blob, MOSS, MOSS_EDGE, bands=(0.1, 0.42, 0.8), seam=MOSS[0])


def paint_pile(c: Canvas, at: At, jolt: tuple[float, float, float], top) -> None:
    """
    The stones. `jolt` pushes each row (bottom, middle, top) away from the shell; `top` is the loose
    top stone's push from its place (x, y, turn), or None when it is gone.
    """
    bed = [(*at(*on_rim(d, 4.5 if -140 < d < -30 else 3.0)), 6.5 if -140 < d < -30 else 3.5) for d in range(-150, -15, 22)]
    c.solid(tube(bed), MORTAR, STONE_EDGE, bands=(0.2, 0.6))
    c.solid(lump(at.sub(*on_rim(-85, 13 + jolt[1])), 13, 6), MORTAR, STONE_EDGE, bands=(0.2, 0.6))
    if top is not None:
        d, out, w, h, turn, k, row = TOP
        u, v = on_rim(d, out + jolt[row])
        stone(c, at.sub(u + top[0], v + top[1], -turn + top[2]), w, h, STONES[k])
    for d, out, w, h, turn, k, row in reversed(PILE):
        stone(c, at.sub(*on_rim(d, out + jolt[row]), -turn), w, h, STONES[k])
    for d, out, r in TUFTS:
        if d == -82 and top is None:
            continue
        tuft(c, at.sub(*on_rim(d, out + jolt[1 if out > 12 else 0])), r)


def paint_door(c: Canvas, at: At, shut: float, peek: float, glint: float) -> None:
    """
    The shell's mouth seen from the front, and the stone slab that closes it. `shut` swings the slab
    on its front edge (0 open, 1 closed); `peek` is how wide the eyes in the dark are open.
    """
    m = at.sub(*on_rim(150, -14.5), 0.1)
    w, h = 13.5, 16.5
    c.solid(lump(m, w + 2.5, h + 2.5), LIP, SHELL_EDGE, bands=(0.1, 0.4, 0.75))
    hole = fine(lump(m, w, h))
    c.put(hole, DARK, SHELL_EDGE)

    def eyes(y: float, open_: float) -> None:
        for u, slope in ((-5.0, 0.35), (4.0, -0.35)):
            for i in range(-3, 4):
                cut = slope * i  # angry: the inner ends are lower
                for j in range(-3, 4):
                    if (i / 3.4) ** 2 + (j / (3.2 * open_ + 0.01)) ** 2 <= 1 and j > cut - 1.4:
                        col = PUPIL if i == -1 and abs(j) < 2 else GLINT[2] if glint > 0.5 else GLINT[1]
                        c.put([m(u + i, y + j)], col, SHELL_EDGE, only=hole)

    if shut < 1 and peek > 0:
        eyes(-3, peek)
    if shut <= 0:
        return
    d = m.sub(-w * (1 - shut), 0)
    slab = c.solid(lump(d, max(2.0, w * shut), h, 2.4), STONES[0], STONE_EDGE, lift=0.1)
    if shut >= 1:
        # A jagged crack right across, wide enough to glare through.
        up = [(-13, -3), (-9, -6), (-5, -5), (-1, -7), (3, -5), (8, -7), (13, -4)]
        down = [(13, -1), (8, 0), (4, 1), (-1, 0), (-5, 1), (-9, 0), (-13, -1)]
        gap = poly([d(*p) for p in up + down])
        c.put(gap, DARK, STONE_EDGE, only=slab)
        for u in (-5.0, 4.0):
            tall = (0, 1, 3)[int(round(peek * 2))]
            for i in range(-2, 3):
                for j in range(-tall + (1 if tall > 1 and i * u < 0 else 0), 1 if tall else 0):  # angry: cut off at the inner corners
                    c.put([d(u + i, -1 + j)], GLINT[2] if glint > 0.5 and i == 0 else GLINT[1], STONE_EDGE, only=gap)
        c.put(curve([d(-3, 1), d(-5, 6), d(-3, 11)]), STONES[0][1], STONE_EDGE, only=slab)
        c.put([d(5, 7), d(6, 7), d(6, 8), d(4, -10), d(5, -10)], STONES[0][1], STONE_EDGE, only=slab)
        tuft(c, d.sub(8, 12), 2.2)


# ── The snail itself ───────────────────────────────────────────────────────────────────────────


def paint_eye(c: Canvas, root: Pt, at: Pt, bend: float, mode: str, look: Pt, far: bool) -> None:
    """An eye on its stalk, under a brow like a doorstep. Modes: glare, wide, shut, strain."""
    tones = FAR if far else SKIN
    r = 5.4 if far else 6.4
    x, y = at
    mid = ((root[0] + x) / 2 + bend, (root[1] + y) / 2)
    c.solid(tube([(*root, 4.0), (*mid, 3.0), (x, y + r * 0.6, 3.2)]), tones, SKIN_EDGE)
    c.solid(lump(At(x, y), r + 1.3, r + 1.1), tones, SKIN_EDGE, lift=0.05)
    side = 1 if far else -1  # the brows meet low between the eyes
    white = fine(lump(At(x - 0.8, y + 0.4), r, r - 0.2))
    if mode in ('shut', 'strain'):
        # Screwed tight: an arrowhead pointing inward.
        k = side
        c.put(white, tones[3], SKIN_EDGE)
        c.put(curve([(x - k * 4, y - 1), (x + k * 3, y + 1.5)], 3) + curve([(x + k * 3, y + 1.5), (x - k * 4, y + 4)], 3), SKIN_EDGE)
        drop, tilt = -5.4, 0.3
    else:
        c.put(white, EYE[1], SKIN_EDGE)
        c.put(fine(p for p in white if p[1] > y + r * 0.5), EYE[0])
        pr = 1.7 if mode == 'wide' else 2.3
        pupil = lump(At(x - 0.8 + look[0] * (r - 2.6), y + 0.8 + look[1] * (r - 2.6)), pr, pr + 0.5)
        c.put(fine(p for p in pupil if p in white), PUPIL, SKIN_EDGE)
        drop, tilt = (-5.2, 0.2) if mode == 'wide' else (-1.6, 0.42)
        # The heavy lid.
        lid = [p for p in white if p[1] + 0.5 < y + drop + 1.5 + side * (p[0] + 0.5 - x) * tilt]
        c.put(fine(lid), tones[1], SKIN_EDGE)
    b = At(x + side * 0.6, y + drop, -side * tilt)
    c.solid(lump(b, r + 2.2, 2.7, 2.6), BROW, SKIN_EDGE, bands=(0.35, 0.75))


def paint_head(c: Canvas, x: float, y: float, near: Pt, far: Pt, eye: str, look: Pt, mouth: str, tip: float = 0.0) -> None:
    """The face: `near` and `far` place the eyes from the head's middle; `tip` nods it down."""
    h = At(x, y, tip)
    face = c.solid(union(lump(h, 11, 9.5), lump(h.sub(-3.5, 3.5), 9.5, 7)), SKIN, SKIN_EDGE, lift=0.06, seam=SKIN[1])
    # Two short feelers under the nose.
    for u, v, du, dv in ((-10.5, 5, -4, 4.5), (-5, 8, -2, 5)):
        a, b = h(u, v), h(u + du, v + dv)
        b = (b[0], min(b[1], GY - 3))
        c.solid(tube([(*a, 2.2), (*b, 1.7)], smooth=0), SKIN, SKIN_EDGE, seam=False)
    if mouth == 'sulk':
        c.put(curve([h(-11, 5.4), h(-8, 1.8), h(-3, 1.4), h(1.5, 3.2), h(3.5, 7)]), SKIN_EDGE, only=face)
        c.put(curve([h(-7, 4), h(-3, 3.6), h(0, 5)]), SKIN[4], SKIN_EDGE, only=face)  # the pushed-out lower lip
    else:
        k = {'grit': 0.35, 'ow': 0.75, 'roar': 1.0}[mouth]
        maw = fine(p for p in lump(h.sub(-5, 3.2), 5.5 + k, 1.6 + 4.2 * k) if p in face)
        c.put(maw, MAW[0], SKIN_EDGE)
        if k > 0.5:
            c.put(fine(p for p in lump(h.sub(-4.5, 4.5 + 2 * k), 3.6, 2.4) if p in maw), hexc('c85a6e'), SKIN_EDGE)
        else:
            c.put(curve([h(-10, 3), h(0, 3)]), EYE[1], SKIN_EDGE, only=maw)
    c.put([h(4, -3), h(5, -3), h(6, 1)], SKIN[1], SKIN_EDGE, only=face)
    paint_eye(c, h(2.5, -6), (x + near[0], y + near[1]), 1.5, eye, look, False)


def paint_snail(
    c: Canvas,
    shell: tuple[float, float, float] = (78.0, 81.0, 0.0),
    head: Pt = (25.0, 89.0),
    near: Pt = (4.0, -22.0),
    far: Pt = (-10.0, -19.0),
    eye: str = 'glare',
    look: Pt = (-0.75, 0.35),
    mouth: str = 'sulk',
    tip: float = 0.0,
    front: float = 31.0,
    tail: float = 119.0,
    foot: list | None = None,
    jolt: tuple[float, float, float] = (0.0, 0.0, 0.0),
    top: tuple[float, float, float] | None = (0.0, 0.0, 0.0),
    ripple: float | None = None,
    hump: float = 0.0,
    saddle: tuple[float, float, float] = (-4.0, 26.0, 0.0),
) -> At:
    """
    `shell` is its centre and turn, `front` and `tail` the ends of the foot (or give its whole line
    of (x, y, radius) in `foot`, tail first), `ripple` the phase of a wave running through the sole.
    """
    S = At(*shell)
    hx, hy = head
    paint_eye(c, (hx - 4, hy - 6), (hx + far[0], hy + far[1]), -1.0, eye, look, True)
    if foot is None:
        mid = lerp(front, tail, 0.5)
        foot = [
            (tail, GY - 2, 2.0),
            (lerp(front, tail, 0.84), GY - 6, 5.8),
            (mid, GY - 9 - hump, 9.0 + hump),
            (lerp(front, tail, 0.2), GY - 9, 9.5),
            (front, GY - 11, 9.0),
            (lerp(front, hx, 0.5) + 3, lerp(GY - 11, hy, 0.6), 8.8),
            (hx + 1, hy, 8.5),
        ]
    body = {p: v for p, v in tube(foot).items() if p[1] < GY}

    def skin(px: int, py: int, tone: int, s: float, u: float):
        lift = 0.0 if ripple is None else 1.6 * max(0.0, math.sin(px * 0.16 + ripple))
        if py > GY - 5 - lift:  # the pale sole
            return SOLE[max(0, tone - (1 if py > GY - 3 else 0)) + (1 if tone < 2 else 0)]
        return None

    solid = c.solid(body, SKIN, SKIN_EDGE, pick=skin, lift=0.1)
    c.smooth(SKIN, solid, 4)
    for i, (dx, dy) in enumerate(((0.9, -8), (0.74, -7), (0.3, -8), (0.14, -7), (0.06, -12))):
        bx, by = lerp(front, tail, dx), GY + dy
        c.put([(bx, by), (bx + 1, by), (bx + 1, by + 1)], SKIN[1 if i % 2 else 3], SKIN_EDGE, only=solid)
    paint_pile(c, S, jolt, top)
    paint_spiral(c, S)
    # The lip at the shell's mouth, over the neck.
    lip = [(*S(*on_rim(d, -1.0)), r) for d, r in ((196, 1.6), (176, 2.8), (152, 3.3), (126, 3.0))]
    c.solid(tube(lip), LIP, SHELL_EDGE, bands=(0.1, 0.4, 0.75))
    # The soft hump of its back that the shell sits in; it also hides where the spiral ends.
    u, v, turn = saddle
    hug = lump(At(*S(u, v), min(S.ang, 0.22) + turn), 25, 8.5)
    c.smooth(SKIN, c.solid({p: q for p, q in hug.items() if p[1] < GY - 3}, SKIN, SKIN_EDGE, lift=0.1, seam=SKIN[1]), 3)
    paint_head(c, hx, hy, near, far, eye, look, mouth, tip)
    return S


def puffs(c: Canvas, spots) -> None:
    for x, y, r in spots:
        c.solid(lump(At(x, min(y, GY - 1 - r)), r, r), DUST, DUST_EDGE, bands=(0.1, 0.4, 0.8), seam=False)


def chips(c: Canvas, spots) -> None:
    for i, (x, y, r) in enumerate(spots):
        c.solid(lump(At(x, y, i * 0.7), r, r * 0.8, 2.8), STONES[i % 2], STONE_EDGE, seam=False)


def streaks(c: Canvas, lines, thick: float = 1.6) -> None:
    """Speed lines: white tapers (thickest in the middle), drawn only on empty cells."""
    for pts in lines:
        n = len(pts) - 1
        taper = tube([(x, y, 0.5 + thick * math.sin(math.pi * i / n)) for i, (x, y) in enumerate(pts)])
        c.put(fine(p for p in taper if p not in c.px), WHITE)


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    if state == 'idle':
        # It sighs under the load: the shell sinks, the stones settle a beat later, the eyes sag.
        a = math.sin(f / 8 * math.tau)
        b = math.sin((f - 1) / 8 * math.tau)
        d = math.sin((f - 2) / 8 * math.tau)
        paint_snail(
            c,
            shell=(78, 81 + 2.0 * a, 0.035 * b),
            head=(25, 89 + 1.6 * b),
            near=(4 - 1.0 * d, -22 + 2.2 * d),
            far=(-10 - 1.2 * d, -19 + 2.6 * d),
            jolt=(0, -0.6 * b, -1.0 * d),
        )
    elif state == 'attack':
        attack(c, f)
    elif state == 'hurt':
        kw = (
            dict(shell=(83, 80, -0.2), head=(36, 87), near=(7, -21), far=(-8, -21), mouth='ow', jolt=(1, 2, 3), top=(2, -3, -0.3), front=38, tail=121),
            dict(shell=(83, 83, -0.14), head=(37, 92), near=(6, -18), far=(-8, -17), mouth='ow', jolt=(0, 1, 2), top=(2, -1, -0.2), front=39, tail=121),
            dict(shell=(81, 84, -0.05), head=(33, 94), near=(4, -16), far=(-9, -14), mouth='grit', jolt=(0, 0, 0), front=36, tail=120),
            dict(shell=(79, 82, 0), head=(28, 91), near=(4, -19), far=(-9, -17), mouth='sulk', front=33, tail=119),
        )[f]
        paint_snail(c, eye='shut' if f < 3 else 'glare', **kw)
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


def attack(c: Canvas, f: int) -> None:
    """Brace, heave the front up, hang there, topple, CRASH, bounce, and drag itself straight again."""
    if f == 0:
        paint_snail(c, shell=(81, 84, -0.06), head=(31, 96), near=(4, -17), far=(-9, -15), mouth='grit', front=35)
    elif f in (1, 2):
        up = (0.5, 1.0)[f - 1]
        foot = [(119, GY - 2, 1.6), (110, GY - 6, 5.5), (95, GY - 9, 9.0), (lerp(74, 76, up), lerp(108, 103, up), 10.0),
                (lerp(54, 56, up), lerp(102, 86, up), 10.0), (lerp(42, 44, up), lerp(90, 68, up), 9.0), (lerp(32, 34, up), lerp(77, 52, up), 8.5)]
        paint_snail(c, shell=(lerp(80, 82, up), lerp(79, 75, up), lerp(-0.25, -0.44, up)), head=(lerp(31, 33, up), lerp(77, 52, up)), near=(5, -19), far=(-8, -19), eye='wide', look=(-0.7, 0.6),
                    mouth=('grit', 'roar')[f - 1], foot=foot, jolt=(0, 0, 0.5 * up), top=(up, 0, -0.1 * up))
    elif f == 3:
        foot = [(121, GY - 14, 1.6), (110, GY - 11, 5.5), (95, GY - 9, 9.0), (76, 104, 10.0), (58, 98, 10.0), (44, 95, 9.0), (31, 96, 8.5)]
        paint_snail(c, shell=(67, 69, 0.42), head=(28, 96), near=(-5, -15), far=(-14, -8), eye='wide', look=(-0.7, 0.7), mouth='roar', foot=foot, jolt=(0, 0.5, 1), top=(0, 0, 0.2))
        streaks(c, [[(62, 7), (80, 9), (96, 18), (106, 32)], [(88, 27), (100, 35), (108, 48)], [(106, 56), (111, 66), (112, 78)]])
    elif f == 4:
        foot = [(123, GY - 31, 1.6), (116, GY - 22, 4.5), (104, GY - 12, 7.5), (84, GY - 8, 8.0), (56, GY - 7, 7.0), (36, GY - 7, 7.0), (27, 111, 7.0)]
        puffs(c, [(10, 101, 5.0), (16, 95, 4.0), (8, 110, 4.4), (5, 92, 2.6)])
        paint_snail(c, saddle=(-15, 27, -0.32), shell=(66, 82, 1.2), head=(28, 110), near=(-6, -10), far=(-15, -4), eye='strain', mouth='grit', foot=foot, jolt=(0, 0.5, 0.5), top=(0, 0, 0.1))
        crash(c)
    else:
        i = f - 5
        foot = [(121, GY - (12, 3, 2)[i], 1.6), (111, GY - (11, 7, 6)[i], 5.2), (96, GY - 9, 8.8), (76, GY - 9, 9.5), (52, GY - 9, 9.5), ((35, 34, 32)[i], GY - 9, 8.8), ((27, 27, 26)[i], (105, 99, 92)[i], 8.2)]
        paint_snail(c, shell=((66, 73, 77)[i], (77, 82, 82.5)[i], (0.62, 0.22, 0.04)[i]), head=((26, 26, 25)[i], (104, 97, 91)[i]), near=((-3, 1, 4)[i], (-14, -18, -20)[i]), far=((-13, -11, -10)[i], (-9, -14, -17)[i]),
                    eye=('shut', 'glare', 'glare')[i], mouth=('grit', 'sulk', 'sulk')[i], foot=foot, jolt=((0.5, 1, 2), (0, 0, 0), (0, 0, 0.5))[i], top=((0, 0, 0.12), (0, 0, 0), (0, 0, 0))[i])
        if f == 5:
            puffs(c, [(7, 113, 3.4), (14, 117, 2.4), (116, 117, 2.4)])


def crash(c: Canvas) -> None:
    """The load hitting the ground: dust both ways, chips of stone and sparks."""
    puffs(c, [(10, 116, 3.6), (4, 117, 2.2), (98, 116, 3.4), (106, 115, 4.2), (115, 117, 2.8)])
    chips(c, [(6, 82, 2.6), (12, 34, 2.4), (28, 24, 2.8), (4, 46, 2.0)])
    for x, y, big in ((4, 72, True), (20, 36, True), (36, 16, False), (118, 106, True)):
        spark(c, x, y, big=big)


# ── Extra moves ────────────────────────────────────────────────────────────────────────────────


def move(f: int) -> Image.Image:
    """Stretch the front out, then haul the shell after it; the load sways back, then forward."""
    c = Canvas()
    t = f / 8 * math.tau
    reach = 0.5 - 0.5 * math.cos(t)  # 0 bunched up, 1 stretched out
    late = 0.5 - 0.5 * math.cos(t - 0.9)
    sway = math.sin(t - 0.5)
    paint_snail(
        c,
        shell=(81 - 4 * late, 80 + 2 * late - 1.2 * math.sin(t), -0.15 * sway),
        head=(lerp(38, 23, reach), lerp(86, 96, reach)),
        near=(lerp(5, 0, late), lerp(-22, -18, late)),
        far=(lerp(-8, -13, late), lerp(-20, -14, late)),
        front=lerp(43, 29, reach),
        tail=lerp(109, 122, late),
        hump=3.5 * (1 - reach),
        mouth='grit' if 4 < f < 8 else 'sulk',
        jolt=(0, 0.5 + 0.5 * math.sin(t - 1.2), 1 + math.sin(t - 1.6)),
        top=(1.5 * math.sin(t - 1.4), 0, -0.1 * math.sin(t - 1.4)),
        ripple=t,
    )
    c.outline()
    return c.image()


def guard(f: int) -> Image.Image:
    c = Canvas()
    if f in (0, 7):
        paint_snail(c, shell=(80, 84, -0.03), head=(40, 92), near=(3, -17), far=(-9, -15), eye='shut' if f == 0 else 'glare', front=42, tail=110, mouth='grit' if f == 0 else 'sulk')
    else:
        ang = -0.2
        drop = (0, 1, 0, 0, 0, 0)[f - 1]
        rock = (0, 0.03, 0, 0.012, -0.012, 0)[f - 1]
        S = At(74, rest(ang + rock) - (2 if f in (1, 6) else 0), ang + rock)
        if f in (1, 6):  # the last of the foot, slipping in (or out)
            c.solid({p: v for p, v in tube([(102, GY - 3, 2.5), (84, GY - 6, 6), (56, GY - 6, 6)]).items() if p[1] < GY}, SKIN, SKIN_EDGE, lift=0.35)
        paint_pile(c, S, ((0, 1, 2), (0, 0, 0), (0, 0, 0), (0, 0, 0.6), (0, 0, 0), (0, 0, 1))[f - 1], (0, 0, 0))
        paint_spiral(c, S)
        paint_door(c, S, (0.12, 0.62, 1, 1, 1, 0.45)[f - 1], (1, 0.8, 1, 0.5, 1, 1)[f - 1], (0, 0, 0, 0, 1, 0)[f - 1])
        if drop:
            puffs(c, [(30, 117, 3), (24, 117, 2), (106, 117, 3), (112, 117, 2)])
    c.outline()
    return c.image()


def raised(tip: Pt, curl: Pt) -> list:
    """The foot with its tail lifted to `tip`."""
    return [(*tip, 2.0), (*curl, 4.2), (104, GY - 8, 7.0), (78, GY - 9, 9.0), (48, GY - 9, 9.5), (33, GY - 11, 9.0), (28, 99, 8.8), (26, 93, 8.5)]


def trick(f: int) -> Image.Image:
    """Lean back, then jerk the shell forward so that the top stone flies off; the tail puts up another."""
    c = Canvas()
    kw = (
        dict(shell=(79, 83, -0.08), head=(28, 91), near=(6, -20), far=(-8, -18), look=(0.3, -0.6)),
        dict(shell=(82, 82, -0.28), head=(35, 91), near=(4, -19), far=(-9, -17), front=37, mouth='grit', top=(1, 0, -0.1)),
        dict(shell=(82, 83, -0.38), head=(36, 94), near=(4, -17), far=(-9, -15), front=38, mouth='grit', top=(2, 0, -0.15)),
        dict(shell=(69, 79, 0.32), head=(25, 95), near=(1, -18), far=(-12, -14), mouth='roar', eye='wide', top=None),
        dict(shell=(67, 80, 0.38), head=(25, 97), near=(1, -17), far=(-12, -13), mouth='roar', top=None),
        dict(shell=(73, 81, 0.14), head=(25, 94), near=(3, -19), far=(-10, -16), top=None, foot=raised((120, 92), (116, 104))),
        dict(shell=(77, 82, 0.0), head=(25, 92), near=(5, -20), far=(-9, -18), top=None, look=(0.6, -0.5), foot=raised((119, 84), (116, 101))),
        dict(shell=(78, 82.5, 0), head=(25, 90), near=(4, -21), far=(-10, -18), jolt=(0, 0, -0.5)),
    )[f]
    tones = STONES[TOP[5]]
    paint_snail(c, **kw)
    if f == 3:
        stone(c, At(32, 30, 0.5), TOP[2], TOP[3], tones)
        streaks(c, [[(42, 23), (54, 17), (70, 15)], [(44, 30), (54, 25), (64, 23)]], 1.3)
    elif f == 4:
        stone(c, At(13, 60, 1.1), TOP[2], TOP[3], tones)
        streaks(c, [[(18, 49), (25, 37), (38, 25)], [(24, 55), (31, 44), (40, 36)]], 1.3)
        chips(c, [(5, 46, 2.0), (4, 74, 2.2)])
        for x, y, big in ((4, 54, True), (4, 66, True), (11, 44, True), (15, 74, False)):
            spark(c, x, y, big=big)
    elif f == 5:
        chips(c, [(6, 84, 3.0), (11, 62, 2.4), (5, 70, 2.2)])
        stone(c, At(117, 84, 0.1), 6.5, 4.5, tones)  # a spare one, balanced on its tail
    elif f == 6:
        chips(c, [(6, 116, 2.6), (14, 114, 2.0)])
        stone(c, At(97, 17, -0.5), TOP[2], TOP[3], tones)
        streaks(c, [[(107, 23), (114, 34), (118, 50)]], 1.2)
    c.outline()
    return c.image()


EXTRAS = {'move': move, 'guard': guard, 'trick': trick}
