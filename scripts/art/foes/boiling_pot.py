"""
Boiling Pot (anger): a round clay cooking pot on three stubby legs with a scowl baked into its side.
Its lid rattles, its rim steams, and the clay glows redder from the bottom up as its temper rises. It
tips itself over and splashes its stew, or (`heavy`) clamps its lid shut for a turn until it bulges and
shakes, then boils over. Its own moves: it rocks from leg to leg, slopping; claps its lid down and sits
with its eyes shut; and pops its lid at the hero like a disc. Painted by paint_foes.py (`boiling-pot`);
AI-drafted, needs human review.

The pot is measured in its own frame (`At`): u from its middle (left is -u), h up from its bottom. Two
numbers carry the temper: `heat` (0 plain clay, 1 glowing all over) and `bulge` (how far the sides swell).

The heavy attack is a `blast`, whose flying ball the game draws. In native pixels from the feet, the ball
leaves the pot at (-56, -54), and the charged pot stands 94 tall, lid and knob included.
"""

from __future__ import annotations

import math

from PIL import Image

from foe_engine import GY, Canvas, Surf, ball, disc, fine, flash, hexc, polyline, ramp, tube, union
from paint_foes import FRAMES, spark

CLAY = ramp('57231a', '863822', 'b2552f', 'd37a47', 'eda86e')
WARM = ramp('6e1a14', '9e2a1c', 'd04426', 'ee6c34', 'ffab62')
HOT = ramp('96180f', 'd02a18', 'f6512a', 'ff8c3c', 'ffd478')
SOOT = ramp('2e1a1a', '40241f', '5a3226', '744330', '8a5638')
EDGE = hexc('2a100f')
CREAM = hexc('f2d9a6')
CREAM_DARK = hexc('c79a68')
EYE = ramp('fff4d8', 'e0b98a', '1c0e10')
TOOTH = hexc('f6e6c0')
MAW = ramp('2c0a0c', '6a1712')
STEW = ramp('c9540a', 'f78a12', 'ffb52c', 'ffe27a')
STEW_EDGE = hexc('7a2a08')
INSIDE = hexc('3a1612')
PEA = hexc('7fae3a')
STEAM = ramp('a79fb6', 'd6d0de', 'f3f0f6', 'ffffff')
STEAM_EDGE = hexc('77708c')

Pt = tuple[float, float]

SIZE = 1.06
TALL = 52.0  # from the pot's bottom to its rim
LIP = 23.5  # the rim's radius
STAND = 10.0  # how high the legs hold the bottom off the ground
# The outline of one side: (height, radius).
SIDE = ((0, 9), (3, 17), (8, 25), (15, 31), (22, 33), (29, 32), (36, 27.5), (42, 21.5), (46, 20), (49, 21.5), (52, LIP))


class At:
    """A place to hang parts: an origin, a turn (positive tips to the left) and a stretch each way."""

    def __init__(self, x: float, y: float, ang: float = 0.0, kx: float = 1.0, ky: float = 1.0) -> None:
        self.x, self.y, self.ang, self.kx, self.ky = x, y, ang, kx, ky
        self.c, self.s = math.cos(ang), math.sin(ang)

    def __call__(self, u: float, h: float) -> Pt:
        u, v = u * self.kx, -h * self.ky
        return (self.x + u * self.c + v * self.s, self.y - u * self.s + v * self.c)

    def back(self, x: float, y: float) -> Pt:
        dx, dy = x - self.x, y - self.y
        return ((dx * self.c - dy * self.s) / self.kx, -(dx * self.s + dy * self.c) / self.ky)

    def box(self, u0: float, u1: float, h0: float, h1: float):
        """Every pixel of the cell that may fall in this part of the frame, with its place there."""
        qs = [self(u, h) for u in (u0, u1) for h in (h0, h1)]
        for y in range(int(min(q[1] for q in qs)) - 1, int(max(q[1] for q in qs)) + 2):
            for x in range(int(min(q[0] for q in qs)) - 1, int(max(q[0] for q in qs)) + 2):
                u, h = self.back(x + 0.5, y + 0.5)
                if u0 <= u <= u1 and h0 <= h <= h1:
                    yield (x, y), u, h

    def normal(self, nu: float, nh: float) -> Pt:
        return (nu * self.c - nh * self.s, -nu * self.s - nh * self.c)


def ring(at: At, h: float, ru: float, rh: float, u0: float = 0.0):
    """A flat ellipse in the pot's frame (the rim, the mouth, the lid's edge)."""
    return fine(p for p, u, q in at.box(u0 - ru, u0 + ru, h - rh, h + rh) if ((u - u0) / ru) ** 2 + ((q - h) / rh) ** 2 <= 1)


def radius(h: float, bulge: float) -> float:
    for (h0, r0), (h1, r1) in zip(SIDE, SIDE[1:]):
        if h <= h1:
            t = (h - h0) / (h1 - h0)
            r = r0 + (r1 - r0) * t
            return r + bulge * 8 * math.sin(math.pi * min(1.0, max(0.0, h / 46)))
    return LIP


def clay_at(heat: float, h: float, side: float) -> list:
    """Which clay shows at a height: the glow climbs from the bottom, in bands that bend round the pot."""
    g = heat * 1.75 - (h + 6 * side) / 58 + 0.1
    if heat > 0.05 and g > 0.62:
        return HOT
    if heat > 0.05 and g > 0.12:
        return WARM
    return SOOT if h + 5 * side < 10 else CLAY


