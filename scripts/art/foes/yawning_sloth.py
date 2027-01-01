"""
Yawning Sloth (laziness and not caring): a shaggy brown sloth slumped over a big lumpy teal pillow that it
will not let go of, one eye open at most. It is not sad, it just cannot be bothered: it has sat still
for so long that a sprout is growing on its head. It topples onto the hero pillow first, and its
extra moves are a crawl on its long arms (`move`), rolling up behind the pillow (`guard`) and a yawn that
sends out a sleepy cloud (`trick`). Painted by paint_foes.py (`yawning-sloth`); AI-drafted, needs human review.

Every frame is one call of `paint_sloth`: where the body, head, pillow, hands and foot are, in cell
pixels. `At` turns points given in a part's own coordinates (left is -x, up is -y) into cell points.
"""

from __future__ import annotations

import math

from PIL import Image

from foe_engine import GY, Canvas, Surf, curve, fine, flash, hexc, noise, poly, polyline, ramp, spline, tube, union
from paint_foes import FRAMES, SMOKE, SMOKE_EDGE, spark

FUR = ramp('4a2c1c', '6e432a', '94603a', 'b98352', 'd9ab74')
FAR = ramp('3c2418', '54331f', '6e432a', '845434', '94603a')  # the limbs on the far side
CREAM = ramp('b08a5e', 'd8b684', 'f0d8a8', 'fbecc8', 'fff8e4')
MASK = ramp('3a2014', '55311f', '6e432a')
EDGE = hexc('24140e')
CLAW = ramp('8c7a60', 'cfbf9c', 'f4ead0')
NOSE = ramp('1e1216', '3c262a', '8a6a6c')
EYE = (hexc('fff6d8'), hexc('e8a53a'), hexc('1a1010'))
MAW = ramp('561828', '8a2c3c')
TONGUE = ramp('d8626e', 'f2949a')
TEAL = ramp('1f4c56', '2f6b74', '4a8f94', '74b3b0', 'a9d6cc')
STRIPE = ramp('6d8f8c', '9dbdb2', 'd3e2cf', 'eef4e0', 'ffffff')
TEAL_EDGE = hexc('12303a')
LEAF = ramp('3f7a2c', '74b43c', 'b4de62')
LEAF_EDGE = hexc('1f3d1a')
BUBBLE = ramp('8fc4e0', 'c4e6f4', 'ffffff')
BUBBLE_EDGE = hexc('4a7fa8')
DREAM = ramp('6a62a8', '9890d0', 'c2bcec', 'e4e0fa', 'ffffff')  # the sleepy cloud
DREAM_EDGE = hexc('443e7c')
FEATHER = ramp('b4c4cc', 'f2f6f4')

FLOOR = GY - 1  # the lowest row of paint; the outline goes under it

Pt = tuple[float, float]


class At:
    """A place to hang parts: a centre and a turn (positive tips the left side down)."""

    def __init__(self, x: float, y: float, ang: float = 0.0) -> None:
        self.x, self.y, self.ang = x, y, ang
        self.c, self.s = math.cos(ang), math.sin(ang)

    def __call__(self, u: float, v: float) -> Pt:
        return (self.x + u * self.c + v * self.s, self.y - u * self.s + v * self.c)

    def back(self, x: float, y: float) -> Pt:
        dx, dy = x - self.x, y - self.y
        return (dx * self.c - dy * self.s, dx * self.s + dy * self.c)


def egg(at: At, u: float, v: float, rx: float, ry: float, shag: float = 0.0, clumps: float = 2.6) -> Surf:
    """
    An ellipse that turns with `at`, lit like a ball and cut flat by the floor. `shag` (pixels) makes
    its rim hang in clumps of fur that point away from the crown, and ruffles the shading the same way.
    """
    cx, cy = at(u, v)
    r = max(rx, ry) + shag
    out: Surf = {}
    for y in range(int(cy - r) - 1, min(FLOOR, int(cy + r) + 2)):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            du, dv = At(cx, cy, at.ang).back(x + 0.5, y + 0.5)
            a, b = du / rx, dv / ry
            q = math.hypot(a, b)
            rim = 1.0
            if shag:
                th = math.atan2(b, abs(a)) + math.pi / 2  # 0 at the crown, pi at the bottom
                rim += shag / max(rx, ry) * ((th * clumps + (0.35 if a > 0 else 0)) % 1.0) * min(1.0, th * 1.1)
            if q > rim:
                continue
            a, b = a / rim, b / rim
            nz = math.sqrt(max(0.0, 1 - a * a - b * b))
            if shag:  # ragged steps between the tones
                b += 0.2 * (abs((du / 6.5) % 2 - 1) - 0.5)
            out[(x, y)] = (min(rx, ry) * nz, a * at.c + b * at.s, -a * at.s + b * at.c, nz, du, dv)
    return out


