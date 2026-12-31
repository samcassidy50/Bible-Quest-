"""
Lonely Blanket (loneliness and shame): a small, empty grey blanket that floats as if someone were
hiding under it, with two sad eyes in the shadow of a fold. Nobody is under it, and it never cries.

It must read as a square blanket, not a ghost costume or a hooded person: it is wide and lumpy, its
corners hang in points, and it has a woven check, a bound hem and a patch.
The cloth is a sheet of (u, v) samples, u across (-1 left .. 1 right) and v from the crown (0) to
the hem (1), so the check, hem, stitches and patch follow every fold. A dark hollow shows under
the hem beside the front corner: it is empty. In the attack that corner flies up and the cold
comes out.
"""

from __future__ import annotations

import math

from PIL import Image

from foe_engine import Canvas, ball, curve, disc, ease, flash, hexc, lerp, ramp, tube, union, wave01
from paint_foes import FRAMES, poof

GROUND = 119
CLOTH = ramp('3b3e50', '565b6e', '777d90', '9aa0b0', 'c3c8d2')  # grey wool
BAND = ramp('2f3b5e', '43547f', '6075a2', '869bc0', 'afc0da')  # the faded blue border and stripes
PATCH = ramp('6e4038', '935a4a', 'b87c62', 'd29d7e', 'e6bd9c')  # a warm mended patch
THREAD = hexc('efe3c6')
LINING = ramp('15172a', '20243c', '2e3450', '414967')  # the empty inside
EDGE = hexc('1f2132')
EYE = ramp('8fa6cc', 'cfe0f4', 'f6fbff')
PUPIL = hexc('0f1330')
COLD = ramp('151a38', '27305c', '414f88', '6f86bc', 'b4cdec')  # the cold, dark puff
COLD_EDGE = hexc('0c0f24')


def bump(u: float, at: float, wide: float) -> float:
    return math.exp(-(((u - at) / wide) ** 2))


def through(pts: list[tuple[float, float]], u: float) -> float:
    for (a, y1), (b, y2) in zip(pts, pts[1:]):
        if u <= b:
            return lerp(y1, y2, (u - a) / (b - a))
    return pts[-1][1]


FRONT = -0.2  # where the front corner hangs
# How far down the hem hangs, in pixels under the crown: three corners with a gap on either side.
HANG = [(-1.0, 60), (-0.66, 49), (FRONT, 70), (0.4, 49), (1.0, 65)]
# The same once the front has flown open, the corners flung wide.
OPEN = [(-1.0, 57), (-0.72, 47), (-0.45, 36), (FRONT, 33), (0.1, 35), (0.45, 45), (1.0, 60)]


class Cloth:
    """Where the blanket is in one frame."""

    def __init__(self, cx=65.0, top=40.0, sx=1.0, sy=1.0, lean=0.0, sway=0.0, phase=0.0, lift=0.0, flare=0.0, curl=0.0, puff=0.0):
        self.cx, self.top, self.sx, self.sy = cx, top, sx, sy
        self.lean = lean  # the crown leans (+ is right), the hem stays
        self.sway = sway  # the hem swings (+ is right), the crown stays
        self.phase = phase  # moves the folds along the hem
        self.lift = lift  # how far the front corner has flown up (0..1)
        self.flare = flare  # both side corners flung out, in pixels
        self.curl = curl  # and up, in pixels
        self.puff = puff  # swollen with cold air

    def fold(self, u: float) -> float:
        return math.tau * (1.75 * u + 0.3 * u * u + self.phase)

    def crown(self, u: float) -> float:
        """The top of the heap: a big lump over the eyes and a lower one behind."""
        return 25 * abs(u + 0.06) ** 3.1 + 6 * bump(u, 0.21, 0.14) + 5 * ease((u - 0.1) / 0.3) + 1.5 * bump(u, -0.62, 0.14)

    def hem(self, u: float) -> float:
        # Averaged over a little width, so the corners are soft cloth and not cut card.
        def soft(pts):
            return sum(through(pts, max(-1.0, min(1.0, u + k * 0.035))) for k in (-2, -1, 0, 1, 2)) / 5

        return lerp(soft(HANG), soft(OPEN), self.lift) + 1.3 * math.sin(self.fold(u))

    def at(self, u: float, v: float, hem: float | None = None) -> tuple[float, float]:
        t = self.crown(u)
        y = lerp(t, self.hem(u) if hem is None else hem, v)
        d = max(0.0, min(1.15, y / 62))  # how far down the heap this is
        x = u * (27 + 9 * ease(d)) + u * self.puff * math.sin(math.pi * min(1.0, d)) + u * abs(u) * self.flare * d ** 2
        x = x * self.sx + self.lean * (1 - d) + self.sway * d ** 1.6
        return self.cx + x, self.top + (y - self.curl * abs(u) ** 2.5 * d ** 2) * self.sy


