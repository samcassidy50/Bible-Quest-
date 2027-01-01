"""
Babble Imp (lies, gossip and noise): a round, shaggy magenta creature that is nearly all mouth, on two
short legs, with small shifty eyes perched on top. It chatters without stopping, and shouts a burst of
jumbled shapes that look like letters and spell nothing. Painted by paint_foes.py (`babble-imp`);
AI-drafted, needs human review. A guide sheet: the game's sheet is a smooth redraw (/smooth-foe).

Everything hangs on the body: `At` places points given in body coordinates (left is -x, up is -y), and
the mouth is an opening `up` above and `down` below its corners. The glyphs are made up: keep any new
one unlike a letter of a real alphabet.
"""

from __future__ import annotations

import math

from PIL import Image

from foe_engine import GY, Canvas, Surf, ball, curve, fine, flash, hexc, lerp, polyline, ramp, tube
from paint_foes import FRAMES, SMOKE, SMOKE_EDGE, spark

FUR = ramp('6a1040', '9c1c58', 'd03474', 'f0608e', 'ff9cb0')
LIP = ramp('a8341c', 'd8542a', 'f88440', 'ffb468', 'ffdc9c')
EDGE = hexc('38081f')
MAW = ramp('2c0820', '4e1030')
TEETH = ramp('c8a880', 'f2e2bc', 'fffaea')
TONGUE = ramp('b83a50', 'e86470', 'ff969a')
EYE = ramp('d8c8a0', 'fff8dc', 'ffffff')
PUPIL = hexc('1a1020')
INKS = {  # glyph colours: body, lit top, outline
    'sun': (hexc('ffc42c'), hexc('fff09a'), hexc('6a3408')),
    'sky': (hexc('48c8e8'), hexc('c4f6ff'), hexc('12405e')),
    'lime': (hexc('a4dc3c'), hexc('ecffa4'), hexc('2e4e10')),
}

# Made-up glyphs in a box from -8 to 8: strokes (points; the last item False keeps its corners sharp) and
# dots (x, y, radius).
GLYPHS = (
    # A slanted bar: a bowl hung under one end, a tooth and a ball standing on the other.
    (([(-8, 0), (8, -3)], False), ([(-7, 0), (-6, 5.5), (-1.5, 6.5), (0.5, -1)], True), ([(2, -2), (4, -8), (7, -3)], False), ([(7, -3), (6, 2)], False)), ((5.5, 4.5, 2.0), (-4, -5, 1.7)),
    # A bolt with a ring at its top and a fork at its foot.
    (([(-2, -3), (5, -1), (-3, 3), (3, 5)], False), ([(-2, -3), (-5.5, -4), (-5, -8), (-1, -8), (-2, -3)], True), ([(3, 5), (7, 3)], False), ([(3, 5), (4, 9)], False)), ((6, -6, 1.8),),
    # A dome with curled ends over a ripple and a drop.
    (([(-5, -1), (-8, -1), (-7, -5), (0, -8), (7, -5), (8, -1), (5, -1)], True), ([(-6, 4), (-2.5, 1.5), (1.5, 4.5), (6, 2)], True)), ((0, -3.2, 1.7), (0, 7.5, 1.8)),
    # A three-cornered loop hung point down from a long wavy bar, with a foot that curls away to one side.
    (([(-8, -4), (-4, -7), (1, -5), (5, -7), (8, -5)], True), ([(-5, -5), (3, -5), (-2, 4), (-5, -5)], False), ([(-2, 4), (2, 7.5), (6, 5), (5, 1)], True)), ((-6.5, 4.5, 1.9),),
    # A tilted box with an eye, three ticks on one side and a tail that curls under.
    (([(-3, -6), (5, -4), (3, 3), (-5, 1), (-3, -6)], False), ([(3, 3), (5, 7), (0, 8), (-3, 6)], True), ([(-4, -4), (-8, -5)], False), ([(-5, 0), (-9, 0)], False), ([(5, -4), (8, -7)], False)), ((0, -1.5, 1.2),),
)

Pt = tuple[float, float]


class At:
    """A place to hang parts: a centre, a turn (positive tips it toward the left) and a scale for each way."""

    def __init__(self, x: float, y: float, ang: float = 0.0, sx: float = 1.0, sy: float = 1.0) -> None:
        self.x, self.y, self.ang, self.sx, self.sy = x, y, ang, sx, sy
        self.c, self.s = math.cos(ang), math.sin(ang)

    def __call__(self, u: float, v: float) -> Pt:
        u, v = u * self.sx, v * self.sy
        return (self.x + u * self.c + v * self.s, self.y - u * self.s + v * self.c)

    def back(self, x: float, y: float) -> Pt:
        dx, dy = x - self.x, y - self.y
        return ((dx * self.c - dy * self.s) / self.sx, (dx * self.s + dy * self.c) / self.sy)