def paint_side(c: Canvas, at: At, bulge: float, heat: float, face: dict) -> None:
    """The round side of the pot with its painted band and its face."""
    surf: Surf = {}
    place: dict = {}
    for p, u, h in at.box(-44, 44, 0, TALL):
        r = radius(h, bulge)
        if abs(u) > r:
            continue
        q = u / r
        nz = math.sqrt(max(0.0, 1 - q * q))
        slope = (radius(min(TALL, h + 1.5), bulge) - radius(max(0, h - 1.5), bulge)) / 3
        nh = max(-1.6, min(1.6, -slope)) * (0.55 + 0.45 * nz)
        ln = math.sqrt(q * q + nh * nh + nz * nz) or 1
        nx, ny = at.normal(q / ln, nh / ln)
        surf[p] = (nz, nx, ny, nz / ln, 0.0, 0.0)
        place[p] = (u, h, q, nz)

    mode, look, gape, slant = face['mode'], face['look'], face['gape'], face['slant']

    def pick(x: int, y: int, tone: int, _s: float, _u: float):
        u, h, q, nz = place[(x, y)]
        tones = clay_at(heat, h, nz)
        bent = h + 3.5 * nz  # rows curve round the pot
        # The band painted round its shoulder: two dark lines and a zigzag.
        if 39.3 < bent < 47.5:
            w = math.asin(max(-1.0, min(1.0, q))) / math.pi * 15
            z = abs((w % 1.0) - 0.5) * 2
            if bent < 40.4 or bent > 46.3:
                return tones[0]
            if abs(bent - 41.9 - 2.8 * z) < 0.95:
                return CREAM if tone > 1 else CREAM_DARK
            return tones[max(0, tone - 1)]
        # Eyes.
        for i, (eu, eh, rx, ry) in enumerate(((-17.5, 29.0, 5.8, 6.0), (3.0, 29.0, 7.2, 6.6))):
            big = {'wide': 1.14, 'tired': 0.94}.get(mode, 1.0)
            a, b = (u - eu) / (rx * big), (h - eh) / (ry * big)
            if mode == 'shut' or (mode == 'peek' and i == 1):
                # Screwed shut: a lid bending down.
                arc = -1.6 + 2.6 * a * a
                if abs(a) < 1 and abs((h - eh) - arc) < 1.05:
                    return EDGE
                continue
            if mode == 'wince':
                # > <
                t = (a + 1) / 2 if i == 1 else (1 - a) / 2
                if 0 <= t <= 1 and abs(abs(h - eh) - 4.4 * t) < 1.1:
                    return EDGE
                continue
            d = a * a + b * b
            if d < 1:
                # The heavy lid, level or sloping down to the nose.
                inner = a if i == 0 else -a
                lid = {'mad': 0.5, 'wide': 1.2, 'tired': 0.0, 'peek': -0.1}[mode] - (0.3 * inner if mode == 'mad' else 0)
                if b > lid:
                    return EDGE if b < lid + 0.22 else tones[max(0, tone - 1)]
                pu, ph = u - eu - look[0] * 2.4, h - eh - look[1] * 2.0
                pr = 2.1 if mode == 'wide' else 2.7
                if pu * pu + ph * ph < pr * pr:
                    return EYE[0] if (pu + 0.9) ** 2 + (ph - 1.0) ** 2 < 0.6 else EYE[2]
                return EYE[1] if b > lid - 0.35 or b > 0.55 else EYE[0]
            if ((u - eu) / (rx * big + 1.2)) ** 2 + ((h - eh) / (ry * big + 1.2)) ** 2 < 1:
                return EDGE
        # The mouth: a crack turned down at the ends; it tears open on a roar and the stew glows inside.
        mu, half = -7.5, face['wide']
        a = (u - mu) / half
        if abs(a) < 1:
            top = 19.0 - face['frown'] * 4.4 * a * a + 1.5 * gape
            low = top - 1.9 - gape * 10 * math.sqrt(1 - a * a)
            if low < h < top:
                if gape < 0.15 or h > top - 0.9 or h < low + 0.9:
                    return EDGE
                if face['clench']:
                    if abs(h - (top + low) / 2) < 0.6 or (u - mu + 30) % 5.2 < 1.0:
                        return EDGE
                    return TOOTH if h > (top + low) / 2 else CREAM_DARK
                if h > top - 3.4 and abs((u - mu + 30) % 7.4 - 3.7) < 2.5 and abs(a) < 0.8:
                    return TOOTH
                lit = (h - low) / (top - low)
                return STEW[2] if lit < 0.25 else STEW[0] if lit < 0.5 else MAW[1] if lit < 0.72 else MAW[0]
            if low - 1.5 < h <= low:
                return tones[min(4, tone + 1)]
        return tones[tone]

    c.solid(surf, CLAY, EDGE, pick=pick, lift=0.04)

    # Brows: two thick coils of clay pressed on over the eyes.
    for i, (eu, half) in enumerate(((-17.5, 7.6), (3.0, 9.0))):
        inner = 1 if i == 0 else -1
        lift = face['brow'][i]
        pts = [at(eu - inner * half, 36.2 + lift + slant * 3.4), at(eu, 35.6 + lift + slant * 0.6), at(eu + inner * half * 0.95, 35.6 + lift - slant * 3.6)]
        r = (2.5, 3.0)[i]
        tones = clay_at(heat, 34, 0.9)
        c.solid(tube([(x, y, r * (0.8, 1.05, 1.0)[j]) for j, (x, y) in enumerate(pts)]), [tones[0], tones[0], tones[1], tones[2], tones[3]], EDGE, lift=0.1)


def paint_handle(c: Canvas, at: At, side: int, bulge: float, heat: float) -> None:
    """A loop of clay at the shoulder."""
    r = radius(33, bulge)
    pts = [at(side * (r - 5), 38), at(side * (r + 4), 40), at(side * (r + 9), 33.5), at(side * (r + 5), 26), at(side * (r - 2), 25)]
    c.solid(tube([(x, y, 2.9) for x, y in pts]), clay_at(heat, 32, 0.0), EDGE)