def paint_cloth(c: Canvas, cl: Cloth) -> set:
    # The hollow inside: the far side of the blanket, seen under the hem.
    inside: set = set()
    for i in range(181):
        u = -0.93 + 1.86 * i / 180
        for j in range(121):
            v = 0.3 + 0.7 * j / 120
            x, y = cl.at(u, v, 58.5 - 3.5 * u * u)
            f = math.sin(cl.fold(u) * 1.3 + 1)
            tone = LINING[0] if f < 0.35 else LINING[1]
            if v > 0.86:
                tone = LINING[3] if f > -0.2 else LINING[2]
            c.put([(int(x), int(y))], tone, EDGE)
            inside.add((int(x), int(y)))

    # The front, lit from the upper left across its folds.
    cells: dict = {}
    for i in range(261):
        u = -1 + 2 * i / 260
        ph = cl.fold(u)
        slope = (cl.crown(u + 0.02) - cl.crown(u - 0.02)) / 40  # how the crown tips to either side
        for j in range(241):
            v = j / 240
            x, y = cl.at(u, v)
            deep = ease((v - 0.12) / 0.5)  # folds start under the crown
            nx = lerp(1.3 * slope, 0.5 * u + 0.62 * math.cos(ph), deep)
            lit = 0.6 - 0.45 * nx + 0.34 * (1 - ease(v / 0.3)) - 0.14 * v
            tone = 0 if lit < 0.12 else 1 if lit < 0.36 else 2 if lit < 0.62 else 3 if lit < 0.88 else 4
            cells[(int(x), int(y))] = (tone, u, v)
    body = set(cells)
    for p, (tone, _, v) in cells.items():
        c.put([p], (BAND if v > 0.87 else CLOTH)[tone], EDGE)
    c.smooth(CLOTH, body, 2)
    c.smooth(BAND, body, 1)

    # The woven check: thin blue lines down and across, darker or lighter with the folds.
    def weave(pts) -> None:
        for p in {(int(x), int(y)) for x, y in pts}:
            if p in cells:
                c.tint([p], BAND[max(0, min(3, cells[p][0] - 1 + (cells[p][0] == 1)))])

    for u in (-0.78, -0.42, -0.06, 0.3, 0.66):
        weave(cl.at(u, 0.04 + 0.86 * k / 120) for k in range(121))
    for v in (0.42, 0.68):
        weave(cl.at(-1 + 2 * k / 260, v) for k in range(261))

    # A dark line where the hem crosses the hollow.
    for (x, y) in body:
        if (x, y + 1) in inside and (x, y + 1) not in body:
            c.put([(x, y + 1)], EDGE, EDGE)

    # Running stitches along the hem.
    for i in range(14):
        x, y = cl.at(-0.93 + 1.86 * i / 13, 0.85)
        c.tint([(int(x), int(y)), (int(x) + 1, int(y))], THREAD)

    # The patch: a square of warm cloth, tipped with the slope of the fold it is sewn on.
    mx, my = cl.at(0.58, 0.54)
    ax, ay = cl.at(0.46, 0.54)
    bx, by = cl.at(0.7, 0.54)
    tip = 0.6 * (by - ay) / max(1.0, bx - ax)

    def spot(a: float, b: float) -> tuple[float, float]:
        x = (a - 0.5) * 13 * cl.sx
        return mx + x - 0.12 * (b - 0.5) * 13, my + x * tip + (b - 0.5) * 13 * min(1.0, cl.sy)

    area = {(int(x), int(y)) for i in range(61) for j in range(61) for x, y in (spot(i / 60, j / 60),)}
    for (x, y) in area:
        if (x, y) in cells:
            rim = any(q not in area for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
            c.tint([(x, y)], PATCH[0] if rim else PATCH[min(4, cells[(x, y)][0] + 1)])
    # Big, careful stitches over its rim.
    for a, b in ((0.25, 0), (0.75, 0), (0.25, 1), (0.75, 1), (0, 0.3), (0, 0.75), (1, 0.3), (1, 0.75)):
        x, y = spot(a, b)
        dx, dy = (0, 1) if b in (0, 1) else (1, 0)
        c.tint([(int(x) + dx * k, int(y) + dy * k) for k in (-1, 0, 1)], THREAD)
    return body


def paint_eyes(c: Canvas, cl: Cloth, mode: str = 'sad', look: tuple[float, float] = (-1, 0.5), gap: float = 1.0) -> None:
    """
    Two sad eyes, each deep in a fold of its own, with a sagging fold of cloth for a brow.
    Modes: sad, low, wide, shut (against a blow), soft (closed at peace).
    """
    x0, y0 = cl.at(-0.27, 0.0)
    x0, y0 = int(round(x0)), int(round(y0 + 20 * cl.sy))
    for side in (-1, 1):
        ex, ey = x0 + side * 9, y0
        rx, ry = 7.6, 7.4 * gap
        pocket = {(x, y + int(round(0.22 * (side * (x - ex) + 4)))) for x, y in disc(ex, ey, rx, ry)}
        c.put(pocket, LINING[0], EDGE)
        # The brow: a lit roll of cloth, high in the middle and sagging to the outside.
        tops = {x: min(y for q, y in pocket if q == x) for x in {q for q, _ in pocket}}
        ends = {x: max(y for q, y in pocket if q == x) for x in tops}
        for x, y in tops.items():
            c.put([(x, y - 1)], CLOTH[0], EDGE)
            c.put([(x, y - 2), (x, y - 3)], CLOTH[4] if side < 0 or x < ex + 3 else CLOTH[3], EDGE)
            if abs(x - ex) < rx - 1.5:
                c.put([(x, y - 4)], CLOTH[1], EDGE)
        # The soft bag under it.
        for x, y in ends.items():
            c.put([(x, y + 1)], CLOTH[3], EDGE)
            if abs(x - ex) < rx - 2.5:
                c.put([(x, y + 2)], CLOTH[1], EDGE)

        ey += 2
        if mode in ('shut', 'soft'):
            # The lid is cloth too: it closes over the whole hollow, leaving a crease.
            c.put(pocket, CLOTH[2], EDGE)
            c.put([(x, y) for (x, y) in pocket if y <= tops[x] + 1], CLOTH[1], EDGE)
            c.put([(x, y) for (x, y) in pocket if y == ends[x]], CLOTH[3], EDGE)
            if mode == 'shut':
                crease = curve([(ex + side * 5, ey - 4), (ex - side * 4, ey), (ex + side * 5, ey + 3)], 1)
            else:
                crease = curve([(ex - 5, ey), (ex - 2, ey + 2), (ex + 2, ey + 2), (ex + 5, ey)], 1)
            c.put(crease, EDGE, EDGE)
            c.put([(x, y + 1) for x, y in crease], LINING[2], EDGE)
            continue
        rx, ry = (5.6, 6.2) if mode == 'wide' else (5.2, 5.4)
        ey -= mode == 'wide'
        # The upper lid slopes down to the outer corner: sad, not angry.
        lid, tilt = {'sad': (0.6, 0.42), 'low': (3.6, 0.3), 'wide': (-1.0, 0.25)}[mode]
        eye = {(x, y) for (x, y) in disc(ex, ey, rx, ry) if y + 0.5 - ey > -ry + lid + tilt * (side * (x + 0.5 - ex) + rx)} & pocket
        if mode == 'low':
            # A heavy lid, halfway down.
            c.put([(x, y) for (x, y) in pocket if x in tops and y < min([b for a, b in eye if a == x] or [ey]) - 1], CLOTH[1], EDGE)
        c.put(eye, EYE[1], EDGE)
        c.put([(x, y) for (x, y) in eye if (x, y + 1) not in eye], EYE[0], EDGE)
        px, py = int(round(ex + look[0] * 1.6)), int(round(ey + look[1] * 1.6))
        c.put([(x, y) for x in range(px - 2, px + 2) for y in range(py - 2, py + 3) if not (x in (px - 2, px + 1) and y in (py - 2, py + 2))], PUPIL, EDGE, only=eye)
        c.put([(px - 1, py - 1), (px - 1, py)], EYE[2], EDGE, only=eye)


def cold_puff(c: Canvas, x: float, y: float, r: float, k: float = 0.0, tail: float = 0.0) -> None:
    """
    A dark, cold breath flying left, rolling at the front; `tail` pixels of it still stream back to
    the hollow. k = 0..1 tears it into shreds that drift up and back.
    """
    dim = dict(bands=(0.22, 0.52, 0.8, 0.97))
    if k == 0:
        parts = [ball(x, y, r * 0.86)]
        for ox, oy, q in ((0.5, -0.55, 0.5), (0.45, 0.6, 0.46), (-0.2, 0.62, 0.44), (-0.2, -0.62, 0.48), (-0.62, 0.1, 0.42)):
            parts.append(ball(x + ox * r, y + oy * r, q * r))
        if tail:
            # Three streams, wide at the cloud and thin where they leave the blanket.
            for oy, back, thick in ((-0.55, 0.8, 0.36), (0.05, 1.0, 0.46), (0.62, 0.72, 0.3)):
                parts.append(tube([(x, y + oy * r, thick * r), (x + tail * back * 0.5, y + oy * r * 1.15 + 2, thick * r * 0.75), (x + tail * back, y + oy * r * 0.7 - 2, 0.8)]))
        c.solid(union(*parts), COLD, COLD_EDGE, **dim)
        # A curl on its face, so it looks like rolling air and not a stone.
        roll = [(x + r * 0.75, y + r * 0.35), (x + r * 0.1, y + r * 0.62), (x - r * 0.52, y + r * 0.2), (x - r * 0.3, y - r * 0.42), (x + r * 0.22, y - r * 0.35), (x + r * 0.2, y + r * 0.08), (x - r * 0.1, y + r * 0.1)]
        c.put(curve(roll, 16), COLD[4], COLD_EDGE)
        return
    for ox, oy, long, thick in ((-0.5, -0.5, 1.0, 0.42), (0.1, 0.05, 1.3, 0.5), (-0.35, 0.65, 0.9, 0.36), (0.7, -0.75, 0.7, 0.3)):
        q = thick * r * (1.12 - k)
        sx, sy = x + ox * r * (1 + 0.25 * k), y + oy * r * (1 + 0.7 * k) - 9 * k
        c.solid(tube([(sx - long * r * 0.5, sy + 2, q * 0.5), (sx - long * r * 0.1, sy - 1, q), (sx + long * r * 0.3, sy + 1, q * 0.7), (sx + long * r * 0.75, sy - 2, 0.7)]), COLD, COLD_EDGE, **dim)


def frost(c: Canvas, x: float, y: float) -> None:
    """A small glint of cold."""
    x, y = int(x), int(y)
    c.put([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], COLD[4])
    c.put([(x, y)], EYE[2])


def check(k: float) -> list:
    """The blanket's colours at k (-1..1) across it: blue ends and thin blue lines."""
    return BAND if abs(k) > 0.88 or min(abs(k - q) for q in (-0.6, -0.2, 0.2, 0.6)) < 0.035 else CLOTH


def folded(c: Canvas, cx: float, w: float, layers: int, lh: float = 5.0, sheet: float = 0.0, bow: float = 0.0) -> None:
    """The blanket folded on the ground; `sheet` pixels of it still stand up behind, about to come over."""
    top = int(GROUND - lh * layers)
    if sheet:
        for x in range(int(cx - w + 2), int(cx + w - 1)):
            k = (x + 0.5 - cx) / w
            crest = top - sheet - bow * (1 - k * k) + 1.2 * math.sin(k * 7)
            for y in range(int(crest), top):
                t = (y - crest) / (top - crest)
                fold = math.sin(k * 7 + 0.6)
                tone = 3 if fold > 0.2 else 2 if fold > -0.7 else 1
                line = abs(t - 0.62) < 0.6 / sheet
                pal = BAND if t < 5.5 / sheet or line else check(k)
                c.put([(x, y)], pal[tone - line], EDGE)
            if x % 5 < 2:
                c.tint([(x, int(crest) + 7)], THREAD)
    else:
        for j in range(5):  # the top face, seen a little from above
            for x in range(int(cx - w + 2 + (4 - j) * 0.9), int(cx + w - 1 - (4 - j) * 0.9)):
                k = (x + 0.5 - cx) / w
                c.put([(x, top - 5 + j)], check(k)[4 if k < 0.3 else 3], EDGE)
    for i in range(layers):
        y0 = GROUND - lh * (i + 1)
        for y in range(int(round(y0)), int(round(y0 + lh))):
            t = (y + 0.5 - y0) / lh
            r = 2.4 * (1 - math.sqrt(max(0.0, 1 - (2 * t - 1) ** 2))) + i % 2 + 0.01
            for x in range(int(cx - w + r), int(cx + w - r)):
                k = (x + 0.5 - cx) / w
                tone = 4 if t < 0.22 else 3 if t < 0.5 else 2 if t < 0.8 else 0
                c.put([(x, y)], check(k)[max(0, tone - (k > 0.55))], EDGE)
    # Its patch, on top of the pile and over the front.
    x1, y1 = int(cx + w * 0.22), top - 4
    for x in range(x1, x1 + 11):
        for y in range(y1, y1 + 9):
            c.tint([(x, y)], PATCH[0] if x in (x1, x1 + 10) or y in (y1, y1 + 8) else PATCH[3] if y < top + 2 else PATCH[2])
    for x in (2, 5, 8):
        c.tint([(x1 + x, y) for y in (y1 - 1, y1, y1 + 8, y1 + 9)], THREAD)


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        # A slow float: it sinks and huddles, then drifts up again, the hem lagging behind.
        a, late = wave01(f, n), wave01(f, n, -0.17)
        cl = Cloth(top=37 - 2.6 * a, sx=1 - 0.025 * a, sy=1 + 0.03 * late, lean=-1.2 * late, sway=2.4 * late, phase=0.07 * wave01(f, n, -0.25))
        paint_cloth(c, cl)
        mode = ('sad', 'sad', 'sad', 'sad', 'low', 'soft', 'low', 'sad')[f]
        paint_eyes(c, cl, mode, look=((-1, 0.5), (-1, 0.4), (-1, 0.2), (-1, 0.5), (-1, 1), (-1, 1), (-1, 1), (-1, 0.8))[f])
    elif state == 'attack':
        # Huddle small, swell back with cold air, then the front flies open and throws the puff.
        cx, top, sx, sy, lean, sway, lift, flare, curl, puff, eye = (
            (67, 45, 0.95, 0.90, 1, 0, 0.0, -2, 0, 0, 'low'),
            (71, 50, 0.89, 0.83, 4, -2, 0.0, -6, 0, 3, 'low'),
            (74, 34, 0.93, 1.05, 5, -7, 0.0, -10, 0, 9, 'wide'),
            (70, 32, 0.98, 1.02, -4, 2, 0.6, 4, 9, 3, 'wide'),
            (69, 33, 1.00, 1.00, -9, 5, 1.0, 11, 27, 0, 'wide'),
            (69, 34, 1.01, 0.98, -6, 5, 0.8, 8, 16, 0, 'wide'),
            (68, 38, 1.02, 0.95, -2, 3, 0.35, 3, 4, 0, 'sad'),
            (66, 38, 1.00, 0.99, 0, 1, 0.08, 0, 0, 0, 'sad'),
        )[f]
        cl = Cloth(cx=cx, top=top, sx=sx, sy=sy, lean=lean, sway=sway, lift=lift, flare=flare, curl=curl, puff=puff,
                   phase=(0, 0.04, 0.08, -0.04, -0.1, -0.06, 0, 0.02)[f])
        paint_cloth(c, cl)
        paint_eyes(c, cl, eye, look=(-1.2, 0.3), gap=1.12 if eye == 'wide' else 1.0)
        if f == 3:
            cold_puff(c, 45, 88, 9, tail=16)
        elif f == 4:
            cold_puff(c, 20, 86, 15.5, tail=42)
        elif f == 5:
            cold_puff(c, 20, 86, 13, 0.3)
        elif f == 6:
            cold_puff(c, 19, 82, 11, 0.72)
        for x, y in {3: ((29, 78), (33, 101)), 4: ((6, 62), (32, 66), (40, 106)), 5: ((7, 60), (32, 100))}.get(f, ()):
            frost(c, x, y)
    elif state == 'hurt':
        cx, top, sx, sy, lean, sway, curl = (
            (69, 41, 1.04, 0.88, 6, -8, 8), (71, 44, 1.07, 0.83, 8, -10, 6), (69, 41, 1.03, 0.92, 4, -5, 2), (66, 38, 1.01, 0.97, 1, -2, 0),
        )[f]
        cl = Cloth(cx=cx, top=top, sx=sx, sy=sy, lean=lean, sway=sway, curl=curl, phase=(0.12, 0.16, 0.08, 0.03)[f])
        paint_cloth(c, cl)
        paint_eyes(c, cl, 'shut' if f < 3 else 'low', gap=0.92)
    else:  # death: it stops holding itself up, settles, folds itself neatly and is gone in a soft puff
        if f < 3:
            top, sx, sy, flare = ((42, 1.02, 0.92, 0), (63, 1.12, 0.75, 4), (88, 1.28, 0.45, 6))[f]
            cl = Cloth(cx=65, top=top, sx=sx, sy=sy, flare=flare, lean=(3, 1, 0)[f])
            paint_cloth(c, cl)
            paint_eyes(c, cl, ('shut', 'soft', 'soft')[f], gap=(0.92, 0.85, 0.7)[f])
        elif f < 7:
            w, layers, sheet, bow = ((40, 1, 30, 3), (38, 2, 13, 2), (22, 4, 0, 0), (21, 4, 0, 0))[f - 3]
            folded(c, 65, w, layers, 4.7 if f == 6 else 5, sheet, bow)
        c.outline()
        if f >= 6:
            poof(c, 65, GROUND - 16, (0.28, 0.6)[f - 6], 1.4, salt=4)
        c.outline()
        return c.image()
    c.outline()
    im = c.image()
    return flash(im, 0.5) if state == 'hurt' and f == 0 else im