RX, RY = 33.0, 30.0
TUFTS = 19  # how many locks of fur stand round the body


def shag(B: At) -> Surf:
    """The round body, its outline broken into short locks that all lie backward and down."""
    out: Surf = {}
    r = max(RX * B.sx, RY * B.sy) * 1.15
    for y in range(int(B.y - r) - 1, int(B.y + r) + 2):
        for x in range(int(B.x - r) - 1, int(B.x + r) + 2):
            u, v = B.back(x + 0.5, y + 0.5)
            u, v = u / RX, v / RY
            a = math.atan2(v, u)
            # A saw tooth: each lock swells slowly and ends at once, pointing away from the face.
            t = (a + math.pi / 2) / math.tau * TUFTS % 1.0
            if math.cos(a) < 0:
                t = 1 - t
            q = math.hypot(u, v) / (0.96 + 0.1 * t ** 1.6)
            if q > 1:
                continue
            q2 = min(1.0, math.hypot(u, v))
            nz = math.sqrt(1 - q2 * q2)
            out[(x, y)] = (30 * nz, u * B.c + v * B.s, -u * B.s + v * B.c, nz, 0.0, 0.0)
    return out


class Mouth:
    """The opening, in body coordinates. `curl` lifts the corners into a grin (negative: drops them)."""

    def __init__(self, x: float, y: float, w: float, up: float, down: float, curl: float = 5.0, wobble: float = 0.0) -> None:
        self.x, self.y, self.w, self.up, self.down, self.curl, self.wobble = x, y, w, up, down, curl, wobble

    def mid(self, t: float) -> float:
        return self.y + self.curl * (0.5 - t * t) + self.wobble * math.sin(t * 9)

    def top(self, t: float) -> float:
        return self.mid(t) - self.up * max(0.0, 1 - t * t) ** 0.5

    def low(self, t: float) -> float:
        return self.mid(t) + self.down * max(0.0, 1 - t * t) ** 0.5

    def ring(self, n: int = 22) -> list[Pt]:
        ts = [-math.cos(math.pi * i / n) for i in range(n + 1)]
        return [(self.x + t * self.w, self.top(t)) for t in ts] + [(self.x + t * self.w, self.low(t)) for t in reversed(ts)]


UPPER = (0.7, 1.0, 1.15, 0.0, 1.1, 0.95, 0.7)  # tooth lengths, left to right; it has lost one
LOWER = (0.0, 0.9, 1.0, 0.85, 1.05, 0.0)


def tooth(row: tuple, t: float, depth: float, size: float) -> int | None:
    """Which tone of tooth is at t (-1..1 across the mouth), `depth` in from the gum; None: no tooth."""
    k = (t * 0.94 + 1) / 2 * len(row)
    i = min(len(row) - 1, max(0, int(k)))
    q = (k - i) * 2 - 1
    ln = row[i] * size * (1 - 0.45 * abs(q) ** 4)  # blunt, with rounded corners
    if depth > ln or not row[i]:
        return None
    if abs(q) > 0.86:
        return 0
    return 2 if q < 0.1 and depth < ln - 1.5 else 1


