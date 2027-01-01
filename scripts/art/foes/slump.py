"""
Slump (despair, the heaviness that says nothing will get better): a saggy heap of wet grey clay, too
heavy to hold itself up, its folds sliding down, eyes half shut, with a tiny raincloud for a hat. It
hauls itself up tall and flops on the hero. Beaten, the cloud clears and it perks up into a spark of
light. It never cries: no tears, and no rain. Painted by paint_foes.py (`slump`); AI-drafted, needs
human review.

The body is a stack of rolls, hips to head, each drooping over the one below. A pose is a dict with a
roll (x, y, half width, half height, turn) for each, plus where its two stubby flippers end. It has no
neck, shoulders or fingers: it must read as a heap, never as a person. Keep the top a broad round dome
and the folds few: a pointed top on coils looks like something else.
"""

from __future__ import annotations

import math

from PIL import Image

from foe_engine import GY, Canvas, Color, Surf, ball, curve, fine, flash, hexc, lerp, mix, poly, ramp, tube, union
from paint_foes import FRAMES, SMOKE, SMOKE_EDGE, ground_dust, spark

CLAY = ramp('47464f', '65646d', '84838b', 'a09fa5', 'b8b7ba')  # neutral and matt: no shine, unlike the slimes
FAR = ramp('3a3942', '4f4e58', '65646d', '777680', '84838b')
EDGE = hexc('29242a')
CLOUD = ramp('2f3b58', '44547a', '5f749b', '8299bb', 'b0c3da')
CLOUD_EDGE = hexc('222b42')
EYE = ramp('b5a878', 'e6dcae', 'f8f2d4')
PUPIL = hexc('221c26')
MAW = ramp('3a2630', '5c3c46')
GOLD = ramp('e59a2c', 'f9c244', 'ffdf70', 'fff0a8', 'fffbe2')
GOLD_EDGE = hexc('9a5a1c')
MATT = (0.08, 0.34, 0.66, 0.95)  # the lightest tone stays small, so nothing glistens

Pt = tuple[float, float]
Roll = tuple[float, float, float, float, float]


class At:
    """A place to hang parts: a centre and a turn (positive tips the face down)."""

    def __init__(self, x: float, y: float, ang: float = 0.0) -> None:
        self.x, self.y, self.ang = x, y, ang
        self.c, self.s = math.cos(ang), math.sin(ang)

    def __call__(self, u: float, v: float) -> Pt:
        return (self.x + u * self.c + v * self.s, self.y - u * self.s + v * self.c)

    def egg(self, u: float, v: float, rx: float, ry: float) -> Surf:
        """An ellipse that turns with this place, lit like a ball and cut off at the ground."""
        cx, cy = self(u, v)
        r = max(rx, ry)
        out: Surf = {}
        for y in range(int(cy - r) - 1, min(GY, int(cy + r) + 2)):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                a, b = (dx * self.c - dy * self.s) / rx, (dx * self.s + dy * self.c) / ry
                q = a * a + b * b
                if q <= 1:
                    nz = math.sqrt(1 - q)
                    out[(x, y)] = (min(rx, ry) * nz, a * self.c + b * self.s, -a * self.s + b * self.c, nz, 0.0, 0.0)
        return out


def soft(s: Surf) -> Surf:
    """Turns a small lump's shading down, so it reads as part of the skin and not as a pebble."""
    return {p: (h, nx * 0.6, ny * 0.45 + 0.3, nz * 0.85, a, b) for p, (h, nx, ny, nz, a, b) in s.items()}


def grounded(s: Surf) -> Surf:
    return {p: v for p, v in s.items() if p[1] < GY}


# The runs of clay hanging from the body's lip: (place across -1..1, half width, how far they hang).
RUNS = ((-0.7, 7.5, 5.0), (-0.12, 8.0, 8.0), (0.52, 8.5, 5.0))