def tufts(px: int, py: int, tone: int, du: float, dv: float, tones: list, salt: int):
    """Loose locks of hair: short V marks scattered over the fur."""
    col = math.floor(du / 8)
    w = abs(du / 8 - col - 0.5) * 2
    v = dv + (4 if col % 2 else 0) + 3.5 * w
    row = math.floor(v / 10)
    if noise(col + 20, row + 20, salt) < 0.42:
        return None
    m = v - row * 10
    if m < 1.3 and w < 0.85:
        return tones[max(0, tone - 1)]
    return None


def fur(c: Canvas, surf: Surf, tones: list, salt: int = 1, lift: float = 0.06, seam=True) -> set:
    return c.solid(surf, tones, EDGE, lift=lift, seam=seam, pick=lambda x, y, t, s, u: tufts(x, y, t, s, u, tones, salt))


def floored(surf: Surf) -> Surf:
    return {p: v for p, v in surf.items() if p[1] < FLOOR}


def claws(c: Canvas, x: float, y: float, ang: float, curl: float = 0.5, n: int = 3, size: float = 1.0, spread: float = 3.2) -> None:
    """Three long blunt hooks from a hand at (x, y), pointing along `ang` and bending by `curl`."""
    for i in range(n):
        o = (i - (n - 1) / 2) * spread
        px, py = x - math.sin(ang) * o, y + math.cos(ang) * o
        pts = [(px, py, 2.1 * size)]
        a = ang
        for step, r in ((4.2, 2.0), (4.0, 1.6), (3.2, 1.0)):
            px, py = px + math.cos(a) * step * size, py + math.sin(a) * step * size
            a += curl
            pts.append((px, py, r * size))
        c.solid(floored(tube(pts, smooth=3)), CLAW, EDGE, bands=(0.25, 0.62))


def limb(c: Canvas, pts: list[tuple[float, float, float]], tones: list, hair: float = 4.0, salt: int = 1) -> None:
    """A long furry arm or leg through (x, y, r) points, with locks hanging off its underside."""
    parts = [tube(pts, smooth=5)]
    path = spline(pts, 5)
    gone = 4.0
    for (x1, y1, r1), (x2, y2, _) in zip(path, path[1:]):
        gone += math.hypot(x2 - x1, y2 - y1)
        if gone > 6.5 and hair:
            gone = 0.0
            parts.append(tube([(x1, y1 + r1 * 0.3, r1 * 0.75), (x1 + 1.5, y1 + r1 + hair, 0.5)], smooth=0))
    surf = {p: (v[0], v[1], v[2], v[3], p[0], p[1]) for p, v in floored(union(*parts)).items()}
    fur(c, surf, tones, salt, lift=0.1)


def paint_pillow(c: Canvas, x: float, y: float, ang: float = 0.0, sx: float = 1.0, sy: float = 1.0, dent: float = 0.0) -> None:
    """
    A fat square pillow with pinched corners and pale ticking stripes. `dent` presses
    its top down in the middle, where a chin lies.
    """
    P = At(x, y, ang)
    w, h = 21.0 * sx, 20.0 * sy
    surf: Surf = {}
    r = int(math.hypot(w, h)) + 3
    for py in range(int(y) - r, min(FLOOR, int(y) + r)):
        for px in range(int(x) - r, int(x) + r):
            u, v = P.back(px + 0.5, py + 0.5)
            a, b = u / w, v / h
            # Each side bows in toward its middle, so the corners stick out like ears.
            wa = 0.9 + 0.12 * b * b + 0.03 * math.sin(b * 5 + 1)
            hb = 0.88 + 0.14 * a * a + 0.03 * math.sin(a * 6)
            if b < 0:
                hb -= dent * max(0.0, 1 - (a - 0.15) ** 2 * 2.2)
            a, b = a / wa, b / hb
            if abs(a) > 1 or abs(b) > 1 or (abs(a) ** 9 + abs(b) ** 9) > 1.25:
                continue
            na, nb = a * abs(a) ** 1.2 * 0.92, b * abs(b) ** 1.2 * 0.92
            na += 0.14 * math.sin(a * 5.5 + b * 2)  # lumps in the stuffing
            nb += 0.14 * math.sin(b * 5 - a * 2.5 + 0.7)
            nz = math.sqrt(max(0.05, 1 - na * na - nb * nb))
            surf[(px, py)] = (10 * nz, na * P.c + nb * P.s, -na * P.s + nb * P.c, nz, a, b)

    def ticking(px: int, py: int, tone: int, a: float, b: float):
        if max(abs(a), abs(b)) > 0.95:
            return TEAL[max(0, tone - 2)]
        if 0.3 < abs(a + 0.04 * math.sin(b * 4)) < 0.46:
            return STRIPE[tone]
        return None

    c.solid(surf, TEAL, TEAL_EDGE, pick=ticking, lift=0.05)