def paint_mouth(c: Canvas, B: At, m: Mouth, grit: bool, teeth: float, lip: float, tongue: list | None, fat: float) -> None:
    hole: dict = {}
    xs, ys = zip(*(B(*p) for p in m.ring()))
    for y in range(int(min(ys)) - 1, int(max(ys)) + 2):
        for x in range(int(min(xs)) - 1, int(max(xs)) + 2):
            u, v = B.back(x + 0.5, y + 0.5)
            t = (u - m.x) / m.w
            if abs(t) < 1 and m.top(t) <= v <= m.low(t):
                hole[(x, y)] = (t, v)
    c.solid(tube([(*B(*p), lip) for p in m.ring()], smooth=0), LIP, EDGE, lift=0.1)
    for p, (t, v) in hole.items():
        deep = math.hypot(t / 0.75, (v - m.y - m.curl / 2) / (0.75 * max(m.up, m.down)))
        c.put([p], MAW[0 if deep < 1 else 1], EDGE)
    if tongue:
        # The root of the tongue, a hump on the floor of the mouth.
        rx, ry = B(m.x + m.w * 0.08, m.low(0) - 1)
        c.put(fine(p for p in ball(rx, ry, m.w * 0.6 * B.sx, m.down * 0.62) if p in hole), TONGUE[0], EDGE)
        c.put(fine(p for p in ball(rx, ry + 2, m.w * 0.5 * B.sx, m.down * 0.55) if p in hole), TONGUE[1], EDGE)
    for p, (t, v) in hole.items():
        a, b = v - m.top(t), m.low(t) - v
        if grit:
            k = (t + 1) * 4.5 % 1.0
            tone = None if abs(a - b) < 1.3 else 0 if k < 0.16 else 2 if k < 0.6 and a < b else 1
        else:
            tone = tooth(UPPER, t, a, 8.5 * teeth) if teeth else None
            if tone is None and teeth:
                tone = tooth(LOWER, t, b, 6.0 * teeth)
        if tone is not None:
            c.put([p], TEETH[tone], EDGE)
    # A dark line where the lip meets what is inside.
    c.put(fine(p for p in hole if any(q not in hole for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)))), EDGE, EDGE)
    if tongue:
        pts = [B(u, v) for u, v in tongue]
        n = len(pts) - 1
        c.solid(tube([(x, y, fat * (0.95 + 0.25 * math.sin(math.pi * i / n))) for i, (x, y) in enumerate(pts)]), TONGUE, EDGE, bands=(0.3, 0.8), lift=0.1)
        c.put(curve(pts[1:-1] + [((pts[-1][0] + pts[-2][0]) / 2, (pts[-1][1] + pts[-2][1]) / 2)]), TONGUE[0])


def paint_eye(c: Canvas, x: float, y: float, r: float, mode: str, look: Pt, near: bool) -> None:
    """A small round eye in a furry socket. Modes: sly (half shut), wide, shut, tired."""
    c.solid(ball(x + 0.8, y + 1.6, r + 2.2, r + 2.0), FUR, EDGE, lift=0.06)
    if mode == 'shut':
        # Screwed up tight: > on the left, < on the right.
        s = -1 if near else 1
        pts = polyline([(x - s * 3.5, y - 3), (x + s * 2.5, y + 0.5), (x - s * 3.5, y + 4)])
        c.put(pts + [(p[0], p[1] + 1) for p in pts], EDGE, EDGE)
        return
    white = fine(ball(x, y, r))
    c.put(white, EYE[1], EDGE)
    c.put(fine(p for p in white if p[1] > y + r * 0.45), EYE[0], EDGE)
    px, py = x + look[0] * r * 0.5, y + look[1] * r * 0.5
    c.put(fine(p for p in ball(px, py, 1.7 if mode == 'wide' else 2.3) if p in white), PUPIL, EDGE)
    drop = {'sly': -0.15, 'tired': 0.1, 'wide': -2.0}[mode]
    slope = {'sly': -0.1 if near else 0.1, 'tired': 0.4 if near else -0.4, 'wide': 0.0}[mode]
    lid = {p for p in white if p[1] + 0.5 < y + r * drop + (p[0] - x) * slope}
    c.put(fine(lid), FUR[3], EDGE)
    c.put(fine(p for p in lid if (p[0], p[1] + 1) in white and (p[0], p[1] + 1) not in lid), EDGE, EDGE)
    for q in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        c.put(fine((p[0] + q[0], p[1] + q[1]) for p in white if (p[0] + q[0], p[1] + q[1]) not in white), EDGE, EDGE)


def paint_leg(c: Canvas, hip: Pt, x: float, lift: float, far: bool) -> None:
    """A short leg and a big flat foot, its toes to the left; `lift` raises it off the ground."""
    y = GY - 4.2 - lift
    tones = FUR[:1] + FUR[:4] if far else FUR
    feet = LIP[:1] + LIP[:4] if far else LIP
    knee = ((hip[0] + x) / 2 + 2 + lift * 0.4, (hip[1] + y) / 2)
    c.solid(tube([(*hip, 6.0), (*knee, 5.0), (x + 2, y, 4.2)]), tones, EDGE)
    tip = lift * 0.25
    c.solid(tube([(x + 4, y + 0.6, 3.6), (x - 3, y + 0.4 - tip * 0.5, 3.9), (x - 7, y + 0.9 - tip, 3.2)], smooth=3), feet, EDGE, lift=0.06)
    for d in (-5, -1):
        c.put([(x + d, y + 1 - tip * 0.7), (x + d, y + 2 - tip * 0.7), (x + d, y + 3 - tip * 0.7)], feet[0], EDGE)