def paint_body(c: Canvas, hips: Roll, belly: Roll, chest: Roll, sag: float, tones: list[Color], seam: Color, k: float) -> None:
    """The puddle it sits in, and over it one thick skin whose lower lip runs down in slow drips."""
    foot = At(hips[0], hips[1], hips[4])
    px = c.solid(foot.egg(0, 0, hips[2], hips[3]), tones, EDGE, bands=MATT, lift=0.05, seam=seam)
    c.smooth(tones[1:], px)
    B, T = (At(r[0], r[1], r[4]) for r in (belly, chest))
    skin = [B.egg(0, 0, belly[2], belly[3]), T.egg(0, 0, chest[2], chest[3])]
    # Fill between the two so the back runs in one line.
    skin.append(tube([(T.x, T.y, chest[3] * 0.98), (B.x, B.y, belly[3] * 0.98)], smooth=0))
    for u, r, hang in RUNS:
        a = B(u * belly[2], belly[3] * 0.35)
        b = B(u * belly[2] * 1.03, belly[3] * math.sqrt(1 - u * u) - r * k * 0.5 + hang * k * (0.35 + 0.65 * sag))
        skin.append(soft(tube([(*a, r * k * 0.9), (b[0], min(b[1], GY - 3 - r * k), r * k)], smooth=0)))
    px = c.solid(grounded(union(*skin)), tones, EDGE, bands=MATT, lift=0.05, seam=seam)
    c.smooth(tones[1:], px, passes=3)


def paint_arm(c: Canvas, a: Pt, hand: Pt, tones: list[Color], r: float = 7.0, bend: float = 3.0) -> None:
    """A limp flipper of clay, fatter at the end where it has slid down."""
    mx, my = lerp(a[0], hand[0], 0.5) + bend, lerp(a[1], hand[1], 0.5) + abs(bend) * 0.3
    px = c.solid(grounded(tube([(*a, r * 0.8), (mx, my, r * 0.85), (*hand, r)], smooth=5)), tones, EDGE, bands=MATT, lift=0.05, seam=tones[0])
    c.smooth(tones[1:], px)


def paint_eye(c: Canvas, at: At, r: float, mode: str, look: Pt, tones: list[Color]) -> None:
    """Modes: heavy (half shut), droop (nearly shut), wide, shut, bright (perked up)."""
    x, y = at.x, at.y
    socket = fine(ball(x, y + 0.6, r + 1.7, r + 1.9))
    c.put(socket, tones[1], EDGE)
    if mode == 'shut':
        lid = fine(ball(x, y - 0.4, r + 0.6, r + 0.4))
        c.put(lid, tones[2], EDGE)
        pts = curve([(x - r, y + 0.6), (x, y + 2.6), (x + r, y + 0.6)])
        c.put(pts + [(p[0], p[1] + 1) for p in pts], EDGE)
        return
    white = fine(ball(x, y, r, r))
    c.put(white, EYE[1], EDGE)
    c.put(fine(p for p in white if p[1] > y + r * 0.5), EYE[0], EDGE)
    pr = {'wide': 0.32, 'bright': 0.55}.get(mode, 0.42) * r
    c.put(fine(p for p in ball(x + look[0] * r * 0.45, y + look[1] * r * 0.45, pr + 0.4) if p in white), PUPIL, EDGE)
    if mode == 'bright':
        c.put([(x + look[0] * r * 0.45 - 1, y + look[1] * r * 0.45 - 2)], EYE[2], EDGE)
        return
    # The lid: a heavy fold with a dark lower edge, sinking toward the outside.
    drop = {'heavy': 0.0, 'droop': 0.42, 'wide': -0.72}[mode]
    slope = 0.0 if mode == 'wide' else 0.12
    lid = {p for p in ball(x, y - 0.2, r + 1.8, r + 1.8) if p[1] + 0.5 < y + r * drop + (p[0] - x) * slope}
    c.put(fine(lid), tones[3], EDGE)
    c.put(fine(p for p in lid if (p[0], p[1] + 1) not in lid), EDGE, EDGE)