def paint_sprout(c: Canvas, x: float, y: float, sway: float) -> None:
    """It has not moved in so long that something has taken root."""
    tx, ty = x + sway * 4, y - 7
    c.put(curve([(x, y + 1), (x + sway, y - 4), (tx, ty)]), LEAF[0], LEAF_EDGE)
    for side in (-1, 1):
        d = At(tx + side * 4, ty - 1.6 + sway * side * 1.6, -side * 0.45)
        leaf = egg(d, 0, 0, 4.4, 2.5)
        c.solid(leaf, LEAF, LEAF_EDGE, bands=(0.2, 0.72), lift=0.1)


def paint_eye(c: Canvas, H: At, u: float, v: float, r: float, openness: float, look: float, squeeze: bool) -> None:
    """One eye in its dark patch: shut in a contented curve, or open by `openness` under a heavy lid."""
    x, y = H(u, v)
    if squeeze:  # screwed tight
        side = 1 if u > -6 else -1
        for dv in (-2.4, 2.4):
            c.put(polyline([H(u + side * r, v + dv), H(u - side * r * 0.8, v)]), CREAM[3])
        return
    if openness <= 0:
        pts = curve([H(u - r, v - 0.4), H(u, v + 2.0), H(u + r, v - 0.4)])
        c.put(pts, CREAM[2])
        return
    white = egg(H, u, v, r, r)
    cut = v - r + 2 * r * (1 - openness)
    shown = [p for p in white if H.back(p[0] + 0.5, p[1] + 0.5)[1] > cut]
    c.put(fine(white), FUR[3], EDGE)
    c.put(fine(shown), EYE[0], EDGE)
    iris = egg(H, u + look * r * 0.35, v + r * 0.28, r * 0.68, r * 0.68)
    c.put(fine(p for p in iris if p in set(shown)), EYE[1], EDGE)
    pupil = egg(H, u + look * r * 0.4, v + r * 0.3, r * 0.4, r * 0.42)
    c.put(fine(p for p in pupil if p in set(shown)), EYE[2], EDGE)
    c.put(fine(p for p in white if p not in shown and (p[0], p[1] + 1) in shown), EDGE, EDGE)