def paint_imp(
    c: Canvas,
    x: float = 74.0,
    y: float = 74.0,
    ang: float = 0.0,
    sx: float = 1.0,
    sy: float = 1.0,
    mouth: Mouth = Mouth(-6, 2, 25, 10, 16),
    grit: bool = False,
    teeth: float = 1.0,
    lip: float = 2.8,
    tongue: list | None = None,
    fat: float = 4.2,
    eye: str = 'sly',
    look: Pt = (-0.8, 0.4),
    eyes: float = 0.0,
    feet: tuple[float, float] = (62.0, 90.0),
    lifts: tuple[float, float] = (0.0, 0.0),
    cheek: float = 0.0,
) -> At:
    """`feet` are where the far (left) and near (right) foot stand, `eyes` pops them up, `cheek` blows out the cheek."""
    B = At(x, y, ang, sx, sy)
    for i, far in ((0, True), (1, False)):
        hip = B((-13, 14)[i], RY * 0.72)
        paint_leg(c, hip, feet[i], lifts[i], far)
    body = c.solid(shag(B), FUR, EDGE, lift=0.05)
    # A few locks drawn on the fur, over the brow and down the back.
    for u, v in ((-12, -21), (1, -24), (14, -19), (23, -9), (27, 3), (22, 15), (12, 23), (28, -4)):
        q = [B(u - 2.5, v - 1), B(u, v + 2), B(u + 2.5, v - 1.5)]
        c.put(polyline(q), FUR[1], EDGE, only=body)
    if cheek:
        cx, cy = B(mouth.x + mouth.w + 9, mouth.y + 1)
        c.solid(ball(cx, cy, 12 * cheek, 11 * cheek), FUR, EDGE, lift=0.22, seam=FUR[1])
    for u, near in ((-15, False), (3, True)):
        ex, ey = B(u, -RY * 0.97 - (0 if near else -1.5) - eyes)
        paint_eye(c, ex, ey, 5.6 if near else 5.0, eye, look, near)
    paint_mouth(c, B, mouth, grit, teeth, lip, tongue, fat)
    return B


def glyph(c: Canvas, which: int, x: float, y: float, size: float = 1.0, turn: float = 0.0, ink: str = 'sun') -> None:
    """One nonsense shape, chunky like a wooden letter, always in front of what is there."""
    strokes, dots = GLYPHS[2 * which:2 * which + 2]
    body, lit, edge = INKS[ink]
    at = At(x, y, turn, size, size)
    pts: set = set()
    for s, round_ in strokes:
        pts |= set(tube([(*at(*p), max(0.8, 1.35 * size)) for p in s], smooth=4 if round_ else 0))
    for u, v, r in dots:
        pts |= set(ball(*at(u, v), max(1.0, r * size)))
    rim = {(a + i, b + j) for a, b in pts for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))} - pts
    c.put(fine(rim), edge)
    c.put(fine(pts), body)
    c.put(fine(p for p in pts if (p[0], p[1] - 1) not in pts), lit)


def wag(m: Mouth, side: float, out: float) -> list[Pt]:
    """A tongue from the floor of the mouth, over the lower lip, its tip swung to one side."""
    y = m.low(0)
    return [(m.x + 2, y - 5), (m.x + 1, y - 1), (m.x + side * 0.4, y + out * 0.55), (m.x + side, y + out)]