def paint_cloud(c: Canvas, x: float, y: float, k: float = 1.0, ang: float = 0.0, wob: float = 0.0, thin: float = 0.0) -> None:
    """The hat: a tiny dark raincloud with a flat bottom. `thin` (0..1) breaks it up into wisps."""
    at = At(x, y, ang)
    puffs = ((0, -5, 9), (-14.5, -3.6, 6), (14.5, -3, 5.6), (-6.5, -9, 7.4), (6, -11, 8.4))
    parts = []
    for i, (u, v, r) in enumerate(puffs):
        rr = (r + 0.6 * math.sin((wob + i * 0.23) * math.tau)) * k * (1 - thin * (0.75 + 0.1 * (i % 3)))
        if rr > 1.1:
            parts.append(at.egg(u * k * (1 + 1.1 * thin), v * k * (1 + 0.9 * thin) - 6 * thin, rr * 1.08, rr))
    if not parts:
        return
    tones = [mix(t, hexc('f4f7fb'), thin * 0.75) for t in CLOUD]
    edge = mix(CLOUD_EDGE, CLOUD[2], thin)
    if thin == 0:
        s = union(*parts)
        flat = {p: v for p, v in s.items() if (p[0] - x) * at.s + (p[1] - y) * at.c < 0.5}
        px = c.solid(flat, tones, edge, bands=(0.2, 0.42, 0.66, 0.9), lift=0.04)
        # Heavy with rain underneath.
        c.put(fine(p for p in px if (p[0] - x) * at.s + (p[1] - y) * at.c > -2.5), tones[0], edge)
    else:
        for s in parts:
            c.solid(s, tones, edge, bands=(0.2, 0.42, 0.66, 0.9), seam=False)


def paint_head(c: Canvas, roll: Roll, eye: str, look: Pt, mouth: str, gape: float, sag: float, tones: list[Color], seam: Color) -> Pt:
    """A drooping dome with heavy cheeks. Returns where the mouth is."""
    x, y, rx, ry, ang = roll
    H = At(x, y, ang)
    cheeks = [soft(H.egg(u * rx, ry * 0.52 + sag * d, r * rx, r * rx * 0.95)) for u, r, d in ((-0.68, 0.3, 3), (0.62, 0.32, 3.6), (0.0, 0.34, 2))]
    dome = H.egg(rx * 0.06, -ry * 0.3, rx * 0.88, ry * 0.94)
    face = c.solid(union(H.egg(0, 0, rx, ry), dome, *cheeks), tones, EDGE, bands=MATT, lift=0.07, seam=seam)
    c.smooth(tones[1:], face)
    k = rx / 25
    m = H(-8 * k, ry * 0.62 + sag * 1.5)
    if mouth == 'moan':
        mw, mh = 7.5 * k, 2 + 7 * gape
        hole = fine(p for p in At(m[0], m[1] + mh * 0.35, ang).egg(0, 0, mw, mh) if p in face)
        c.put(hole, MAW[0], EDGE)
        c.put(fine(p for p in hole if p[1] > m[1] + mh * 0.75), MAW[1], EDGE)
    elif mouth == 'sigh':
        c.put(fine(p for p in ball(m[0] - 1, m[1] + 0.5, 2.6 + gape, 2 + gape * 1.6) if p in face), MAW[0], EDGE)
    elif mouth == 'smile':
        pts = curve([(m[0] - 6 * k, m[1] - 2), (m[0], m[1] + 1.5), (m[0] + 7 * k, m[1] - 2.5)])
        c.put(pts, EDGE)
    else:  # a long mouth hanging at both ends
        pts = curve([H(-18 * k, ry * 0.86 + sag * 2), H(-14 * k, ry * 0.62 + sag), H(-7 * k, ry * 0.56 + sag), H(1 * k, ry * 0.65 + sag), H(6 * k, ry * 0.95 + sag * 2)])
        c.put(pts + [(p[0], p[1] + 1) for p in pts[3:-3]], EDGE, only=face)
    for u, v, r, d in ((-16, -3.5, 5.4, 0.8), (0.5, -3, 7.0, 1.0)):
        e = H(u * k, v * k + sag * 1.4)
        paint_eye(c, At(*e), r * k * (1.12 if eye in ('wide', 'bright') else 1), eye, look, tones)
    if eye in ('heavy', 'droop'):  # a crease of tiredness under the near eye
        e = H(0.5 * k, 7.6 * k + sag * 2)
        c.put(curve([(e[0] - 4 * k, e[1]), (e[0], e[1] + 1.6), (e[0] + 5 * k, e[1] - 0.6)]), tones[1], only=face)
    return m


