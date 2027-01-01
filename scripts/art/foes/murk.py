"""
Murk (confusion and forgetting): a low, wide, rolling bank of grey-green fog with two round lantern eyes
glowing inside it, a little unfocused, as if it forgot what it was doing. It hugs the ground in soft
layers that trail off in wisps. It gathers itself up into a tall bank, rolls forward over the left and
spreads thin again. No mouth, no arms. Painted by paint_foes.py (`murk`); AI-drafted, needs human review.

The body is a stack of long flat bands of fog (`band`), each with a round nose on the left and a wisp for
a tail, lying around a dark hollow (`hollow`) where the eyes glow; the band above them is their brow and
the one below hides their feet. Swells travel along each band, a whole number per idle loop, and
neighbours slide opposite ways, so the layers roll over each other without a seam.
"""

from __future__ import annotations

import math

from PIL import Image

from foe_engine import Canvas, disc, fine, flash, hexc, ramp, spline, tube
from paint_foes import FRAMES

GROUND = 120
EDGE = hexc('2f403e')
#             shade     low       body      light     rim
BACK = ramp('5d7a73', '6c8b81', '7f9e91', '94b1a1', 'adc6b3')
MID = ramp('6f8f83', '86a596', '9dbaa8', 'b5cdb9', 'cfe1cd')
FRONT = ramp('82a192', '9cb9a6', 'b6cfba', 'cfe2cc', 'eef7e6')
DARK = ramp('36504e', '415e5a')  # the hollow
HALO = ramp('6b7455', 'a3935a', 'dcb962')
GLOW = ramp('f09a34', 'ffc552', 'ffe88e', 'fffbe2')
PUPIL = hexc('5a3320')

Pt = tuple[float, float]
Eye = tuple[float, float, float, dict]