def paint_mouth(c: Canvas, at: At, heat: float, open_: float, full: float, boil: float, t: float) -> None:
    """The rim and, inside it, the stew. `open_` is how round the mouth looks (seen from above), `boil` heaps it up."""
    tones = clay_at(heat, TALL, 0.5)
    top = ring(at, TALL, LIP + 0.5, open_)
    c.put(fine(ring(at, TALL - 2.6, LIP + 0.5, open_) | top), tones[2], EDGE)
    c.put(top, tones[3], EDGE)
    c.put(fine(p for p in top if at.back(p[0] + 0.5, p[1] + 0.5)[0] < -LIP * 0.45), tones[4], EDGE)
    hole = ring(at, TALL, LIP - 3.0, open_ - 1.7)
    c.put(hole, INSIDE, EDGE)
    level = TALL - open_ * (1 - full) * 1.4
    soup = fine(p for p in ring(at, level, LIP - 3.0, open_ - 1.7) if p in hole)
    c.put(soup, STEW[1], STEW_EDGE)
    c.put(fine(p for p in ring(at, level - 0.8, LIP - 6.5, open_ - 3.2, -2) if p in soup), STEW[2], STEW_EDGE)
    if boil > 0:
        for i, (u, r) in enumerate(((-12, 5.0), (11, 5.4), (-1, 6.8), (-16, 3.4), (16, 3.2), (5, 4.6))):
            k = boil * (0.8 + 0.28 * math.sin((t + i * 0.37) * math.tau))
            x, y = at(u, TALL + r * 0.45 * k)
            if r * k > 1.2:
                c.solid(ball(x, y, r * k), STEW, STEW_EDGE, bands=(0.15, 0.42, 0.85), seam=STEW[0])


def paint_lid(c: Canvas, at: At, heat: float = 0.0, flat: float = 5.6, under: bool = False) -> None:
    """A shallow clay dome with a knob; `at` is the middle of its edge. `under` shows the hollow side."""
    ru, dome = LIP - 0.8, 10.5
    tones = clay_at(heat, TALL + 8, 0.2)
    knob = at(0, flat + 4.5 if under else dome + 3.4)  # from below, the knob stands out behind the hollow
    c.solid(tube([(*at(0, 1 if under else dome - 2), 2.6), (*knob, 2.8)], smooth=0), tones, EDGE)
    c.solid(ball(*knob, 4.3), tones, EDGE, lift=0.05)
    surf: Surf = {}
    place: dict = {}
    for p, u, h in at.box(-ru, ru, -flat, dome):
        a = u / ru
        b = h / dome if h > 0 else h / flat
        if a * a + b * b > 1:
            continue
        nz = math.sqrt(1 - a * a - b * b)
        nx, ny = at.normal(a * 0.8, 0.35 + b * 0.6)
        surf[p] = (nz, nx, ny, nz * 0.8, 0.0, 0.0)
        place[p] = (a, h)

    def pick(x: int, y: int, tone: int, _s: float, _u: float):
        a, h = place[(x, y)]
        arc = -flat * math.sqrt(max(0.0, 1 - a * a))  # the near edge
        if h < arc + 2.6:
            return tones[min(4, tone + 1)]
        if h < arc + 3.7:
            return tones[0]
        if 7.0 < h - arc * 0.75 < 8.6:
            return CREAM if tone > 1 else CREAM_DARK
        return tones[tone]

    c.solid(surf, tones, EDGE, pick=None if under else pick, lift=0.06)
    if under:
        c.put(ring(at, 0, ru, flat), tones[3], EDGE)
        c.put(ring(at, 0, ru - 2.4, flat - 1.8), INSIDE, EDGE)
        c.put(ring(at, -1.6, ru - 6, max(1.0, flat - 4)), SOOT[2], EDGE)


def paint_leg(c: Canvas, at: At, hip: Pt, foot: Pt, turn: float, heat: float, far: bool) -> None:
    """A stubby leg that widens to a round clay foot."""
    x, y = at(*hip)
    fx, fy = foot
    tones = clay_at(heat * 0.9, 12 if heat < 0.1 else 2, 1.0)
    if far:
        tones = [tones[0], tones[0], tones[1], tones[2], tones[3]]
    c.solid(tube([(x, y, 6.6), ((x + fx) / 2, (y + fy - 4) / 2, 5.2), (fx, fy - 4, 5.4)], smooth=3), tones, EDGE)
    f = At(fx, fy, turn)
    toe: Surf = {}
    for p, u, h in f.box(-9, 7, 0, 7.5):
        a, b = (u + 1) / 8, h / 7.5
        if a * a + b * b <= 1:
            nx, ny = f.normal(a, b)
            toe[p] = (1.0, nx, ny, math.sqrt(1 - a * a - b * b), 0.0, 0.0)
    c.solid(toe, tones, EDGE, lift=0.04)


def puff(c: Canvas, x: float, y: float, r: float) -> None:
    if r > 1.0:
        c.solid(ball(x, y, r), STEAM, STEAM_EDGE, bands=(0.1, 0.35, 0.72), seam=False)


def cloudlet(c: Canvas, x: float, y: float, r: float, side: float = 1.0) -> None:
    """A little curl of steam: three puffs leaning to one side."""
    puff(c, x - side * r * 0.75, y + r * 0.55, r * 0.72)
    puff(c, x + side * r * 0.8, y + r * 0.1, r * 0.8)
    puff(c, x, y - r * 0.25, r)