def paint_head(c: Canvas, x: float, y: float, ang: float, near: float, far: float, yawn: float, squeeze: bool, look: float, sway: float, grimace: bool) -> At:
    """The head, looking left. `near` and `far` open the eyes; `yawn` opens the mouth (0..1). Returns its place."""
    H = At(x, y, ang)
    paint_sprout(c, *H(5, -16), sway)
    drop = 11 * yawn
    parts = [egg(H, 0, 0, 20.5, 17.5, shag=4.5, clumps=2.9)]
    if yawn > 0:
        parts.append(egg(H, -5, 5 + drop * 0.6, 15, 12 + drop * 0.45, shag=2.5, clumps=3.0))
    skull = fur(c, union(*parts), FUR, salt=3, seam=EDGE)

    def on(surf) -> set:
        return fine(p for p in surf if p in skull)

    # The pale face, pushed toward the hero.
    face_ry = 12.5 + drop * 0.62
    face = {p: v for p, v in egg(H, -5.5, 2.2 + drop * 0.55, 15.2, face_ry).items() if p in skull}
    c.solid(face, CREAM, EDGE, lift=0.16, seam=False)
    # The dark mask: a patch round each eye, drooping outward.
    lift = 2.5 * yawn
    for pts in ([(1.5, -1.5 - lift, 5.3), (8, 2 - lift, 4.4), (14, 7, 2.4)], [(-13, -1.5 - lift, 4.5), (-17, 1.5 - lift, 3.6), (-20, 6, 2)]):
        patch = tube([(*H(u, v), r) for u, v, r in pts], smooth=4)
        c.solid({p: v for p, v in patch.items() if p in skull}, MASK, EDGE, bands=(0.62, 2), seam=False)
    paint_eye(c, H, 1.5, -1.6 - lift, 3.9, near, look, squeeze)
    paint_eye(c, H, -13, -1.6 - lift, 3.2, far, look, squeeze)

    ny = 3.6 - lift * 1.1  # nose
    if yawn > 0:
        ry = 2.5 + drop * 0.78
        m = (-7.2, 7.5 + drop * 0.62)
        maw = on(egg(H, m[0], m[1], 5.5 + 4.5 * yawn, ry))
        c.put(maw, MAW[0], EDGE)
        c.put(on(p for p in egg(H, m[0] + 1.5, m[1] + 1, 4.5 + 3.8 * yawn, ry) if p in maw), MAW[1], EDGE)
        c.put(on(p for p in egg(H, m[0], m[1] + ry * 0.75, 4 + 3.6 * yawn, ry * 0.55) if p in maw), TONGUE[0], EDGE)
        c.put(on(p for p in egg(H, m[0] - 1, m[1] + ry * 0.8, 2 + 2.2 * yawn, ry * 0.34) if p in maw), TONGUE[1], EDGE)
        if yawn > 0.45:  # two blunt pegs for teeth
            for u in (-4.6, 2.2):
                t = H(m[0] + u, m[1] - ry + 1.4)
                c.put(on(p for p in egg(At(*t), 0.5, 0.6, 1.7, 2.4) if p in maw), CLAW[2], EDGE)
        c.put(fine(p for p in maw if any(q not in maw for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)))), EDGE)
    elif grimace:
        c.put(curve([H(-14, 10.5), H(-10.5, 8.6), H(-7, 10.6), H(-3.5, 8.6), H(0.5, 10.5)]), EDGE)
    else:
        c.put(curve([H(-15.5, 7.6), H(-11, 9.8), H(-5, 10.2), H(1, 8.8), H(4.5, 6)]), EDGE)
    c.solid(egg(H, -8, ny, 4.6, 3.1), NOSE, EDGE, bands=(0.62, 0.93), seam=False)

    # A shaggy fringe hanging over the brow.
    for u, v, du, dv in ((9, -13, 3.5, 8), (-11, -12, -2.5, 6), (4, -14, 1, 7.5), (-5, -14.5, -1, 7)):
        a, b = H(u, v), H(u + du, v + dv)
        lock = tube([(*a, 4.6), (*b, 0.6)], smooth=0)
        c.solid({p: v for p, v in lock.items() if p in skull}, FUR, EDGE, lift=0.14, seam=FUR[1])
    return H


def paint_bubble(c: Canvas, H: At, r: float) -> None:
    """A snore bubble from the nose."""
    x, y = H(-12 - r * 0.8, 4.5 + r * 0.25)
    c.solid(egg(At(x, y), 0, 0, r, r), BUBBLE, BUBBLE_EDGE, bands=(0.35, 0.93), seam=BUBBLE_EDGE)
    if r > 3:
        c.put([(x + r * 0.4, y + r * 0.4)], BUBBLE[2])


def paint_sloth(
    c: Canvas,
    body: tuple = (82, 95, 0.1, 1.0, 1.0),
    head: tuple = (57, 62, 0.12),
    pillow: tuple = (43, 97, 0.06, 1.12, 1.1),
    hand: tuple = (39, 99, 2.9, 0.35),
    elbow: Pt = (64, 101),
    grip: tuple | None = (22, 84, 0.5, 0.5),
    reach: tuple | None = None,
    foot: tuple | None = (51, 113, 3.5),
    farfoot: tuple | None = None,
    shoulder: Pt = (-9, -12),
    near: float = 0.45,
    far: float = 0.0,
    yawn: float = 0.0,
    squeeze: bool = False,
    look: float = -0.7,
    sway: float = 0.0,
    bubble: float = 0.0,
    dent: float = 0.16,
    grimace: bool = False,
    tucked: bool = False,
) -> At:
    """
    `body` and `pillow` are (x, y, turn, width, height), `head` (x, y, turn). `hand` is the near hand with
    the way its claws point and curl, and `elbow` the bend of that arm. `grip` is the far hand hooked over
    the pillow's edge, `reach` the far arm stretched out instead (elbow x, y, then a hand). `foot` is
    the near hind foot and the way its claws point. `tucked` hides the head behind the pillow.
    Returns where the head is.
    """
    B = At(*body[:3])
    rx, ry = 25.5 * body[3], 28.0 * body[4]

    if farfoot:
        a = B(rx * 0.3, ry * 0.5)
        limb(c, [(*a, 7), (farfoot[0], farfoot[1], 5)], FAR, hair=0)
        claws(c, farfoot[0], farfoot[1], farfoot[2], 0.25, size=0.8)
    if reach:
        a = B(shoulder[0] - 3, shoulder[1])
        limb(c, [(*a, 6.5), (reach[0], reach[1], 6), (reach[2], reach[3], 5)], FAR, salt=5)
        claws(c, reach[2], reach[3], reach[4], reach[5], size=0.9)

    fur(c, egg(B, 0, 0, rx, ry, shag=5.0, clumps=3.4), FUR, salt=1)

    def draw_foot() -> None:
        if foot:
            a = B(-rx * 0.25, ry * 0.5)
            limb(c, [(*a, 9), ((a[0] + foot[0]) / 2, max(a[1], foot[1]) - 2, 7.5), (foot[0], foot[1], 5.6)], FUR, hair=0, salt=7)
            claws(c, foot[0] + math.cos(foot[2]) * 2, foot[1] + math.sin(foot[2]) * 2, foot[2], 0.3, size=0.9)

    def draw_head() -> At:
        H = paint_head(c, *head, near, far, yawn, squeeze, look, sway, grimace)
        if bubble > 0:
            paint_bubble(c, H, bubble)
        return H

    if tucked:
        H = draw_head()
        paint_pillow(c, *pillow, dent=dent)
        draw_foot()
    else:
        paint_pillow(c, *pillow, dent=dent)
        draw_foot()
        H = draw_head()
    if grip:  # the far hand comes round the edge
        c.solid(egg(At(grip[0], grip[1]), 0, 0, 5, 5), FAR, EDGE, lift=0.1)
        claws(c, *grip, size=0.85)
    a = B(*shoulder)
    limb(c, [(*a, 8), (*elbow, 7), (hand[0], hand[1], 5.4)], FUR, hair=2.5, salt=9)
    claws(c, hand[0] + math.cos(hand[2]) * 3, hand[1] + math.sin(hand[2]) * 3, hand[2], hand[3])
    return H