def chatter(open_: float, x: float = -6.0) -> Mouth:
    return Mouth(x, lerp(5, 1, open_), lerp(26, 24, open_), lerp(3, 12, open_), lerp(4, 19, open_), lerp(8, 4, open_))


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        # It shifts from foot to foot, chattering twice a turn; each time it gapes, a glyph pops out.
        a = f / n * math.tau
        sway = math.sin(a)
        open_ = (1.0, 0.55, 0.12, 0.5, 1.0, 0.55, 0.12, 0.5)[f]
        m = chatter(open_)
        paint_imp(c, x=74 + 3.0 * sway, y=75 - 2.2 * abs(sway), ang=-0.085 * sway, sx=1.03 - 0.05 * open_, sy=0.95 + 0.08 * open_, mouth=m, teeth=0.55 + 0.45 * open_,
                  tongue=wag(m, 7 * math.cos(a), 3 + 5 * open_), look=((-0.9, 0.4), (-0.9, 0.4), (-0.9, 0.4), (0, 0.4), (0.9, 0.4), (0.9, 0.4), (0.9, 0.4), (0, 0.4))[f],
                  lifts=(7 * max(0.0, sway), 7 * max(0.0, -sway)))
        for start, which, ink, x1, y1 in ((0, 4, 'sun', 14, 30), (4, 2, 'sky', 15, 46)):
            t = (f - start) % n
            if 1 <= t <= 5:
                k = (t - 1) / 4
                glyph(c, which, lerp(32, x1, k), lerp(70, y1, k ** 0.8), (0.6, 0.85, 1.0, 1.0, 0.6)[t - 1], 0.4 - 0.6 * k, ink)
    elif state == 'attack':
        # Breathe out; gulp air; lean far back, full to bursting; tip forward; SHOUT; still shouting; pant; pant.
        big = Mouth(-11, 0, 25, 25, 25, 0)
        pant = chatter(0.7)
        poses = (
            dict(x=75, y=80, sx=1.08, sy=0.86, mouth=chatter(0.0), teeth=0.6, eye='shut'),
            dict(x=80, y=73, ang=-0.2, sx=1.0, sy=1.06, mouth=Mouth(-13, -2, 12, 13, 13, 0), teeth=0.0, lip=3.4, eye='wide', look=(-0.5, -0.5), lifts=(2, 0)),
            dict(x=82, y=70, ang=-0.36, sx=1.14, sy=1.14, mouth=Mouth(-19, 0, 5.5, 4.5, 4.5, 0), teeth=0.0, lip=3.6, eye='wide', look=(-0.2, -0.3), eyes=2, lifts=(7, 0), cheek=1.15),
            dict(x=83, y=71, ang=-0.42, sx=1.19, sy=1.15, mouth=Mouth(-19, 0, 4, 2.5, 2.5, 0), teeth=0.0, lip=3.8, eye='shut', eyes=1, lifts=(9, 0), cheek=1.3),
            dict(x=77, y=74, ang=0.16, sx=1.0, sy=1.1, mouth=big, teeth=1.0, lip=3.4, eye='shut', eyes=3, tongue=[(-8, 20), (-15, 13), (-26, 11), (-35, 15)], fat=4.8),
            dict(x=76, y=74, ang=0.12, sx=1.03, sy=1.06, mouth=Mouth(-10, 0, 25, 22, 23, 0), lip=3.2, eye='shut', eyes=2, tongue=[(-7, 19), (-14, 14), (-24, 15), (-32, 21)], fat=4.6),
            dict(x=74, y=82, sx=1.1, sy=0.82, mouth=pant, teeth=0.8, eye='tired', look=(-0.3, 0.6), tongue=wag(pant, -5, 12), fat=4.6),
            dict(x=74, y=77, sx=1.03, sy=0.94, mouth=chatter(0.4), teeth=0.7, eye='tired', look=(-0.5, 0.5), tongue=wag(chatter(0.4), -4, 9)),
        )
        paint_imp(c, **poses[f])
        burst = {
            4: ((1, 31, 30, 1.0, 0.3, 'lime'), (0, 14, 44, 1.15, 0.15, 'sun'), (2, 30, 62, 1.15, -0.2, 'sky'), (3, 13, 77, 1.1, 0.25, 'lime'), (4, 27, 100, 1.1, -0.3, 'sun')),
            5: ((1, 23, 14, 0.95, 0.8, 'lime'), (0, 11, 36, 0.95, 0.6, 'sun'), (2, 24, 59, 1.0, -0.6, 'sky'), (3, 12, 82, 0.9, 0.7, 'lime'), (4, 21, 108, 0.9, -0.8, 'sun')),
            6: ((0, 10, 20, 0.6, 1.1, 'sun'), (2, 20, 50, 0.6, -1.0, 'sky'), (3, 12, 88, 0.6, 0.9, 'lime')),
        }.get(f, ())
        for g in burst:
            glyph(c, *g)
        if f == 1:
            for x0, y0, r in ((8, 36, 1.8), (18, 44, 2.6), (29, 53, 3.4), (5, 72, 2.0), (17, 71, 3.0), (30, 70, 3.8), (10, 104, 1.8), (20, 96, 2.6), (31, 87, 3.4)):
                c.solid(ball(x0, y0, r), SMOKE, SMOKE_EDGE, bands=(0.1, 0.35, 0.7), seam=False)  # air rushing in
        if f == 4:
            for sx_, sy_ in ((7, 60), (9, 96), (12, 24)):
                spark(c, sx_, sy_, big=True)
    else:
        k = (1.0, 0.8, 0.45, 0.15)[f]
        paint_imp(c, x=74 + 8 * k, y=75 + 3 * k, ang=-0.24 * k, sx=1 + 0.06 * k, sy=1 - 0.1 * k, mouth=Mouth(-6, 4, 23, 6, 6, -7, 1.3), grit=True, eye='shut', lifts=(6 * k, 0))
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im