def steam(c: Canvas, at: At, t: float, n: int = 3, size: float = 4.6, rise: float = 21.0, spread: float = 20.0) -> None:
    """Steam leaking from the rim and floating straight up; `t` (0..1) loops."""
    for i in range(n):
        k = (t + i / n) % 1.0
        u = spread * (-1, 1, -0.9, 0.9)[i % 4]
        x, y = at(u, TALL + 2)
        cloudlet(c, x + math.copysign(7 * k + 4, u) + 1.5 * math.sin(k * 6 + i), y - 2 - rise * k, size * math.sin(math.pi * min(1, 0.2 + k * 0.78)), math.copysign(1, u))


def jet(c: Canvas, x: float, y: float, dx: float, dy: float, size: float = 4.0) -> None:
    """Steam hissing out under pressure: one billowing plume that widens along (dx, dy)."""
    far = math.hypot(dx, dy) or 1
    px, py = -dy / far, dx / far
    parts = [ball(x, y, size * 0.4)]
    k, i = 0.0, 0
    while k < 1:
        radius_ = size * (0.45 + 0.75 * k)
        k = min(1.0, k + radius_ * 0.8 / far)
        w = (0.35, -0.4)[i % 2] * radius_
        parts.append(ball(x + dx * k + px * w, y + dy * k + py * w, radius_))
        i += 1
    c.solid(union(*parts), STEAM, STEAM_EDGE, bands=(0.1, 0.35, 0.72), seam=False)


def drop(c: Canvas, x: float, y: float, r: float = 2.2, tail: Pt = (0, 0)) -> None:
    surf = tube([(x, y, r), (x + tail[0], y + tail[1], 0.8)], smooth=0) if tail != (0, 0) else ball(x, y, r)
    c.solid(surf, STEW, STEW_EDGE, bands=(0.1, 0.35, 0.8), seam=False)


def stew(c: Canvas, pts: list, smooth: int = 6) -> None:
    """A thick string of stew through (x, y, radius) points."""
    c.solid(tube(pts, smooth=smooth), STEW, STEW_EDGE, bands=(0.06, 0.3, 0.84), seam=STEW[0])