# ── Effects ────────────────────────────────────────────────────────────────────────────────────


def puff(c: Canvas, x: float, y: float, r: float) -> None:
    c.solid(egg(At(x, y), 0, 0, r, r), SMOKE, SMOKE_EDGE, bands=(0.1, 0.35, 0.7), seam=False)


def feather(c: Canvas, x: float, y: float, ang: float) -> None:
    """A bit of down out of the pillow."""
    F = At(x, y, ang)
    c.put(poly([F(-5, 1.5), F(-3, -2), F(1, -3.4), F(5, -2.6), F(4, 0.5), F(0, 2)]), FEATHER[1], TEAL_EDGE)
    c.put(curve([F(-6, 2.6), F(-1, 0), F(4, -1.8)]), FEATHER[0], TEAL_EDGE)


def dream_cloud(c: Canvas, x: float, y: float, k: float, thin: float = 0.0) -> None:
    """The sleepy cloud: soft lilac puffs, breaking up as `thin` goes to 1."""
    lumps = ((8, 3, 8), (-9, 4, 7.5), (0, 6, 8), (-4, -4, 9), (6, -5, 7.5))
    if thin:
        for i, (u, v, r) in enumerate(lumps):
            rr = r * k * (1 - thin) * (0.7 + 0.5 * noise(i, 4, 2))
            if rr > 1:
                c.solid(egg(At(x + u * k * (1 + thin), y + v * k * (1 + thin) - 3 * thin), 0, 0, rr, rr), DREAM, DREAM_EDGE, lift=0.12, seam=False)
        return
    c.solid(union(*[egg(At(x + u * k, y + v * k), 0, 0, r * k, r * k) for u, v, r in lumps]), DREAM, DREAM_EDGE, lift=0.12)


# ── The sheet ──────────────────────────────────────────────────────────────────────────────────

IDLE = (
    dict(),
    dict(head=(56, 63.5, 0.18), near=0.28, body=(82, 95.5, 0.11, 1.01, 0.985)),
    dict(head=(55, 66, 0.27), near=0.0, body=(81.5, 96, 0.13, 1.02, 0.97), pillow=(43, 97.5, 0.06, 1.14, 1.08), dent=0.24, bubble=2.2),
    dict(head=(54, 68, 0.34), near=0.0, body=(81.5, 96.5, 0.14, 1.03, 0.96), pillow=(43, 98, 0.06, 1.15, 1.06), dent=0.3, bubble=4.6),
    dict(head=(54, 68.5, 0.36), near=0.0, body=(81.5, 97, 0.14, 1.035, 0.95), pillow=(43, 98, 0.06, 1.15, 1.06), dent=0.3, bubble=6.8, sway=-0.2),
    dict(head=(60, 56, -0.14), near=1.0, body=(82, 93, 0.05, 0.97, 1.05), pillow=(43, 96, 0.06, 1.09, 1.14), dent=0.04, sway=0.9, look=-0.9),
    dict(head=(59, 58.5, -0.04), near=0.8, body=(82, 94, 0.07, 0.99, 1.02), dent=0.08, sway=-0.5, look=0.5),
    dict(head=(58, 60.5, 0.06), near=0.6, body=(82, 94.5, 0.09, 1.0, 1.01), dent=0.12, sway=0.25),
)