def paint_slump(
    c: Canvas,
    hips: Roll,
    belly: Roll,
    chest: Roll,
    head: Roll,
    near: Pt,
    far: Pt,
    sag: float = 0.3,
    eye: str = 'heavy',
    look: Pt = (-0.6, 0.6),
    mouth: str = 'frown',
    gape: float = 0.0,
    hat: tuple[float, float, float] | None = (0.0, 0.0, 0.0),
    wob: float = 0.0,
    bend: tuple[float, float] = (3.0, -3.0),
    warm: float = 0.0,
    k: float = 1.0,
    seam: Color | None = None,
) -> Pt:
    """`sag` slides every fold down, `hat` pushes the cloud from its place (x, y, turn); `warm` lights the clay from inside, `k` sizes the small parts,
    `seam` colours the folds."""
    tones = [mix(a, b, warm) for a, b in zip(CLAY, GOLD)]
    dark = [mix(a, b, warm) for a, b in zip(FAR, GOLD)]
    ch = At(chest[0], chest[1], chest[4])
    paint_arm(c, ch(-chest[2] * 0.75, chest[3] * 0.3), far, dark, 6 * k, bend[1])
    paint_body(c, hips, belly, chest, sag, tones, seam or tones[0], k)
    paint_arm(c, ch(chest[2] * 0.6, chest[3] * 0.35), near, tones, 7 * k, bend[0])
    if hat is not None:
        hx, hy = At(head[0], head[1], head[4])(head[2] * 0.09 + hat[0], -head[3] * 1.24 - 5 + hat[1])  # a little air under it, or it reads as hair
    m = paint_head(c, head, eye, look, mouth, gape, sag, tones, seam or tones[0])
    if hat is not None:
        paint_cloud(c, hx, hy, ang=head[4] * 0.6 + hat[2], wob=wob)
    return m


def breath(c: Canvas, x: float, y: float, t: float) -> None:
    """A sigh rolling away in front (t 0..1). It starts clear of the face: a white bead on a cheek would read as a tear."""
    for dx, dy, r in ((0, 0, 4.4), (-7, 2.5, 3.2), (-12, 1, 2)):
        c.solid(ball(x + dx * (1 + 0.2 * t) - 4 * t, y + dy + 2 * t, r * (1 - 0.4 * t)), SMOKE, SMOKE_EDGE, bands=(0.1, 0.35, 0.7), seam=False)