def puddle(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    surf = {p: v for p, v in ball(cx, cy, rx, ry).items() if p[1] < GY + 2}
    c.solid(surf, STEW, STEW_EDGE, bands=(0.05, 0.25, 0.8), seam=False)


def peas(c: Canvas, spots: list) -> None:
    for x, y in spots:
        c.put(disc(x, y, 1.9), PEA, STEW_EDGE)


# Where the three legs leave the pot and where their feet stand, from the pot's middle: left, right, middle.
HIPS = ((-19, 9), (20, 9), (5, 3))
FEET = ((-22, -2.0), (24, -2.0), (4, 0.5))


def paint_pot(
    c: Canvas,
    x: float = 67.0,
    lift: float = 0.0,
    ang: float = 0.0,
    sx: float = 1.0,
    sy: float = 1.0,
    dx: float = 0.0,
    heat: float = 0.0,
    bulge: float = 0.0,
    eye: str = 'mad',
    look: Pt = (-0.9, -0.3),
    gape: float = 0.0,
    frown: float = 1.0,
    wide: float = 12.0,
    slant: float = 1.0,
    brow: Pt = (0.0, 0.0),
    clench: bool = False,
    lid: tuple[float, float, float] | None = (0.0, 0.0, 0.0),
    open_: float = 6.2,
    full: float = 0.9,
    boil: float = 0.0,
    t: float = 0.0,
    feet: tuple[float, float, float] = (0.0, 0.0, 0.0),
    kick: tuple[float, float, float] = (0.0, 0.0, 0.0),
    sit: float = 0.0,
) -> At:
    """
    The whole pot standing at `x`. `dx` and `lift` move the pot over its feet and `ang` tips it; `feet`
    lifts each foot (left, right, middle) and `kick` (0..1) lets a leg swing with the pot instead. `sit`
    lowers the pot onto the ground between its legs. `lid` is (slide, lift, turn) from its seat, or None.
    """
    at = At(x + dx, GY - STAND * (1 - sit) * sy - lift, ang, SIZE * sx, SIZE * sy)

    def leg(i: int) -> None:
        fu, fv = FEET[i]
        gx, gy = x + fu * SIZE + (math.copysign(5 * sit, fu) if fu else 0), GY + fv - feet[i]
        rx, ry = at(fu * 1.02, -STAND + 1.5)
        k = kick[i]
        paint_leg(c, at, HIPS[i], (gx + (rx - gx) * k, gy + (ry - gy) * k), ang * k, heat, i < 2)

    leg(0)
    leg(1)
    paint_handle(c, at, -1, bulge, heat)
    paint_handle(c, at, 1, bulge, heat)
    paint_side(c, at, bulge, heat, dict(mode=eye, look=look, gape=gape, frown=frown, wide=wide, slant=slant, brow=brow, clench=clench))
    if sit <= 0.5:  # sitting, it is folded away underneath
        leg(2)
    paint_mouth(c, at, heat, open_, full, boil, t)
    if lid is not None:
        u, h, turn = lid
        paint_lid(c, At(*at(u, TALL + 0.6 + h), ang + turn, SIZE * sx, SIZE * sy), heat)
    return at


def fling(c: Canvas, x: float, y: float, ang: float, heat: float = 0.0, flat: float = 5.6, under: bool = False) -> None:
    """The lid on its own in the air. Outline the pot first, so that the two stay clear of each other."""
    paint_lid(c, At(x, y, ang, SIZE, SIZE), heat, flat, under)


def finish(c: Canvas, big: bool = False, white: bool = False) -> Image.Image:
    c.outline()
    im = c.image(208, 40, 64) if big else c.image()
    return flash(im, 0.55) if white else im


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        # Simmering: the pot swells a little, the lid is knocked up twice a loop, left side then right.
        a = math.sin(f / n * math.tau)
        up, turn = ((0, 0), (2.2, -0.07), (4.2, -0.13), (1.6, -0.05), (0, 0), (2.2, 0.07), (4.2, 0.13), (1.6, 0.05))[f]
        steam(c, At(67, GY - STAND, 0, SIZE, SIZE), f / n)
        paint_pot(c, sx=1 + 0.018 * a, sy=1 - 0.022 * a, heat=0.19 + 0.05 * math.sin(f / n * math.tau + 1), lid=(0, up, turn), t=f / n, boil=0.5 if up > 2 else 0,
                  brow=(0.5 * a, -0.5 * a))
    elif state == 'attack':
        poses = (
            dict(x=69, sx=1.07, sy=0.88, heat=0.22, eye='shut', clench=True, gape=0.35),
            dict(x=71, ang=-0.2, dx=2, heat=0.36, sy=1.03, look=(-1, 0), clench=True, gape=0.4, lid=(0, 4, -0.1), feet=(2, 0, 0), boil=0.7),
            dict(x=70, ang=-0.36, dx=2, lift=1, heat=0.5, sy=1.06, look=(-1, 0), gape=0.5, lid=(2, 7, -0.16), feet=(9, 0, 4), boil=1.0),
            dict(x=77, ang=0.42, dx=-3, lift=3, heat=0.56, sy=1.05, eye='wide', look=(-1, -0.4), gape=0.85, lid=None, feet=(0, 0, 2), kick=(0, 1, 0), boil=1.2, open_=7),
            dict(x=86, ang=0.92, dx=-2, lift=11, heat=0.5, eye='wide', look=(-1, -0.2), gape=1.1, lid=None, kick=(0, 1, 1), open_=8, full=1.0),
            dict(x=84, ang=0.68, dx=-2, lift=6, heat=0.36, look=(-0.9, -0.6), gape=0.55, lid=None, kick=(0, 1, 0.8), open_=7.6, full=0.6),
            dict(x=75, ang=0.16, dx=-1, heat=0.22, sx=1.04, sy=0.93, lid=None, full=0.5, feet=(0, 3, 0)),
            dict(x=69, heat=0.16, sx=1.05, sy=0.92, eye='shut', lid=(0, 0, 0.03)),
        )
        at = paint_pot(c, t=f * 0.3, **poses[f])
        if f == 2:
            steam(c, at, 0.3, n=1)
        elif f == 3:
            x, y = at(-LIP, TALL)
            stew(c, [(*at(-6, TALL + 1), 6), (x + 2, y - 4, 7), (x - 7, y + 3, 5), (x - 11, y + 11, 3.2)])
            drop(c, x - 17, y - 3, 2.4, (5, -2))
            c.outline()
            fling(c, 77, 22, -0.45)
        elif f == 4:
            # The hit: a gush of stew out of the mouth, splashing up off the ground to the left.
            x, y = at(0, TALL)
            for ox, oy, k in ((9, 8, 0.75), (-3, -3, 0.9), (2, 4, 1.0)):
                stew(c, [(x + 2 + ox * 0.3, y + oy, 8 * k), (x - 9 + ox * 0.5, y + 1 + oy, 9 * k), (x - 17 + ox * 0.8, y + 14 + oy, 8 * k), (x - 21 + ox, y + 30, 7 * k), (x - 22 + ox, GY - 8, 7 * k)])
            for px, h, r in ((7, 19, 2.4), (14, 27, 3.0), (26, 15, 2.6), (39, 20, 2.8), (47, 11, 2.0)):
                lean = (px - 25) * 0.3
                stew(c, [(px - lean, GY - 3, 4.6), (px - lean * 0.3, GY - h * 0.55, 2.2), (px, GY - h, r)], 4)
            puddle(c, 28, GY - 3, 25, 4.6)
            peas(c, [(17, GY - 7), (24, GY - 30), (35, GY - 46), (36, GY - 5)])
            drop(c, 5, 82, 2.6, (4, 4))
            drop(c, 12, 68, 2.2, (4, 3))
            drop(c, 24, 48, 2.4, (5, 1))
            c.outline()
            fling(c, 92, 21, 0.5)
        elif f == 5:
            x, y = at(-8, TALL)
            stew(c, [(x + 4, y - 2, 5), (x - 3, y + 4, 4.5), (x - 4, y + 16, 2.8), (x - 4, y + 24, 2.2)])
            puddle(c, 28, GY - 2.5, 23, 3.6)
            peas(c, [(20, GY - 4), (37, GY - 4)])
            cloudlet(c, 15, GY - 15, 3.8, -1)
            cloudlet(c, 9, GY - 28, 2.8)
            c.outline()
            fling(c, 88, 22, 0.15)
        elif f == 6:
            puddle(c, 25, GY - 1.5, 12, 2)
            c.outline()
            fling(c, 72, 46, -0.12)
    elif state == 'hurt':
        at = paint_pot(c, **(
            dict(x=73, ang=-0.26, dx=3, heat=0.2, sx=0.95, sy=1.05, eye='wince', gape=0.7, slant=1.1, lid=(4, 9, -0.35), feet=(6, 0, 2), boil=0.9),
            dict(x=71, ang=-0.16, dx=3, heat=0.16, sx=1.05, sy=0.93, eye='wince', gape=0.5, lid=(3, 4, -0.2), feet=(3, 0, 0), boil=0.6),
            dict(x=71, ang=-0.07, dx=1, heat=0.08, sx=1.05, sy=0.92, eye='wince', clench=True, gape=0.3, slant=0.9, lid=(1, 0, 0.0)),
            dict(x=68, heat=0.14, eye='peek', lid=(0, 0, 0.05), brow=(0, -1)),
        )[f])
        x, y = at(-LIP, TALL)
        if f == 0:
            drop(c, x - 7, y - 7, 2.6, (5, 3))
            drop(c, x - 1, y - 15, 2.0, (3, 4))
        if f == 1:
            drop(c, x - 15, y + 4, 2.4, (3, -4))
    return finish(c, white=state == 'hurt' and f == 0)


CLAMPED = dict(x=66, heat=0.95, bulge=0.75, sx=1.06, sy=1.1, clench=True, gape=0.7, wide=14, slant=1.15, lid=(0, -1.5, 0))


def heavy(state: str, f: int) -> Image.Image:
    """The second attack: lid clamped shut for a turn, bulging and shaking, then it boils over to the left."""
    c = Canvas()
    if state == 'charge':
        if f < 4:
            # The lid jumps; it is clapped down; the heat climbs; it swells with everything it holds in.
            if f == 0:
                steam(c, At(67, GY - STAND, 0, SIZE, SIZE), 0.35)
            at = paint_pot(c, **(
                dict(x=67, sx=0.97, sy=1.05, heat=0.28, eye='wide', look=(-0.3, 0.9), lid=(0, 9, 0.08), boil=1.0, gape=0.2),
                dict(x=67, sx=1.13, sy=0.82, heat=0.42, eye='shut', clench=True, gape=0.35, lid=(0, -1.5, 0)),
                dict(x=66, sx=1.06, sy=0.95, heat=0.62, bulge=0.3, clench=True, gape=0.55, wide=13, slant=1.1, lid=(0, -1.5, 0)),
                dict(x=66, sx=1.05, sy=1.06, heat=0.82, bulge=0.6, clench=True, gape=0.7, wide=14, slant=1.15, lid=(0, -1.0, 0)),
            )[f])
            if f == 1:
                for s in (-1, 1):
                    x, y = at(s * LIP, TALL)
                    jet(c, x + s * 3, y, s * 17, -4, 3.4)
        else:
            # Ready to burst: shaking from side to side, steam whistling out from under the lid by turns.
            i = f - 4
            a = (0, 1, 0, -1)[i]
            pose = {**CLAMPED, 'sx': 1.06 + 0.025 * a, 'sy': 1.1 - 0.02 * a, 'bulge': 0.75 + 0.15 * a, 'lid': (0, (-1.5, 0.6, -1.5, 0.6)[i], (0, 0.045, 0, -0.045)[i])}
            at = paint_pot(c, dx=(-1.5, 1.5, -1.5, 1.5)[i], ang=(0.025, 0, -0.025, 0)[i], brow=((0, 0), (0.6, -0.6), (0, 0), (-0.6, 0.6))[i], **pose)
            s = (-1, -1, 1, 1)[i]
            x, y = at(s * LIP, TALL + 1)
            jet(c, x + s * 3, y, s * (13, 21)[i % 2], -(4, 9)[i % 2], (3.0, 4.2)[i % 2])
    elif state == 'heavy':
        boiling = dict(x=80, eye='shut', wide=12, lid=None, kick=(0, 1, 0.9))
        at = paint_pot(c, **(
            dict(x=67, sx=1.2, sy=0.78, heat=1.0, bulge=0.8, eye='shut', clench=True, gape=0.7, wide=14, slant=1.1, lid=(0, -1.5, 0)),
            dict(x=72, ang=-0.3, dx=5, sx=0.98, sy=1.16, heat=1.0, bulge=0.8, eye='wide', look=(-1, 0), gape=0.7, clench=True, wide=13, slant=1.1, lid=(1, 4, -0.08), boil=0.9, feet=(7, 0, 2)),
            dict(boiling, ang=0.98, dx=-4, lift=13, heat=1.0, bulge=0.5, sx=1.02, sy=1.05, gape=1.25, open_=10, boil=1.35, t=0.0),
            dict(boiling, ang=0.94, dx=-3, lift=14, heat=0.95, bulge=0.3, sx=1.06, sy=1.01, gape=1.4, open_=10.6, boil=1.5, t=0.33),
            dict(boiling, ang=1.01, dx=-4, lift=13, heat=1.0, bulge=0.4, sy=1.03, gape=1.3, open_=10, boil=1.4, t=0.67),
            dict(x=75, ang=0.5, dx=-3, lift=3, heat=0.5, sy=0.98, eye='tired', look=(-0.8, -0.5), gape=0.55, slant=0.3, lid=None, kick=(0, 0.8, 0.3), open_=7.5, full=0.55),
            dict(x=68, sx=1.14, sy=0.78, heat=0.0, eye='tired', look=(-0.3, -0.9), gape=0.45, wide=8, slant=-0.5, frown=0.5, lid=(1, 1.0, 0.1)),
            dict(x=67, sx=1.05, sy=0.91, heat=0.03, eye='tired', look=(-0.6, -0.6), slant=0.1, lid=(0, 0, 0.04)),
        )[f])
        if f == 0:
            for s in (-1, 1):
                x, y = at(s * LIP, TALL)
                jet(c, x + s * 3, y, s * 20, -3, 4)
        elif f in (2, 3, 4):
            # Stew heaped over the lip, strings of it thrown forward, and the lid blown sky high.
            i = f - 2
            x, y = at(0, TALL)
            low = at(-LIP, TALL - 2)
            # One heap of froth, as wide as the mouth and humped with bubbles, darker where it leaves the pot.
            humps = [(u, (1 - (u / 24) ** 2) * (10, 13, 11)[i] + 2.2 * math.sin(k * 2.4 + i * 2.1), 6.4 + 1.6 * math.sin(k * 1.7 + i * 2.1)) for k, u in enumerate((-15, -7, 1, 9, 16))]
            heap = union(*(tube([(*at(u * 0.9, TALL - 2), 6), (*at(u, TALL + h), rr)], smooth=0) for u, h, rr in humps))
            deep = {p for p in heap if at.back(p[0] + 0.5, p[1] + 0.5)[1] < TALL + 3.5}
            c.solid(heap, STEW, STEW_EDGE, bands=(0.1, 0.52, 0.93), seam=STEW[0], pick=lambda px, py, tone, _s, _u: STEW[max(0, tone - 1)] if (px, py) in deep else None)
            for k, (u, h) in enumerate(((-9, 10), (6, 13), (13, 5), (-2, 6))):
                bx, by = at(u, TALL + h)
                rr = (2.0, 3.2, 1.2)[(i + k) % 3]
                c.put(disc(bx, by, rr), STEW[3], STEW_EDGE)
                c.put(disc(bx + 0.7, by + 0.7, rr - 0.9), STEW[2], STEW_EDGE) if rr > 1.5 else None
            peas(c, [at((-7, 3, 12)[i], TALL + 8)])
            stew(c, [(low[0] + 2, low[1] - 5, 5), (low[0] - 1, low[1] + 3, 4.6), (low[0] - 1 - i, low[1] + (11, 15, 8)[i], 3.2)])
            mid = at(-11, TALL + 8)
            stew(c, [(mid[0], mid[1], 4), (mid[0] - 3, mid[1] + 8, 3.4), (mid[0] - 3, mid[1] + (14, 19, 23)[i], 2.4)])
            for k, (a, d, r) in enumerate(((-0.62, 19, 2.8), (-0.2, 27, 2.2), (0.3, 21, 2.6), (0.72, 28, 2.0))):
                d += (0, 7, 3)[(i + k) % 3]
                drop(c, x - 17 - math.cos(a) * d, y - 11 + math.sin(a + 0.5) * d, r, (math.cos(a) * 6, -math.sin(a) * 6))
            hi = at(LIP, TALL)
            jet(c, hi[0] + 4, hi[1] - 5, 9, -19, (4.4, 5.2, 4.8)[i])
            c.outline()
            fling(c, 79 + i, (-24, -36, -29)[i], (0.3, -0.25, -0.75)[i], heat=0.3)
        elif f == 5:
            x, y = at(-10, TALL)
            stew(c, [(x + 4, y - 1, 4.4), (x - 2, y + 4, 4), (x - 3, y + 14, 2.4)])
            cloudlet(c, x + 5, y - 14, 4.4)
            c.outline()
            fling(c, 79, 16, 0.2)
        elif f == 6:
            x, y = at(LIP * 0.4, TALL + 14)
            cloudlet(c, x + 19, y - 1, 4.6)
            cloudlet(c, x + 23, y - 13, 3)
    else:
        # Struck while shut: knocked back, the lid lifts and lets half of it hiss out; it claps down and glows again.
        at = paint_pot(c, **(
            dict(x=74, ang=-0.28, dx=4, heat=0.85, bulge=0.5, sx=0.98, sy=1.08, eye='wince', gape=0.8, lid=(3, 7, -0.25), boil=0.8, feet=(7, 0, 2)),
            dict(x=76, ang=-0.2, dx=4, heat=0.68, bulge=0.25, sx=1.05, sy=0.97, eye='wince', gape=0.6, lid=(3, 5, -0.2), boil=0.6, feet=(4, 0, 0)),
            dict(x=74, ang=-0.1, dx=2, heat=0.52, bulge=0.1, sx=1.07, sy=0.92, eye='wince', clench=True, gape=0.35, lid=(1, 3, -0.1), boil=0.4),
            dict(x=71, heat=0.46, eye='wide', look=(-0.3, 0.9), lid=(0, 7, 0.06), boil=0.7, gape=0.2),
            dict(x=69, heat=0.55, sx=1.14, sy=0.82, bulge=0.15, eye='shut', clench=True, gape=0.4, lid=(0, -1.5, 0)),
            dict(x=67, heat=0.7, sx=1.06, sy=0.97, bulge=0.4, clench=True, gape=0.55, wide=13, slant=1.1, lid=(0, -1.5, 0)),
            dict(x=66, heat=0.86, sx=1.05, sy=1.07, bulge=0.65, clench=True, gape=0.7, wide=14, slant=1.15, lid=(0, -1.0, 0)),
            CLAMPED,
        )[f])
        if f < 3:
            x, y = at(-LIP, TALL + 2)
            jet(c, x - 4, y, -(36, 28, 17)[f], -(13, 11, 9)[f], (5.4, 4.8, 3.6)[f])
        elif f == 4:
            for s in (-1, 1):
                x, y = at(s * LIP, TALL)
                jet(c, x + s * 3, y, s * 15, -4, 3.2)
    return finish(c, big=True, white=state == 'hurt' and f == 0)


def move(f: int) -> Image.Image:
    """Rocking along: down on the left leg, over, down on the right, the lid and the stew always a beat behind."""
    c = Canvas()
    side = 1 if f < 4 else -1  # which leg it comes down on: 1 left, -1 right
    i = f % 4
    lean = (0.15, 0.19, 0.12, -0.03)[i] * side
    sq = (0.9, 0.95, 1.04, 1.05)[i]
    off = (4.0, 9.0, 11.0, 8.0)[i]  # the free leg
    own = (0.0, 0.0, 1.0, 5.0)[i]  # the one it stands on
    left, right = (own, off) if side > 0 else (off, own)
    at = paint_pot(c, x=66, dx=-(4, 5, 3, 0)[i] * side, ang=lean, lift=(0, 0, 3, 7)[i], sx=1 + (1 - sq) * 0.7, sy=sq, heat=0.2, feet=(left, right, (3, 7, 8, 6)[i]),
                   lid=((-2, -1, 1, 2)[i] * side, (0.5, 3, 5, 3.5)[i], (0.02, -0.1, -0.15, -0.06)[i] * side), boil=(0.5, 0.8, 1.0, 0.7)[i], t=f / 8, kick=(0.25, 0.25, 0.0),
                   clench=True, gape=0.25)
    # Stew slops over the low side as it lands, and falls.
    x, y = at(-side * LIP, TALL)
    if i == 0:
        stew(c, [(x + side * 2, y - 2, 3.4), (x - side * 3, y + 2, 3.0), (x - side * 4, y + 7, 1.8)])
        cloudlet(c, 66 - side * 39, GY - 3, 3.4, -side)
    elif i == 1:
        stew(c, [(x + side * 2, y - 1, 3.0), (x - side * 3, y + 4, 2.6), (x - side * 4, y + 12, 2.0)])
        drop(c, x - side * 11, y + 3, 1.9, (side * 2, -3))
    elif i == 2:
        drop(c, x - side * 9, y + 27, 2.3, (0, -5))
        drop(c, x - side * 15, y + 18, 1.7, (side * 1, -4))
    else:
        drop(c, 19 if side > 0 else 113, GY - 5, 1.8, (0, -4))
    return finish(c)


def guard(f: int) -> Image.Image:
    """The lid is clapped down and the pot drops between its legs, eyes shut, letting nothing in or out."""
    c = Canvas()
    shut = dict(heat=0.08, eye='shut', lid=(0, -2.5, 0), sit=1.0, clench=True, gape=0.25)
    at = paint_pot(c, x=67, t=f / 8, **(
        dict(sx=0.98, sy=1.05, heat=0.16, eye='wide', look=(-0.6, 0.8), lid=(0, 8, -0.06), boil=0.6),
        dict(sx=1.06, sy=0.9, heat=0.16, eye='shut', lid=(0, -1, 0), sit=0.5, clench=True, gape=0.25),
        dict(shut, sx=1.17, sy=0.76),
        dict(shut, sx=1.1, sy=0.84),
        dict(shut, sx=1.115, sy=0.825, brow=(-0.7, -0.7)),
        dict(shut, sx=1.09, sy=0.85, brow=(0.5, 0.5)),
        dict(sx=1.04, sy=0.93, heat=0.12, eye='peek', sit=0.5),
        dict(sx=0.98, sy=1.04, heat=0.16, lid=(0, 3, 0.05)),
    )[f])
    if f == 2:
        for s in (-1, 1):
            cloudlet(c, 67 + s * 49, GY - 4, 4, s)
        for s in (-1, 1):
            x, y = at(s * LIP, TALL)
            jet(c, x + s * 4, y, s * 12, -5, 2.8)
    elif 3 <= f <= 5:
        # A last wisp leaks from one side of the lid.
        i = f - 3
        x, y = at(LIP, TALL + 2)
        cloudlet(c, x + 7 + i * 2, y - 4 - i * 6, (3.2, 3.8, 2.5)[i])
    return finish(c)


def trick(f: int) -> Image.Image:
    """The lid goes off like a cork, spins out to the left, and comes back to be caught."""
    c = Canvas()
    at = paint_pot(c, **(
        dict(x=78, sx=1.1, sy=0.84, heat=0.3, eye='shut', clench=True, gape=0.3),
        dict(x=73, dx=1, ang=-0.16, sx=1.0, sy=0.97, heat=0.45, bulge=0.3, look=(-1, 0.1), clench=True, gape=0.35, lid=(0, 2, 0.05), boil=0.4),
        dict(x=83, dx=-2, ang=0.3, sy=1.06, heat=0.45, look=(-1, 0), gape=0.6, lid=None, boil=1.2, feet=(0, 4, 0), t=0.1),
        dict(x=84, ang=0.2, heat=0.36, look=(-1, 0), gape=0.35, lid=None, boil=0.9, feet=(0, 2, 0), t=0.3),
        dict(x=84, ang=0.1, sx=1.03, sy=0.97, heat=0.3, look=(-1, -0.1), gape=0.2, lid=None, boil=0.6, t=0.5),
        dict(x=82, heat=0.26, eye='wide', look=(-0.9, 0.7), lid=None, boil=0.4, t=0.7),
        dict(x=80, sy=1.05, sx=0.98, heat=0.22, eye='wide', look=(-0.4, 1.0), lid=None, boil=0.4, t=0.9),
        dict(x=74, sx=1.08, sy=0.87, heat=0.18, eye='shut', lid=(0, -0.5, 0)),
    )[f])
    c.outline()
    if f == 2:
        cloudlet(c, *at(-32, TALL + 3), 4.2, -1)
        cloudlet(c, *at(30, TALL + 12), 4.2)
        fling(c, *at(-3, TALL + 15), 0.5, heat=0.3)
    elif f == 3:
        for d in (0, 8):
            c.put([p for p in polyline([(54, 46 + d), (66, 43 + d)]) if p not in c.px], STEAM[2])
        fling(c, 34, 50, 1.2, flat=7)
    elif f == 4:
        # The hit: edge on, flat out, as far as it goes.
        fling(c, 25, 64, 1.69, flat=8)
        for x, y, b in ((7, 40, True), (4, 64, True), (8, 90, True), (13, 50, False)):
            spark(c, x, y, big=b)
        for k in (-14, 0, 14):
            c.put([p for p in polyline([(43, 64 + k), (53, 64 + k)]) if p not in c.px], STEAM[2])
    elif f == 5:
        fling(c, 33, 32, 2.75, flat=8, under=True)
    elif f == 6:
        fling(c, 74, 25, -0.3)
    elif f == 7:
        for s in (-1, 1):
            x, y = at(s * 29, TALL)
            jet(c, x, y, s * 9, -4, 2.6)
    return finish(c)


EXTRAS = {'move': move, 'guard': guard, 'trick': trick}