ATTACK = (
    dict(head=(59, 69, 0.25), near=0.3, hand=(39, 102, 2.9, 0.35), elbow=(64, 104), grip=(22, 89, 0.5, 0.5), body=(83, 99, 0.1, 1.08, 0.88), pillow=(44, 100, 0.06, 1.17, 0.98), dent=0.26),
    dict(head=(66, 50, -0.1), near=0.0, yawn=0.4, body=(83, 89, -0.02, 0.95, 1.12), pillow=(48, 91, -0.1, 1.1, 1.12), dent=0, hand=(44, 95, 2.9, 0.35), elbow=(67, 102), grip=(27, 80, 0.5, 0.5), foot=(58, 114, 3.3)),
    dict(head=(76, 38, -0.34), near=0.0, yawn=1.0, body=(84, 84, -0.14, 0.9, 1.28), pillow=(56, 82, -0.3, 1.1, 1.14), dent=0, hand=(53, 88, 2.8, 0.35), elbow=(75, 95), grip=(37, 74, 0.5, 0.5), foot=(70, 114, 3.3), sway=0.7),
    dict(head=(48, 48, 0.42), near=0.9, yawn=0.35, body=(73, 78, 0.62, 0.88, 1.3), pillow=(32, 76, 0.45, 1.12, 1.12), dent=0.05, hand=(30, 82, 2.6, 0.35), elbow=(52, 88), grip=(14, 65, 0.7, 0.5), foot=(82, 113, 3.2), farfoot=(98, 112, 3.2), sway=0.9),
    dict(head=(46, 84, 0.3), near=0.0, body=(79, 103, 1.3, 0.72, 1.24), pillow=(37, 108, 0.0, 1.42, 0.66), dent=0.3, hand=(24, 106, 2.6, 0.4), elbow=(48, 108), grip=None, foot=(106, 110, 0.5), sway=-0.9, squeeze=True),
    dict(head=(48, 78, 0.12), near=0.0, body=(79, 100, 1.15, 0.8, 1.2), pillow=(38, 104, 0.03, 1.26, 0.84), dent=0.2, hand=(26, 104, 2.6, 0.4), elbow=(50, 107), grip=None, foot=(105, 112, 0.3), sway=0.5, bubble=2.5),
    dict(head=(53, 71, 0.2), near=0.35, body=(81, 98, 0.6, 0.95, 1.06), pillow=(41, 100, 0.05, 1.18, 0.98), dent=0.16, hand=(33, 103, 2.8, 0.35), elbow=(58, 106), grip=(20, 89, 0.5, 0.5), foot=None),
    dict(head=(56, 65, 0.16), near=0.4, body=(82, 96, 0.22, 1.0, 1.0), pillow=(42, 98, 0.06, 1.14, 1.06)),
)

HURT = (
    dict(head=(70, 57, -0.34), body=(88, 94, -0.1, 0.96, 1.04), pillow=(51, 95, -0.12, 1.1, 1.12), hand=(46, 99, 2.9, 0.35), elbow=(71, 101), grip=(30, 82, 0.5, 0.5), foot=(60, 112, 3.9), yawn=0.3, squeeze=True, sway=0.9, dent=0),
    dict(head=(71, 62, -0.28), body=(89, 97, -0.1, 1.05, 0.95), pillow=(52, 97, -0.1, 1.14, 1.07), hand=(47, 101, 2.9, 0.35), elbow=(72, 103), grip=(31, 84, 0.5, 0.5), foot=(61, 113, 3.8), yawn=0.2, squeeze=True, sway=0.5, dent=0),
    dict(head=(65, 63, -0.06), body=(86, 96, 0.0, 1.04, 0.97), pillow=(48, 97, -0.03, 1.06, 1.1), hand=(42, 101, 2.9, 0.35), elbow=(68, 102), grip=(28, 84, 0.5, 0.5), foot=(56, 113, 3.7), squeeze=True, grimace=True, sway=-0.5, dent=0.08),
    dict(head=(60, 62, 0.06), body=(83, 95, 0.06, 1.01, 0.99), pillow=(45, 97, 0.03, 1.12, 1.1), hand=(40, 101, 2.9, 0.35), elbow=(65, 101), grip=(24, 84, 0.5, 0.5), foot=(52, 113, 3.6), near=0.6, sway=0.2, grimace=True),
)


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    if state == 'idle':
        paint_sloth(c, **IDLE[f])
        if f == 5:  # the bubble pops
            for a in range(5):
                x, y = 32 + math.cos(a * 1.26) * 7, 70 + math.sin(a * 1.26) * 7
                c.put([(x, y), (x + 1, y)], BUBBLE[1], BUBBLE_EDGE)
    elif state == 'attack':
        if f == 4:
            for x, up, r in ((6, 4, 4), (13, 10, 5), (7, 15, 3), (120, 4, 4), (114, 9, 5.5), (121, 15, 2.8)):
                puff(c, x, FLOOR - up, r)
        paint_sloth(c, **ATTACK[f])
        if f in (4, 5):
            for x, y, a in (((12, 88, 0.6), (20, 74, -0.5), (80, 66, 0.4)), ((9, 82, -0.4), (22, 64, 0.5), (84, 62, -0.3)))[f - 4]:
                feather(c, x, y, a)
        if f == 4:
            spark(c, 6, 90, True)
            spark(c, 24, 62, True)
    else:
        paint_sloth(c, **HURT[f])
        if f < 2:
            for x, y, a in (((28, 70, 0.6), (38, 58, -0.4)), ((21, 72, -0.3), (34, 52, 0.5)))[f]:
                feather(c, x, y, a)
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