def standing(s: float) -> dict:
    """The resting heap; `s` 0 is heaved up, 1 is sunk as low as it goes."""
    return dict(
        hips=(67, 110 + s, 42 + 3 * s, 12 - s, 0),
        belly=(67, 95 + 4 * s, 35 + 3 * s, 15 - 1.5 * s, 0),
        chest=(65, 85 + 6.5 * s, 30 + 3.5 * s, 16 - 1.5 * s, 0),
        head=(61 - s, 69 + 10 * s, 25 + 2.5 * s, 18 - 2 * s, 0.03 + 0.05 * s),
        near=(93 + 3 * s, 109 + 3 * s),
        far=(29 - 2 * s, 110 + 3 * s),
        sag=s,
    )


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        # It sinks lower and lower, sighs at the bottom, then heaves itself back up.
        s = (0.0, 0.16, 0.42, 0.7, 0.92, 1.0, 0.72, 0.26)[f]
        lag = (-0.5, 0.0, 0.4, 0.6, 0.4, 0.0, 1.2, 0.6)[f]  # the cloud follows a beat behind
        eye = 'droop' if f in (4, 5) else 'heavy'
        m = paint_slump(c, **standing(s), eye=eye, mouth='sigh' if f in (4, 5) else 'frown', gape=0.6 if f == 4 else 0.2,
                        hat=(0, -lag, 0.05 * math.sin(f / n * math.tau)), wob=f / n)
        if f in (5, 6):
            breath(c, 24, 91, (0.0, 0.8)[f - 5])
    elif state == 'attack':
        paint_slump(c, **ATTACK[f], wob=f / n)
        if f == 4:
            thud(c)
        elif f == 5:
            ground_dust(c, 60, 52)
    elif state == 'hurt':
        s = (0.1, 0.65, 0.5, 0.25)[f]
        push = (9, 11, 6, 2)[f]
        p = standing(s)
        for part, k in (('hips', 0.25), ('belly', 0.6), ('chest', 0.9), ('head', 1.25)):
            x, y, rx, ry, ang = p[part]
            p[part] = (x + push * k, y, rx, ry, ang - push * 0.018 * (part == 'head'))
        paint_slump(c, **p, eye='shut', mouth='moan' if f < 2 else 'frown', gape=(0.7, 0.4, 0, 0)[f],
                    hat=((5, -3, -0.25), (6, -2, -0.3), (3, -1, -0.15), (1, 0, 0))[f], wob=f / n)
    else:
        death(c, f)
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


# Sink and plant the hands; haul up; tower, wobbling backwards; topple; THUD; jiggle; gather; rest.
ATTACK = (
    dict(hips=(70, 112, 45, 9, 0), belly=(70, 100, 39, 13, 0), chest=(69, 94, 34, 14, 0), head=(65, 83, 28, 15.5, 0.06),
         near=(100, 113), far=(29, 113), sag=1.0, eye='shut'),
    dict(hips=(71, 111, 38, 11, 0), belly=(72, 92, 30, 18, 0), chest=(73, 75, 27, 20, -0.04), head=(71, 56, 23.5, 18.5, -0.06),
         near=(100, 99), far=(38, 100), sag=0.3, eye='heavy', mouth='moan', gape=0.2, hat=(0, 1, 0)),
    dict(hips=(72, 111, 35, 11, 0), belly=(76, 89, 27, 21, -0.08), chest=(80, 69, 24, 22, -0.14), head=(82, 47, 21.5, 19, -0.22),
         near=(110, 66), far=(48, 62), sag=0.0, eye='wide', look=(-0.5, 0.5), mouth='moan', gape=0.6, hat=(1, 3, -0.05), bend=(3, -2)),
    dict(hips=(78, 110, 33, 11, 0), belly=(70, 94, 29, 21, 0.3), chest=(57, 79, 25, 21, 0.5), head=(42, 69, 23, 18, 0.42),
         near=(44, 99), far=(13, 87), sag=0.0, eye='wide', look=(-0.6, 0.6), mouth='moan', gape=0.9, hat=(3, 0, -0.35), bend=(-3, -2)),
    dict(hips=(86, 112, 34, 9, 0), belly=(76, 109, 38, 13, 0), chest=(62, 107, 36, 14, 0), head=(43, 103, 28, 14, 0.1),
         near=(54, 114), far=(11, 113), sag=0.0, eye='shut', mouth='moan', gape=0.4, hat=(3, -2, 0.12), bend=(-3, 2)),
    dict(hips=(84, 110, 33, 12, 0), belly=(75, 104, 34, 18, 0), chest=(62, 101, 31, 18, 0), head=(46, 95, 25, 17.5, 0.05),
         near=(60, 113), far=(16, 113), sag=0.0, eye='droop', hat=(1, 0, -0.1), bend=(-2, 2)),
    dict(hips=(75, 111, 41, 11, 0), belly=(71, 102, 36, 15, 0), chest=(65, 93, 32, 15, 0.05), head=(56, 82, 26.5, 16.5, 0.1),
         near=(86, 113), far=(23, 113), sag=0.8, eye='droop', hat=(0, 1, 0.04)),
    dict(standing(0.45), eye='heavy'),
)