def stroke(pts: list[Pt], thick: bool = False) -> list[Pt]:
    """An unbroken pixel line through the points, two pixels deep when thick."""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        out += [(math.floor(x0 + (x1 - x0) * i / n), math.floor(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]
    return out + ([(x, y + 1) for x, y in out] if thick else [])


def swirl(x: float, y: float, r: float) -> list[Pt]:
    """A curl of rolling fog: a line that runs in from the right, over the top, and winds up at (x, y)."""
    n = 26
    lead = [(x + r * 3.2, y - r * 0.55), (x + r * 1.6, y - r * 0.95)]
    return spline(lead + [(x - math.sin(i / n * 1.35 * math.tau) * r * (1 - 0.8 * i / n),
                           y - math.cos(i / n * 1.35 * math.tau) * r * (1 - 0.8 * i / n)) for i in range(0, n + 1, 2)], 4)


def wind(c: Canvas, pts: list, tones: list, curl: float = 1.0, lines: bool = True) -> set:
    """Paints a band of fog along (x, y, radius) points, with a curl in its nose and soft streaks along it."""
    surf = tube(pts, 8)
    flat = {p: v for p, v in surf.items() if p[1] < GROUND}
    shape = c.solid(flat, tones, EDGE, bands=(-0.01, 0.3, 0.62, 0.88), lift=0.06, seam=DARK[1])
    path = spline(pts, 8)
    if lines:  # two broken streaks, one above the other
        n = len(path)
        for a, b, off, tone in ((0.3, 0.52, 0.3, 1), (0.6, 0.8, 0.05, 1), (0.42, 0.66, -0.35, 4)):
            seg = [(x, y + off * r) for x, y, r in path[int(a * n):int(b * n)]]
            c.put(stroke(seg), tones[tone], EDGE, only=shape)
    if curl:
        x, y, r = path[6]
        c.put(stroke(swirl(x + 1, y + 0.5, r * 0.62 * curl)), tones[0], EDGE, only=shape)
    return shape


def band(x0: float, x1: float, y: float, r: float, t: float, way: int = 1, ph: float = 0.0, tip: float = 0.0,
         lean: float = 0.0) -> list:
    """
    The points of one flat band: nose at x0, wisp ending at x1, `tip` how far the wisp lifts, `lean` how
    far the nose drops. Its swells travel left (way 1) or right (-1).
    """
    out = []
    for i in range(13):
        k = i / 12
        a = (k * 3 + way * t + ph) * math.tau
        fat = (0.84, 0.98, 1.0)[i] if i < 3 else 1 - 0.97 * max(0.0, (k - 0.45) / 0.55) ** 1.5
        out.append((x0 + r * 0.8 + (x1 - x0 - r * 0.8) * k,
                    y + 0.9 * math.sin(a + 1) * (0.5 + k) - tip * max(0.0, k - 0.5) ** 2 * 4 + lean * (1 - k) ** 2,
                    max(0.7, r * fat * (1 + 0.13 * math.sin(a)))))
    return out


def hollow(c: Canvas, x: float, y: float, rx: float, ry: float) -> None:
    c.put(fine(p for p in disc(x, y, rx, ry) if p[1] < GROUND), DARK[0], EDGE)
    c.put(fine(p for p in disc(x, y + ry * 0.25, rx * 0.9, ry * 0.7) if p[1] < GROUND), DARK[1], EDGE)


def eye(c: Canvas, x: float, y: float, r: float, look: Pt = (0, 0), lid: float = 1.0, mode: str = 'open',
        right: bool = False, small: float = 1.0, glow: float = 1.0) -> None:
    """A round lantern glowing in the fog. `lid` is how far it is open; modes: open, shut, squeeze."""
    for k, tone in ((4.6, 0), (2.6, 1)):
        c.tint(disc(x, y, r + k * glow, (r + k * glow) * 0.95), HALO[tone])
    if mode == 'squeeze':
        d = -1 if right else 1
        c.tint(disc(x, y, r, r * 0.9), HALO[2])
        w, h = r * 0.9, r * 0.6
        c.put(stroke([(x - w * d, y - h), (x + w * 0.8 * d, y), (x - w * d, y + h)], True), PUPIL)
        return
    if mode == 'shut':
        c.tint(disc(x, y, r, r * 0.8), HALO[1])
        c.put(stroke(spline([(x - r, y), (x, y + r * 0.5), (x + r, y)]), True), PUPIL)
        return
    lamp = disc(x, y, r)
    c.put(disc(x, y, r + 1), GLOW[0])
    c.put(lamp, GLOW[1])
    c.put(disc(x, y, r * 0.84), GLOW[2])
    c.put(disc(x - r * 0.1, y - r * 0.1, r * 0.6), GLOW[3])
    pr = r * 0.34 * small
    c.put(fine(p for p in disc(x + look[0] * r * 0.5, y + look[1] * r * 0.5, pr, pr * 1.15) if p in lamp), PUPIL)
    cut = y - r + (1 - lid) * r * 1.9
    whole = disc(x, y, r + 1)
    if lid < 0.98:  # a soft lid of fog
        c.put(fine(p for p in whole if p[1] < cut), DARK[1])
        c.put(fine(p for p in whole if cut <= p[1] < cut + 1), PUPIL)


def bank(c: Canvas, t: float, eyes: list[Eye], dx: float = 0.0, lift: float = 1.0, squeeze: float = 0.0, arm=None) -> None:
    """The bank of fog at rest. `lift` raises it, `squeeze` draws its ends in, `arm(c)` paints something behind its front layer."""
    a, b = math.sin(t * math.tau), math.cos(t * math.tau)
    q = squeeze

    def y(v: float) -> float:
        return GROUND - (GROUND - v) * lift

    wind(c, band(34 + dx + 2.5 * b + q, 117 + dx - 3 * b - q, y(73), 9, t, -1, 0.2, 4), BACK, 0.9)
    wind(c, band(50 + dx, 121 + dx * 0.4 + 2 * a - q, y(94), 12, t, 1, 0.5, 3), BACK, 0)
    hollow(c, 53 + dx, y(93), 36 - q, 17 * lift)
    for x, ey, r, how in eyes:
        eye(c, x, ey, r, **how)
    wind(c, band(17 + dx - 2.5 * a + q, 99 + dx + 2 * a - q, y(75.5), 7.5, t, 1, 0.0, -3), MID)
    wind(c, band(12 + dx + 2 * a + q, 110 + dx * 0.6 - 2 * b - q, y(106), 7, t, -1, 0.35, 1), MID, 0.9)
    if arm:
        arm(c)
    wind(c, band(5 + dx + 1.5 * b + q, 122 + dx * 0.3 + a - q, 113.5, 8, t, 1, 0.6, 0), FRONT)


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    t = f / FRAMES[state]
    if state == 'idle':
        idle(c, f)
    elif state == 'attack':
        attack(c, f)
    else:
        hurt(c, f)
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


# The two eyes never quite agree on where to look, and never blink together.
LOOK_L = [(-0.7, 0.1), (-0.7, 0.2), (-0.4, 0.5), (0.0, 0.6), (0.3, 0.4), (0.3, 0.1), (-0.1, -0.2), (-0.5, -0.1)]
LOOK_R = [(0.1, -0.5), (0.4, -0.5), (0.7, -0.3), (0.7, 0.0), (0.5, 0.2), (0.0, 0.2), (-0.3, -0.1), (-0.2, -0.4)]
LID_L = (0.8, 0.8, 0.84, 0.86, 0.8, 0.45, 0.0, 0.5)
LID_R = (0.92, 0.5, 0.0, 0.55, 0.9, 0.95, 0.95, 0.95)


def drift(f: int) -> list[Eye]:
    a = f / 8 * math.tau
    out: list[Eye] = []
    for x, y, r, looks, lids, ph in ((36, 92.5, 7.6, LOOK_L, LID_L, 0.0), (62, 91, 9.2, LOOK_R, LID_R, 2.2)):
        how = dict(mode='shut') if lids[f] == 0 else dict(look=looks[f], lid=lids[f])
        out.append((x + 1.8 * math.sin(a + ph), y + 1.1 * math.cos(a + ph), r, how))
    return out


def idle(c: Canvas, f: int) -> None:
    bank(c, f / 8, drift(f))


def heap(c: Canvas, t: float, rows: list, hole: tuple, eyes: list[Eye]) -> None:
    """A gathered-up stack: rows of (x0, x1, y, r, tones, lean), the ones before None behind the eyes."""
    for i, row in enumerate(rows):
        if row is None:
            hollow(c, *hole)
            for x, y, r, how in eyes:
                eye(c, x, y, r, **how)
            continue
        x0, x1, y, r, tones, lean = row
        wind(c, band(x0, x1, y, r, t, 1 if i % 2 else -1, i * 0.27, 2, lean), tones)


def attack(c: Canvas, f: int) -> None:
    t = f / 8
    if f == 0:  # oh! it remembers what it was doing, and sinks
        how = dict(look=(-0.7, 0.0), lid=0.95)
        bank(c, t, [(38, 96, 7.4, how), (64, 95, 8.8, how)], 2, 0.92)
    elif f == 1:  # it draws itself in and up
        how = dict(look=(-0.6, 0.2), lid=0.62)
        heap(c, t, [(48, 112, 62, 10, BACK, 0), (62, 120, 84, 13, BACK, 0), (60, 121, 101, 11, BACK, 0), None,
                    (33, 106, 68, 8.5, MID, 0), (27, 116, 99, 9, MID, 0), (21, 121, 112, 9.5, FRONT, 0)],
             (69, 83, 32, 18), [(53, 84, 7.6, how), (78, 82, 9, how)])
    elif f == 2:  # one tall bank, leaning back
        how = dict(look=(-0.7, 0.3), lid=0.55)
        heap(c, t, [(62, 114, 31, 10, BACK, 0), (74, 121, 52, 14, BACK, 0), (72, 122, 74, 14, BACK, 0), (70, 122, 94, 12, BACK, 0), None,
                    (48, 110, 39, 9.5, MID, 0), (43, 116, 76, 10.5, MID, 0), (37, 119, 94, 10, MID, 0), (31, 121, 111, 10.5, FRONT, 0)],
             (80, 58, 31, 21), [(66, 58, 7.8, how), (92, 56, 9.2, how)])
    elif f == 3:  # it topples forward, top first
        how = dict(look=(-0.7, 0.3), small=0.85)
        heap(c, t, [(36, 104, 30, 10, BACK, 6), (58, 116, 50, 14, BACK, 0), (62, 120, 73, 14, BACK, 0), (64, 122, 94, 12, BACK, 0), None,
                    (14, 92, 37, 10, MID, 12), (30, 108, 77, 10.5, MID, 0), (33, 116, 95, 10, MID, 0), (28, 121, 111, 10.5, FRONT, 0)],
             (58, 58, 32, 21), [(42, 60, 8.2, how), (69, 56, 9.6, how)])
    elif f == 4:  # and rolls over everything on the left
        how = dict(look=(-0.7, 0.3), small=0.85)
        roll(c, 44, 80, [(35, 86, 8, how), (55, 76, 9.4, how)], t)
    elif f == 5:  # spread thin, and a little dizzy
        heap(c, t, [(26, 119, 96, 7, BACK, 0), None, (12, 108, 92, 4.5, MID, 0), (2, 123, 115, 5.5, FRONT, 0)],
             (50, 103, 39, 12), [(33, 103, 6.8, dict(look=(0.4, 0.3), lid=0.7)), (59, 102.5, 8, dict(look=(-0.4, -0.3), lid=0.6))])
    elif f == 6:
        bank(c, t, [(37, 99, 7, dict(mode='shut')), (63, 98, 8.4, dict(look=(0.5, -0.4), lid=0.65))], 0, 0.82, -1)
    else:
        bank(c, t, [(35, 94.5, 7.4, dict(look=(-0.3, -0.3), lid=0.7)), (61, 93, 8.8, dict(look=(0.2, -0.5), lid=0.92))], 0, 0.94)


def roll(c: Canvas, x: float, y: float, eyes: list[Eye], t: float) -> None:
    """The fog wound up into one great turning roll, with the rest of it dragged along behind."""
    wind(c, band(x + 8, 118, 84, 11, t, 1, 0.2, -5), BACK, 0)
    wind(c, band(x + 6, 122, 100, 11, t, -1, 0.5, 2), MID, 0)
    wind(c, band(x - 6, 124, 113, 7.5, t, 1, 0.0, 0), FRONT, 0)
    hollow(c, x, y, 29, 28)
    for ex, ey, er, how in eyes:
        eye(c, ex, ey, er, **how)
    # One long band wound round the eyes: it peels off in a wisp behind the top, runs over the top, down
    # the front and underneath, and ends inside. Where turns overlap, the outer one lies on top.
    n = 48
    path = []
    for i in range(n + 1):
        k = i / n
        a = -0.45 - k * 1.7 * math.tau
        d = 38 - 15 * k + 11 * max(0.0, 1 - k * 7) ** 1.5
        fat = min(1.0, k * 6 + 0.12) * min(1.0, (1 - k) * 3 + 0.1)
        path.append((x + math.cos(a) * d, y + math.sin(a) * d, 7.2 * fat))
    surf: dict = {}
    for i in range(n):
        for p, v in tube(path[i:i + 2], 0).items():
            old = surf.get(p)
            if p[1] < GROUND and (old is None or (i - old[4] < 14 and v[0] > old[0])):
                surf[p] = (*v[:4], i, v[5])
    shape = c.solid(surf, FRONT, EDGE, bands=(-0.01, 0.3, 0.62, 0.88), lift=0.06, seam=False,
                    pick=lambda px, py, tone, turn, u: FRONT[max(0, tone - 1)] if turn > 29 else None)
    c.put(fine((px, py) for (px, py), v in surf.items()
               if any(q not in surf and q in c.px or q in surf and v[4] - surf[q][4] >= 14
                      for q in ((px + 1, py), (px - 1, py), (px, py + 1), (px, py - 1)))), DARK[1], EDGE)
    for a, b, off, tone in ((5, 15, 0.35, 1), (9, 22, -0.25, 4), (19, 27, 0.3, 1), (28, 40, 0.1, 0)):  # streaks
        seg = [(px + (x - px) * off * pr / 30, py + (y - py) * off * pr / 30) for px, py, pr in path[a:b]]
        c.put(stroke(spline(seg, 6)), FRONT[tone], EDGE, only=shape)


def hurt(c: Canvas, f: int) -> None:
    sq = dict(mode='squeeze')
    rsq = dict(mode='squeeze', right=True)
    if f == 0:
        bank(c, 0.1, [(44, 90, 7.4, dict(small=0.6)), (70, 88, 8.8, dict(small=0.6))], 7, 1.1, 2)
    elif f == 1:
        bank(c, 0.35, [(44, 98, 7, sq), (70, 97, 8.4, rsq)], 6, 0.86)
    elif f == 2:
        bank(c, 0.6, [(42, 91, 7.6, sq), (68, 89.5, 9, rsq)], 5, 1.06, 3)
    else:
        bank(c, 0.85, [(38, 93, 7.4, dict(look=(0.5, 0.3), lid=0.6)), (64, 91.5, 8.8, dict(look=(-0.5, 0.3), lid=0.8))], 2, 1.0)


# ── Moves of its own ───────────────────────────────────────────────────────────────────────────


def move(f: int) -> Image.Image:
    """It rolls along: each layer in turn slides out ahead, and the one under it catches up."""
    c = Canvas()
    t = f / 8

    def go(ph: float) -> float:  # how far ahead this layer is; the top leads
        return -6.5 * math.sin((t - ph) * math.tau)

    up = 2.5 * math.cos((t - 0.1) * math.tau)
    wind(c, band(37 + go(0.05), 117 + go(0.2) * 0.6, 73 - up, 9, t, 1, 0.2, 5, 2), BACK, 0.9)
    wind(c, band(52 + go(0.2), 120 + go(0.35) * 0.4, 94 - up * 0.5, 12, t, 1, 0.5, 3), BACK, 0)
    x = 54 + go(0.14)
    hollow(c, x, 93 - up * 0.6, 35, 17)
    lids = (0.7, 0.7, 0.75, 0.8, 0.85, 0.85, 0.8, 0.75)[f]
    for dx, y, r, ph in ((-17, 93, 7.6, 0.0), (9, 91.5, 9.2, 0.12)):
        eye(c, x + dx, y - up * 0.6 + 1.2 * math.sin((t + ph) * math.tau), r, look=(-0.7, 0.25 * math.cos((t + ph) * math.tau)), lid=lids)
    wind(c, band(19 + go(0.0), 100 + go(0.15), 75.5 - up, 7.5, t, 1, 0.0, -3, 3 + up), MID)
    wind(c, band(16 + go(0.28), 111 + go(0.4) * 0.6, 106, 7, t, 1, 0.35, 1), MID, 0.9)
    wind(c, band(10 + go(0.42), 121 + go(0.55) * 0.3, 113.5, 8, t, 1, 0.6, 0), FRONT)
    c.outline()
    return c.image()


def tongue(c: Canvas, pts: list, t: float) -> None:
    """A long curl of fog reaching out of the bank: (x, y, radius) from its root to its tip."""
    wind(c, [(x, y, r * (1 + 0.07 * math.sin(i * 1.7 - t * math.tau))) for i, (x, y, r) in enumerate(pts)], FRONT, 0)


def trick(f: int) -> Image.Image:
    """It draws back and flicks one long curl of fog over the hero's head, then forgets why."""
    c = Canvas()
    t = f / 8
    back = (4, 11, 15, 13, 10, 10, 7, 3)[f]
    lift = (0.96, 1.0, 1.08, 1.04, 0.94, 0.94, 0.95, 0.98)[f]
    squeeze = (2, 8, 11, 9, 7, 6, 3, 1)[f]
    aim = dict(look=(-0.75, 0.0), lid=0.6)
    hit = dict(look=(-0.75, 0.2), small=0.85)
    left, right = (
        (dict(look=(-0.6, -0.2), lid=0.8), dict(look=(-0.6, -0.2), lid=0.95)), (aim, aim), (aim, {**aim, 'lid': 0.5}), (hit, hit), (hit, hit),
        (dict(look=(-0.6, 0.3), lid=0.8), dict(look=(-0.4, -0.3), lid=0.9)), (dict(look=(0.3, -0.5), lid=0.7), dict(mode='shut')),
        (dict(look=(0.2, 0.3), lid=0.75), dict(look=(-0.2, -0.4), lid=0.85)),
    )[f]
    y = GROUND - 27.5 * lift
    curl = (
        None,
        [(58, 110, 7), (46, 103, 7), (42, 93, 5), (48, 87, 3), (53, 90, 1.2)],
        [(66, 109, 8), (48, 104, 8.5), (33, 90, 7.5), (32, 71, 6), (43, 60, 4.5), (53, 64, 2.8), (52, 71, 1.2)],
        [(66, 109, 8), (47, 102, 8.5), (30, 84, 8), (22, 62, 7), (12, 50, 5), (4, 52, 2.6), (3, 58, 1.1)],
        [(68, 109, 8), (50, 103, 8.5), (35, 92, 8), (21, 88, 8), (10, 96, 7), (7, 108, 5), (14, 113, 3), (18, 108, 1.2)],
        [(66, 111, 8), (48, 109, 8), (32, 107, 7), (18, 111, 5), (8, 113, 2.6), (3, 109, 1.1)],
        [(58, 112, 7), (42, 111, 6.5), (27, 111, 4.6), (16, 108, 2), (13, 104, 1)],
        None,
    )[f]
    bank(c, t, [(37 + back + squeeze * 0.4, y, 7.5, left), (62 + back, y - 1.4, 9, right)], back, lift, squeeze,
         arm=(lambda canvas: tongue(canvas, curl, t)) if curl else None)
    c.outline()
    return c.image()


EXTRAS = {'move': move, 'trick': trick}