def stroke(t: float) -> Pt:
    """One arm's crawl over t = 0..1: pull back along the floor, then swing forward. Returns (along -1..1, lift 0..1)."""
    t %= 1.0
    if t < 0.625:
        return (-1 + 2 * t / 0.625, 0.0)
    s = (t - 0.625) / 0.375
    return (math.cos(s * math.pi), math.sin(s * math.pi))


def move(f: int) -> Image.Image:
    """Flat on its belly, hauling itself along arm over arm, the pillow hooked on a hind foot behind."""
    c = Canvas()
    p = f / 8
    surge = math.sin(p * math.tau * 2)
    a, up = stroke(p)
    b, bup = stroke(p + 0.5)
    bx = 69 - surge
    nod = 0.5 - 0.5 * math.cos(p * math.tau)  # it nods off in the middle of every stride
    near_hand = (30 + 12.5 * a, 112 - 15 * up, 2.9 - 0.5 * up, 0.35)
    far_hand = (29 + 12.5 * b, 109 - 14 * bup, 2.9 - 0.5 * bup, 0.35)
    paint_pillow(c, 105 + 1.2 * math.sin(p * math.tau * 2 - 1.2), 106, -0.12 + 0.05 * math.sin(p * math.tau * 2 - 1.2), 0.88, 0.76)
    paint_crawler(c, bx, surge, near_hand, far_hand, nod)
    c.outline()
    return c.image()


def paint_crawler(c: Canvas, bx: float, surge: float, near_hand: tuple, far_hand: tuple, nod: float) -> None:
    B = At(bx, 103, 0.08)
    a = B(-16, -3)
    limb(c, [(*a, 7), ((a[0] + far_hand[0]) / 2, min(a[1], far_hand[1]) - 4, 6), (far_hand[0], far_hand[1], 5)], FAR, salt=5)
    claws(c, *far_hand, size=0.9)
    fur(c, egg(B, 0, 0, 29 + surge, 18 - surge * 0.6, shag=5, clumps=3.4), FUR, salt=1)
    foot = (96 + surge, 110)
    limb(c, [(*B(16, 5), 8.5), (foot[0], foot[1], 5.4)], FUR, hair=0, salt=7)
    claws(c, foot[0] + 2, foot[1] - 1, -0.3, 0.45, size=0.9)
    paint_head(c, bx - 24, 84 + 5 * nod, 0.05 + 0.26 * nod, 0.55 * (1 - nod * 1.25), 0.0, 0.0, False, -0.7, 0.45 * surge, False)
    a = B(-9, 0)
    limb(c, [(*a, 8), ((a[0] + near_hand[0]) / 2 + 3, min(a[1], near_hand[1]) + 4, 7), (near_hand[0], near_hand[1], 5.4)], FUR, salt=9)
    claws(c, near_hand[0] - 3, near_hand[1], near_hand[2], near_hand[3])