def thud(c: Canvas) -> None:
    """The flop landing: dust rolls out both ways, sparks where the hands hit."""
    for side in (-1, 1):
        for d, up, r in ((50, 15, 3), (56, 5.5, 5.2), (58.5, 19, 2.2), (47, 6, 4)):
            c.solid(ball(64 + side * d, GY - up, r), SMOKE, SMOKE_EDGE, bands=(0.1, 0.35, 0.7), seam=False)
    for x, y, big in ((9, GY - 31, True), (17, GY - 39, False), (5, GY - 42, False), (117, GY - 32, True)):
        spark(c, x, y, big=big)


def glow(c: Canvas, x: float, y: float, r: float, turn: float = 0.0) -> None:
    """The spark of light: a small round heart with four long rays and four short ones."""
    star = []
    for i in range(16):
        a = i / 16 * math.tau + turn
        d = r * (2.5 if i % 4 == 0 else 1.55 if i % 4 == 2 else 0.85)
        star.append((x + 0.5 + math.cos(a) * d, y + 0.5 + math.sin(a) * d))
    c.put(poly(star), GOLD[2], GOLD[0])
    c.put(fine(ball(x + 0.5, y + 0.5, r)), GOLD[3], GOLD[0])
    c.put(fine(ball(x + 0.5, y + 0.5, r * 0.6)), GOLD[4], GOLD[0])


def crumbs(c: Canvas, x: float, k: float) -> None:
    """The last of the clay, dropping off and shrinking away."""
    for i, (d, up) in enumerate(((-22, 16), (-13, 26), (14, 24), (23, 14))):
        r = (3.4 - 0.4 * (i % 2)) * (1 - k)
        if r > 0.9:
            c.solid(grounded(ball(x + d * (0.8 + 0.6 * k), GY - 3 - up * (1 - k), r)), CLAY, EDGE, seam=False)


def death(c: Canvas, f: int) -> None:
    """The cloud clears, light comes up through the clay, it perks up, and is a spark."""
    if f < 3:
        s = (0.8, 0.45, 0.0)[f]
        p = standing(s)
        paint_slump(c, **p, eye=('droop', 'heavy', 'bright')[f], look=(-0.2, -0.6), mouth=('frown', 'sigh', 'smile')[f],
                    hat=None, seam=(None, GOLD[1], GOLD[3])[f])
        paint_cloud(c, 63, (43, 34, 28)[f], thin=(0.1, 0.45, 0.75)[f])
        return
    if f < 5:  # smaller, upright and round: the weight has gone
        k = (0.72, 0.5)[f - 3]
        lift = (0, 9)[f - 3]
        def small(x, y, rx, ry):
            return (64 + (x - 64) * k, GY - (GY - y) * k - lift, rx * k, ry * k, 0)
        paint_slump(c, hips=small(66, 107, 28, 13), belly=small(66, 94, 29, 19), chest=small(65, 79, 28, 20), head=small(62, 62, 26, 20),
                    near=small(100, (76, 56)[f - 3], 1, 1)[:2], far=small(28, (78, 58)[f - 3], 1, 1)[:2],
                    k=k, sag=0, eye='bright', look=(-0.3, -0.3), mouth='smile', hat=None, warm=1.0)
        crumbs(c, 64, (0.1, 0.5)[f - 3])
        return
    glow(c, 64, (84, 72, 62)[f - 5], (8, 5, 2)[f - 5])