def guard(f: int) -> Image.Image:
    """Rolls into a ball behind its pillow, and snores there until the trouble has gone away."""
    c = Canvas()
    wrap = dict(tucked=True, dent=0.0)
    if 3 <= f <= 5:
        s, co = math.sin((f - 3) / 3 * math.tau), math.cos((f - 3) / 3 * math.tau)
        paint_sloth(c, body=(75, 91.5 - s * 0.6, 0.0, 1.2 + 0.012 * s, 1.07 + 0.025 * s), head=(59, 79 - 1.3 * s, 0.45), pillow=(41, 92, 0.04, 1.2, 1.32 + 0.015 * s),
                    hand=(36, 94, 2.9, 0.35), elbow=(64, 99), grip=(18, 77, 0.5, 0.5), foot=(55, 110, 3.7), sway=0.4 * co, **wrap)
        r = (3.4, 6.2, 4.8)[f - 3]  # the snore comes over the top
        c.solid(egg(At(40, 67 - r), 0, 0, r, r), BUBBLE, BUBBLE_EDGE, bands=(0.35, 0.93), seam=BUBBLE_EDGE)
    else:
        paint_sloth(c, **{
            0: dict(head=(56, 60, 0.0), near=0.9, pillow=(43, 95, 0.0, 1.13, 1.16), dent=0.05, sway=0.3),
            1: dict(body=(79, 94, 0.05, 1.08, 1.0), head=(58, 65, 0.2), near=0.5, pillow=(41, 92, -0.07, 1.15, 1.26), hand=(36, 94, 2.9, 0.35), elbow=(65, 101), grip=(19, 78, 0.5, 0.5), foot=(54, 111, 3.6), sway=0.7, **wrap),
            2: dict(body=(74, 94, 0.0, 1.24, 0.99), head=(59, 82, 0.45), pillow=(41, 94, 0.07, 1.24, 1.24), hand=(36, 96, 2.9, 0.35), elbow=(64, 101), grip=(18, 79, 0.5, 0.5), foot=(55, 111, 3.7), sway=-0.7, **wrap),
            6: dict(body=(77, 93, 0.02, 1.13, 1.03), head=(59, 65, 0.1), near=1.0, pillow=(41, 93, 0.04, 1.17, 1.25), hand=(36, 94, 2.9, 0.35), elbow=(65, 101), grip=(19, 78, 0.5, 0.5), foot=(54, 111, 3.6), look=-0.9, sway=0.4, **wrap),
            7: dict(body=(81, 95, 0.08, 1.02, 1.0), head=(57, 61, 0.08), near=0.6, pillow=(43, 96, 0.06, 1.13, 1.14), dent=0.1, sway=-0.2),
        }[f])
    c.outline()
    return c.image()


def trick(f: int) -> Image.Image:
    """An enormous yawn, and a slow cloud of sleepiness rolls out of it."""
    c = Canvas()
    def at(dx: float, **over) -> dict:
        """The sitting pose, moved along to leave room for the cloud."""
        base = dict(body=(82 + dx, 95, 0.08, 1, 1), pillow=(43 + dx, 97, 0.06, 1.12, 1.1), hand=(39 + dx, 99, 2.9, 0.35), elbow=(64 + dx, 101), grip=(22 + dx, 84, 0.5, 0.5), foot=(51 + dx, 113, 3.5))
        return {**base, **over}
    paint_sloth(c, **(
        at(2, head=(61, 60, 0.0), near=0.2, yawn=0.15),
        at(6, head=(69, 54, -0.2), near=0.0, yawn=0.5, body=(88, 93, 0.03, 0.97, 1.05), dent=0.05, sway=0.4),
        at(10, head=(77, 50, -0.42), near=0.0, yawn=1.0, body=(92, 92, -0.03, 0.96, 1.08), dent=0, sway=0.8),
        at(10, head=(69, 54, 0.0), near=0.0, yawn=1.15, body=(92, 94, 0.08, 1.0, 1.03), dent=0.05, sway=-0.4),
        at(10, head=(66, 57, 0.1), near=0.0, yawn=0.95, body=(91.5, 95, 0.12, 1.02, 1.0), sway=-0.9),
        at(8, head=(64, 60, 0.12), near=0.0, yawn=0.45, body=(90, 95, 0.12, 1.02, 0.99), sway=-0.3),
        at(5, head=(61, 63, 0.18), near=0.0, sway=0.2),
        at(2, head=(59, 62.5, 0.14), near=0.3),
    )[f])
    c.outline()
    if f == 3:
        dream_cloud(c, 38, 63, 0.55)
    elif f == 4:
        dream_cloud(c, 22, 63, 1.12)
    elif f == 5:
        dream_cloud(c, 21, 57, 1.1)
    elif f == 6:
        dream_cloud(c, 20, 52, 1.0, 0.3)
    elif f == 7:
        dream_cloud(c, 20, 48, 0.95, 0.62)
    c.outline()
    return c.image()


EXTRAS = {'move': move, 'guard': guard, 'trick': trick}
