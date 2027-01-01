"""
Creeping Dark: a tall wave of living night, its crest curling over to the left, with two pale eyes
and a few small stars inside it. Its edges fray into smoke curls. No mouth, arms or legs.

Painted as the guide for a smooth redraw, so poses and motion matter more than pixel detail. The body
is one tapered tube along an eight-point spine (foot to curling tip); every pose is a list of those
points plus the two eyes, and the smoke, strands and stars are placed along the spine, so they follow
the body through every pose.

Its second attack (`heavy`): it draws the light around it into the curl of its crest, then flings the curl
open to the left. The game draws the flying ball, which leaves from THROW.
"""

from __future__ import annotations

import math

from PIL import Image

from foe_engine import Canvas, disc, ease, flash, hexc, lerp, noise, ramp, spline, tube

GROUND = 120
EDGE = hexc('0b0720')
#              hollow    dark      body      strand    rim
T = ramp('17103a', '241a56', '352a78', '5546a6', '8f80dc')
HALO = ramp('4a48a0', '7c84dc')
EYE = ramp('b4c4ff', 'f2f6ff')
STAR = ramp('a9a4ea', 'f4f2ff')
LIGHT = ramp('f0b95a', 'ffe49a', 'fffbe6')

# A pose: eight spine points (x, y, radius) from the foot to the tip of the crest, then the far and the
# near eye (x, y, half width, half height, tilt: how far the inner corner drops).
Pose = tuple[list, list]
REST: Pose = (
    [(80, 120, 38), (80, 111, 28), (81, 96, 22), (78, 75, 20), (66, 54, 18), (46, 49, 12.5), (33, 61, 7.5), (37, 74, 2)],
    [(63, 72, 4.8, 4.2, 2.0), (78, 70, 6.2, 5.0, -2.4)],
)
GATHER: Pose = (  # it sinks and leans back before it rises
    [(77, 120, 40), (78, 112, 31), (82, 100, 24), (82, 83, 22), (71, 65, 19), (52, 60, 13), (38, 71, 7.8), (42, 83, 2)],
    [(66, 82, 4.8, 3.4, 2.2), (81, 80, 6.2, 4.0, -2.6)],
)
RISE: Pose = (
    [(79, 120, 36), (80, 110, 26), (84, 91, 20), (85, 66, 18.5), (74, 43, 17.5), (54, 36, 12.5), (40, 47, 7.8), (43, 60, 2)],
    [(70, 62, 5.0, 4.8, 2.2), (84, 60, 6.4, 5.6, -2.6)],
)
REAR: Pose = (  # as tall as it gets, the crest hanging over the hero
    [(78, 120, 34), (80, 109.5, 24), (85, 89.6, 18.5), (87, 63, 18), (76, 39.2, 18), (55, 30.7, 14), (38, 40.2, 9), (40, 55.4, 2.4)],
    [(71, 57.3, 5.2, 5.4, 2.4), (86, 55.4, 6.8, 6.2, -2.8)],
)
FALL: Pose = (  # toppling: the crest is already past its foot
    [(85, 120, 32), (86, 111, 24), (86, 95, 19.5), (79, 73, 20), (61, 57, 20.5), (40, 57, 18), (23, 74, 12), (20, 94, 4)],
    [(50, 68, 5.4, 5.0, 3.0), (66, 68, 6.8, 5.8, -1.8)],
)
CRASH: Pose = (  # broken on the ground, all its weight at the left
    [(99, 120, 23), (99, 113, 19), (96, 103, 15.5), (86, 93, 16.5), (70, 85, 20), (52, 88, 24), (39, 102, 20), (33, 116, 8)],
    [(46, 97, 5.4, 4.8, 3.2), (62, 92, 6.8, 5.6, -1.6)],
)
SPREAD: Pose = (  # flattened by its own weight
    [(99, 120, 24), (99, 114, 20), (95, 107, 15.5), (84, 101, 16), (67, 96, 18.5), (48, 98, 21), (34, 108, 15), (28, 118, 6)],
    [(43, 104, 5.4, 3.6, 2.8), (59, 100, 6.8, 4.4, -1.6)],
)
RECOVER: Pose = (
    [(86, 120, 38), (87, 112, 29), (88, 100, 22), (84, 82, 20), (70, 65, 18.5), (50, 63, 13), (35, 76, 8), (38, 89, 2)],
    [(66, 83, 4.8, 3.8, 2.4), (81, 81, 6.2, 4.6, -2.4)],
)
FLINCH: Pose = (  # knocked back, crest thrown up
    [(75, 120, 38), (77, 111, 29), (83, 97, 22), (87, 78, 19.5), (81, 57, 18), (63, 46, 13), (47, 53, 8), (47, 66, 2)],
    [(72, 74, 4.8, 1.5, -1.4), (87, 73, 6.0, 1.8, 1.6)],
)
BOWED: Pose = (  # the end: it stands, but its head is sinking
    [(80, 120, 38), (80, 111, 29), (82, 98, 22), (79, 80, 20), (67, 62, 18), (48, 60, 12.5), (35, 73, 7.5), (39, 86, 2)],
    [(64, 80, 4.8, 2.4, -1.4), (79, 78, 6.0, 2.8, 1.6)],
)

# Smoke curls: where along the spine (0..1), which side (1 the back, -1 the front), length, width.
LICKS = [
    (0.24, 1, 22, 5.0), (0.38, 1, 29, 6.4), (0.50, 1, 20, 4.8), (0.60, 1, 27, 6.2), (0.74, 1, 19, 4.8),
]
# Stars inside the body: along the spine, across it (-1..1), and whether it is one of the big ones.
STARS = [(0.10, -0.35, 1), (0.17, 0.35, 0), (0.24, -0.1, 0), (0.29, 0.5, 1), (0.34, -0.45, 0), (0.05, 0.3, 0), (0.62, 0.35, 0)]
# Where light breaks through as it dies, in the order the holes open.
HOLES = [(0.27, 0.15), (0.10, -0.4), (0.50, 0.35), (0.12, 0.45), (0.36, -0.3), (0.62, 0.0), (0.02, 0.0), (0.20, 0.7),
         (0.42, 0.1), (0.76, 0.0), (0.03, -0.75), (0.04, 0.75)]


def blend(a: Pose, b: Pose, t: float) -> Pose:
    return tuple([tuple(lerp(p, q, t) for p, q in zip(u, v)) for u, v in zip(m, n)] for m, n in zip(a, b))  # type: ignore[return-value]


def sway(pose: Pose, phase: float, amp: float = 1.0) -> Pose:
    """Breath running up the body, stronger toward the crest. `phase` 0..1 loops."""
    body, eyes = pose
    out = []
    for i, (x, y, r) in enumerate(body):
        k = (i / 7) ** 1.3 * amp
        a = (phase - i * 0.07) * math.tau
        out.append((x + math.sin(a) * 3.0 * k, y + math.cos(a) * 2.4 * k, r * (1 + 0.03 * amp * math.sin(a + 1.2))))
    dx, dy = out[3][0] - body[3][0], out[3][1] - body[3][1]
    return out, [(x + dx, y + dy, w, h, tilt) for (x, y, w, h, tilt) in eyes]


class Spine:
    """The body's centre line, to place things on it."""

    def __init__(self, body: list) -> None:
        self.path = spline(body, 8)

    def at(self, t: float, u: float = 0.0) -> tuple[float, float, float, float]:
        """The point `u` radii across the body (1 = its back) at `t`, and the outward direction there."""
        i = min(len(self.path) - 2, max(0, int(t * (len(self.path) - 1))))
        (x, y, r), (x2, y2, _) = self.path[i], self.path[i + 1]
        n = math.hypot(x2 - x, y2 - y) or 1
        nx, ny = -(y2 - y) / n, (x2 - x) / n
        return x + nx * r * u, y + ny * r * u, nx, ny


def sweep(body: list) -> dict:
    """The body's pixels: (outward x, outward y, how far along 0..1, how far across -1..1)."""
    path = spline(body, 12)
    n = len(path)
    normals = []
    for i in range(n):
        (x1, y1, _), (x2, y2, _) = path[max(0, i - 2)], path[min(n - 1, i + 2)]
        ln = math.hypot(x2 - x1, y2 - y1) or 1
        normals.append((-(y2 - y1) / ln, (x2 - x1) / ln))
    normals[0] = (1.0, 0.0)  # it stands flat on the ground
    out: dict = {}
    for i in range(n - 1):
        (x1, y1, r1), (x2, y2, r2) = path[i], path[i + 1]
        fine = max(3, int((math.hypot(x2 - x1, y2 - y1) + abs(r2 - r1)) * 5))
        for j in range(fine):
            t = j / fine
            x, y, r = lerp(x1, x2, t), lerp(y1, y2, t), max(0.8, lerp(r1, r2, t))
            nx, ny = lerp(normals[i][0], normals[i + 1][0], t), lerp(normals[i][1], normals[i + 1][1], t)
            m = max(3, int(r * 2.6))
            for q in range(-m, m + 1):
                u = q / m
                p = (int(math.floor(x + nx * r * u)), int(math.floor(y + ny * r * u)))
                if p[1] <= GROUND:
                    out[p] = (nx, ny, (i + t) / (n - 1), u)
    # Close the pinholes a fan of cross-sections can leave.
    for (x, y), v in list(out.items()):
        for ax, ay in ((1, 0), (0, 1)):
            q = (x + ax, y + ay)
            if q not in out and (x + 2 * ax, y + 2 * ay) in out:
                out[q] = v
    return out


def curl(c: Canvas, x: float, y: float, ang: float, length: float, w: float, bend: float, tones: list) -> None:
    """A smoke curl: a lick that leaves at `ang` and rolls up by `bend` radians toward its soft tip."""
    pts, a, n = [(x, y, w)], ang, 9
    for i in range(1, n + 1):
        x, y = x + math.cos(a) * length / n, y + math.sin(a) * length / n
        a += bend * i / 45
        pts.append((x, y, max(1.3, w * (1 - i / (n + 0.5)) ** 1.25)))
    surf = {p: v for p, v in tube(pts, 3).items() if p[1] <= GROUND}
    c.solid(surf, tones, EDGE, bands=(0.34, 0.72), seam=True)


def eye(c: Canvas, x: float, y: float, w: float, h: float, tilt: float) -> None:
    """A pale glowing almond with no pupil. Its top edge slants by `tilt`."""
    c.tint([p for p in disc(x, y + 0.5, w + 2.2, h + 1.7)], HALO[0])
    c.tint([p for p in disc(x, y + 0.5, w + 1.0, h + 0.6)], HALO[1])
    for px in range(int(x - w), int(x + w) + 1):
        q = (px + 0.5 - x) / w
        if abs(q) >= 1:
            continue
        mid = y + tilt * q * 0.8
        top, bot = mid - h * 0.62 * (1 - abs(q) ** 1.7), mid + h * (1 - abs(q) ** 1.6)
        cells = [(px, py) for py in range(int(round(top)), max(int(round(top)) + 1, int(round(bot))))]
        c.put(cells, EYE[1], EDGE)
        if h > 3 and len(cells) > 2:
            c.put(cells[-1:], EYE[0], EDGE)


def paint(c: Canvas, pose: Pose, phase: float, wild: float = 0.0, trail: float = 0.0, reach: float = 0.0,
          eyes: bool = True, thin: float = 1.0, hook: float = 1.0, stars: list = STARS, hollow: float = 0.84) -> Spine:
    """
    The whole creature. `phase` (0..1, loops) drives the strands and smoke, `wild` lengthens the smoke,
    `trail` swings it (radians, positive: blown back to the right and up), `reach` stretches the
    tendrils that creep along the ground, `thin` shrinks the smoke as it dies, and `hook` is the size of
    the curl at the tip of the crest. `hollow` is how far along the body its dark underside runs.
    """
    body, eyeballs = pose
    sp = Spine(body[:8])
    wob = phase * math.tau

    # Smoke fraying off the back, behind the body.
    for i, (t, side, ln, w) in enumerate(LICKS):
        x, y, nx, ny = sp.at(t, 0.74 * side)
        ang = math.atan2(ny * side - 0.55, nx * side + 0.35)  # off its back, but rising as smoke does
        ang += 0.16 * math.sin(wob - i * 1.1) - 0.35 + trail
        curl(c, x, y, ang, (ln + wild * 5 + 1.6 * math.sin(wob - i * 1.3)) * thin, w * (0.6 + 0.4 * thin), 3.5 + 0.5 * math.sin(wob - i * 1.1 - 0.8), T[1:4])
    # Tendrils that creep along the ground.
    fx, _, fr = body[0]
    for i, (side, ln, w) in enumerate(((-1, 13, 3.6), (1, 3, 2.6))):
        pull = 2.5 * math.sin(wob + i * 2.2) + (reach if side < 0 else 0)
        x0, x1 = fx + side * fr * 0.72, fx + side * (fr * 0.84 + ln + pull) * (0.7 + 0.3 * thin)
        tip = 4 + 1.4 * math.sin(wob + i * 2.2 - 0.9)
        surf = tube([(x0, GROUND - 3, w), (lerp(x0, x1, 0.55), GROUND - 2.4, w * 0.62), (x1, GROUND - 3.2, 1.7), (x1 + side * 1.5, GROUND - 2 - tip, 0.9)])
        c.solid({p: v for p, v in surf.items() if p[1] <= GROUND}, T[1:4], EDGE, bands=(0.4, 0.75), seam=False)

    # The crest ends in a curl that rolls back under itself.
    whole = body
    if hook > 0:
        (x, y, r), (x2, y2, _) = body[6], body[7]
        a, whole = math.atan2(y2 - y, x2 - x) + 0.35 + 0.1 * math.sin(wob - 5), body[:7]
        for i in range(1, 7):
            x, y = x + math.cos(a) * 4.6 * hook, y + math.sin(a) * 4.6 * hook
            a -= 0.38 + 0.13 * i + 0.04 * math.sin(wob - 5.5)
            whole = whole + [(x, y, max(1.4, r * (1 - i / 6.6)))]
    surf = sweep(whole)
    stretch = (len(whole) - 1) / 7
    for p, (nx, ny, k, u) in surf.items():
        k *= stretch
        # Strands of night running up the body and over into the crest.
        strand = (u * 2.3 + 0.2 * math.sin(k * 8 - wob) + k * 0.6) % 1.0
        tone = 1 if strand < 0.5 else 2
        if 0.70 < strand < 0.88 and u > -0.3:
            tone = 3
        if u < -0.3 and k < hollow:
            tone = 0 if u < -0.55 or strand < 0.5 else 1  # the hollow under the curl
        if u > 0.85 + 0.07 * math.sin(k * 23 - wob):
            tone = 4 if ny < 0.35 else 3  # moonlit rim along the back and over the crest
        elif u > 0.72:
            tone = 3 if strand > 0.3 else tone
        c.put([p], T[tone], EDGE)
    c.smooth(T, surf, 2)
    for i, (t, u, big) in enumerate(stars):
        x, y, _, _ = sp.at(t, u)
        x, y = int(x), int(y)
        glow = math.sin(wob + i * 2.4)
        c.tint([(x, y)], STAR[1])
        if big or glow > 0.55:
            c.tint([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)], STAR[0] if glow > -0.3 else T[3])
    if eyes:
        for e in eyeballs:
            eye(c, *e)
    return sp


def twinkle(c: Canvas, x: float, y: float, size: int) -> None:
    """A small light: a point, a cross, or a four-pointed star."""
    x, y = int(round(x)), int(round(y))
    if size >= 3:
        c.put([(x + d * s, y) for d in (2, 3) for s in (-1, 1)] + [(x, y + d * s) for d in (2, 3) for s in (-1, 1)], LIGHT[0])
    if size >= 2:
        c.put([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)], LIGHT[1])
    c.put([(x, y)], LIGHT[2])


def dying(f: int) -> Image.Image:
    """Lights open in it, one after another, until the dark is only shreds and then only light is left."""
    c = Canvas()
    pose = sway(blend(FLINCH, BOWED, ease((f + 1) / 3)), f / 8, 0.6)
    if f < 5:
        size, count = (2.4, 4.2, 6.2, 8.6, 11.5)[f], (3, 5, 8, 11, 12)[f]
        sp = paint(c, pose, f / 8, thin=(1, 1, 0.9, 0.75, 0.5)[f], eyes=f < 3)
        c.outline()
        eyes = {p for p, col in c.px.items() if col in EYE}
        spots = []
        for i, (t, u) in enumerate(HOLES[:count]):
            x, y, _, _ = sp.at(t, u)
            spots.append((x, y, size * (1 - 0.045 * i) * (0.85 + 0.3 * noise(i, 4, 1))))
        for p in list(c.px):
            if p in eyes:
                continue
            d = min(math.hypot(p[0] + 0.5 - x, p[1] + 0.5 - y) / r for x, y, r in spots)
            if d < 1.0:
                c.px[p] = LIGHT[2 if d < 0.55 else 1 if d < 0.82 else 0]
            elif d < 1.25:
                c.px[p] = T[4]
            elif f == 4:  # what is left of the dark is thin
                c.px[p] = T[min(3, T.index(c.px[p]) + 1)] if c.px[p] in T else T[1]
        return c.image()
    # Only light: the shape it filled, shrinking to a few small lights that rise.
    sp = Spine(pose[0])
    if f == 5:
        for t, u, ln, w in ((0.2, 0.9, 15, 3.4), (0.42, 1.0, 17, 3.6), (0.62, 1.0, 15, 3.4), (0.8, 0.9, 13, 3.0), (0.14, -0.9, 13, 3.0)):
            x, y, nx, ny = sp.at(t, u)  # the last wisps of dark, drifting off
            curl(c, x + nx * 2, y + ny * 2 - 2, math.atan2(ny - 0.6, nx), ln, w, 3.4 if u > 0 else -3.4, T[1:4])
    for i, (t, u) in enumerate(HOLES):
        x, y, _, _ = sp.at(t, u)
        up = (0, 7, 16)[f - 5] * (0.6 + 0.6 * noise(i, 7, 2))
        r = (8.5, 3.6, 0)[f - 5] * (1 - 0.04 * i) * (0.8 + 0.4 * noise(i, 4, 1))
        for grow, col in ((1.0, 0), (0.8, 1), (0.5, 2)):
            if r > 0:
                for p in disc(x, y - up, r * grow, r * grow):
                    if p[1] <= GROUND and (p not in c.px or c.px[p] not in LIGHT or LIGHT.index(c.px[p]) < col):
                        c.put([p], LIGHT[col])
        if f == 7 and i == 0:  # the light the dark could not beat
            c.put(disc(x, y - up, 3.4, 3.4), LIGHT[1])
            for d in range(-9, 10):
                c.put([(x + d, y - up), (x, y - up + d)], LIGHT[0 if abs(d) > 5 else 1])
            c.put(disc(x, y - up, 2.2, 2.2), LIGHT[2])
        elif f >= 6 and (f == 6 or i % 2 == 0):
            twinkle(c, x + 2 * math.sin(i * 2.1 + f), y - up - (0 if f == 7 else 7), 3 if i % 4 == 0 else 2)
    return c.image()


def frame(state: str, f: int) -> Image.Image:
    if state == 'death':
        return dying(f)
    c = Canvas()
    if state == 'idle':
        paint(c, sway(REST, f / 8), f / 8)
    elif state == 'attack':
        pose = (GATHER, RISE, REAR, FALL, CRASH, SPREAD, RECOVER, blend(RECOVER, REST, 0.75))[f]
        if f in (4, 5):  # smoke thrown out in front where it lands, and the hollow filling with dark
            k = f - 4
            for x, y, ang, ln, w, bend in ((27, 106, -2.15, 31, 5.6, -3.3), (25, 117, -2.75, 25, 5.2, -2.9)):
                curl(c, x, y + 4 * k, ang, ln * (1 - 0.2 * k), w * (1 - 0.2 * k), bend, T[1:4])
            c.solid({p: v for p, v in tube([(34, 116, 7), (62, 115, 9 - 2 * k), (92, 115, 8)]).items() if p[1] <= GROUND}, T[:2], EDGE, seam=False)
        paint(c, sway(pose, f / 8, 0.3), f / 8, wild=(0, 0.5, 1, 1.6, 1.0, 0.4, 0.2, 0)[f],
              trail=(0.3, 0.5, 0.1, -0.3, -0.35, -0.1, 0.2, 0.1)[f], reach=(-3, -6, -8, -8, -8, -8, -4, 0)[f],
              hook=(1, 1, 1.15, 1, 0, 0, 0.8, 1)[f])
    else:
        pose = (FLINCH, blend(FLINCH, REST, 0.15), blend(FLINCH, REST, 0.45), blend(FLINCH, REST, 0.8))[f]
        paint(c, sway(pose, f / 4, 0.4), f / 4, wild=(1, 0.8, 0.4, 0)[f], trail=(-0.2, -0.1, 0, 0)[f])
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


# The second attack. These bodies have two more points, so that the crest can close round what it holds.
CHARGED: Pose = (  # leaning back, the crest closed round the light it has taken
    [(86, 120, 38), (89, 110, 28.5), (95, 92, 22), (97, 68, 20), (86, 41, 19), (61, 26, 15.5), (36, 34, 11.5), (25, 55, 8.5), (32, 74, 5.5), (48, 82, 2)],
    [(82, 66, 5.8, 6.0, 2.6), (99, 64, 7.4, 6.8, -3.0)],
)
OPENING: Pose = (  # REST with the same number of points: where the charge begins and the attack ends
    REST[0][:7] + [(33, 69, 5), (37, 75, 3), (43, 76, 1.4)],
    REST[1],
)
COIL: Pose = (  # crouched over the light, wound tight
    [(86, 120, 41), (89, 112, 32), (95, 99, 25), (97, 82, 22), (87, 61, 20), (64, 49, 16), (41, 56, 12), (30, 74, 9), (36, 91, 6), (50, 98, 2)],
    [(82, 82, 5.8, 4.2, 2.8), (99, 80, 7.4, 5.0, -3.0)],
)
COCKED: Pose = (  # reared up and swung back, the curl held high behind the throw
    [(86, 120, 35), (91, 109, 25), (101, 88, 20), (107, 60, 19.5), (99, 30, 19), (76, 11, 16), (51, 16, 12), (39, 36, 9), (45, 55, 6), (60, 63, 2)],
    [(94, 54, 5.8, 6.4, 2.8), (111, 52, 7.4, 7.2, -3.0)],
)
THROWN: Pose = (  # lunging, the curl flung wide open to the left; `burst` tears its edge into smoke
    [(84, 120, 38), (90, 110, 29), (101, 92, 23), (104, 68, 21.5), (91, 44, 21.5), (67, 29, 21), (42, 27, 18.5), (20, 34, 14.5), (3, 43, 10), (-10, 47, 5)],
    [(92, 68, 5.8, 6.2, 3.0), (109, 66, 7.2, 7.0, -2.6)],
)
SPENT: Pose = (  # emptied, hanging loose
    [(82, 120, 38), (83, 111, 28), (84, 97, 22), (81, 78, 20), (68, 60, 18), (47, 57, 12.5), (31, 69, 8), (27, 83, 5.5), (32, 94, 3.5), (40, 97, 1.4)],
    [(66, 77, 4.8, 2.6, 2.0), (81, 75, 6.2, 3.2, -2.4)],
)
STRUCK: Pose = (  # hit while charged: knocked back, the curl jolted half open
    [(82, 120, 38), (86, 110, 28), (97, 93, 22), (106, 71, 20), (101, 45, 18.5), (79, 28, 15), (54, 29, 11), (36, 43, 8), (32, 61, 5.5), (40, 74, 2)],
    [(92, 69, 5.4, 1.6, -1.6), (108, 68, 6.8, 2.0, 1.8)],
)
THROW = (38, 70)  # the ball leaves from the hollow of the open curl: 26 left of its feet and 50 up


def held(pose: Pose, size: float) -> tuple[float, float]:
    """Where the light sits: the middle of the curl, or up against the crest while it is small."""
    pts = pose[0][5:9]
    x, y = sum(p[0] for p in pts) / 4 + 14, sum(p[1] for p in pts) / 4 + 10
    (cx, cy, cr) = pose[0][5]
    d = math.hypot(cx - x, cy - y) or 1
    move = max(0.0, d - cr - size + 2)
    return x + (cx - x) / d * move, y + (cy - y) / d * move


def night(c: Canvas, x: float, y: float, r: float, spin: float) -> None:
    """The light it has taken, wound up in the dark like a small whirl of stars."""
    for px, py in disc(x, y, r, r):
        dx, dy = px + 0.5 - x, py + 0.5 - y
        d = math.hypot(dx, dy) / r
        arm = (math.atan2(dy, dx) / math.tau * 2 + d * 1.25 + spin) % 1.0
        if d < 0.26:
            col = STAR[1]
        elif d < 0.42:
            col = EYE[0]
        elif arm < 0.2 + 0.12 * (1 - d):
            col = STAR[1] if d < 0.8 else EYE[0]
        elif arm < 0.46:
            col = HALO[1]
        elif arm < 0.62:
            col = HALO[0]
        else:
            col = T[0] if d < 0.86 else T[3]
        c.put([(px, py)], col, EDGE)


def glow(c: Canvas, x: float, y: float, r: float) -> None:
    """Lights the body around a point, strongest close to it."""
    for p, col in list(c.px.items()):
        if col in T:
            d = math.hypot(p[0] + 0.5 - x, p[1] + 0.5 - y) / r
            if d < 1:
                c.px[p] = T[min(4, T.index(col) + (2 if d < 0.62 else 1))]


def streaming(c: Canvas, x: float, y: float, phase: float, near: float, far: float, count: int = 9) -> None:
    """Stars drawn in from all round toward (x, y), each trailing a short tail. `phase` 0..1 loops."""
    for i in range(count):
        a0 = math.tau * (0.30 + 0.62 * i / count)  # from the left, above and below, not through its body
        k = (phase + i * 0.381966) % 1.0

        def at(q: float) -> tuple[float, float]:
            d, a = lerp(far, near, max(0.0, q) ** 1.3), a0 + 0.8 * max(0.0, q)
            return x + math.cos(a) * d, y + math.sin(a) * d * 0.92

        for j in range(24, 0, -1):
            px, py = (int(v) for v in at(k - j * 0.009))
            if py < GROUND - 2 and (px, py) not in c.px:
                c.put([(px, py)], STAR[0] if j < 8 else HALO[1 if j < 16 else 0])
        px, py = (int(v) for v in at(k))
        if py < GROUND - 3 and (px, py) not in c.px:
            c.put([(px + 1, py), (px - 1, py), (px, py + 1), (px, py - 1)], STAR[0])
            c.put([(px, py)], STAR[1])


def mend(c: Canvas) -> None:
    """Fills the slits its leaning foot leaves at the ground."""
    for x in range(30, 80):
        ys = [y for y in range(GROUND - 26, GROUND + 1) if (x, y) in c.px]
        for a, b in zip(ys, ys[1:]):
            if 1 < b - a < 9:
                c.put([(x, y) for y in range(a + 1, b)], T[0], EDGE)
    for y in range(GROUND - 26, GROUND - 8):  # and the teeth they leave along its edge
        left = [min((x for x in range(30, 90) if (x, v) in c.px), default=90) for v in (y - 1, y, y + 1)]
        c.put([(x, y) for x in range(sorted(left)[1], left[1])], T[0], EDGE)


def burst(c: Canvas, body: list, phase: float, k: float) -> None:
    """The edge of the open crest, torn into smoke that streams forward after the throw. `k` 0..1."""
    path = Spine(body)
    for i, (t, u, ang, ln, w, bend) in enumerate((
        (0.62, 0.6, 0.62, 30, 6.5, 2.4), (0.76, 0.55, 0.42, 32, 6.8, 2.2), (0.88, 0.4, 0.2, 28, 6.4, 2.0), (0.95, 0.0, -0.1, 23, 5.6, 1.8), (0.86, -0.5, -0.3, 27, 5.6, 1.7),
    )):
        x, y, _, _ = path.at(t, u)
        a = phase * math.tau - i * 1.3
        curl(c, x, y, math.pi + ang + 0.1 * math.sin(a), (ln + 2.5 * math.sin(a - 0.6)) * k, w * (0.5 + 0.5 * k), bend + 0.4 * math.sin(a - 1), T[1:4])


def blaze(c: Canvas, eyes: list, size: float) -> None:
    """A flare of light round each eye, painted before the eye itself."""
    for x, y, w, h, _ in eyes:
        for grow, col in ((3.6, T[3]), (2.2, T[4])):
            c.tint(disc(x, y + 0.5, w + grow * size, h + grow * size), col)


def heavy(state: str, f: int) -> Image.Image:
    c = Canvas()
    loop = (f % 4) / 4
    rising = [((i / 7 + loop / 7) * 0.72, 0.42 * math.sin(i * 2.4), i % 2) for i in range(7)]
    if state == 'charge':
        k = (0.15, 0.45, 0.8, 1, 1, 1, 1, 1)[f]
        pose = sway(blend(OPENING, CHARGED, k), loop, 0.35)
        size, wild, trail, reach = 15 * k + 0.8 * math.sin(loop * math.tau), 0.8 * k, -0.25 * k, -3 * k
    elif state == 'heavy':
        pose = (COIL, COCKED, THROWN, THROWN, THROWN, blend(THROWN, SPENT, 0.6), SPENT, blend(SPENT, OPENING, 0.7))[f]
        loop = (f - 2) / 3 if 2 <= f <= 4 else f / 8
        pose = sway(pose, loop, 0.7 if 2 <= f <= 4 else 0.3)
        size = (15, 16, 0, 0, 0, 0, 0, 0)[f]
        wild, trail, reach = (0.4, 1.2, 2.0, 2.0, 2.0, 1.0, 0.2, 0)[f], (0, 0.3, 0.25, 0.25, 0.25, 0.1, 0, 0)[f], 0
        rising = STARS
    else:
        k = (0, 0.05, 0.2, 0.4, 0.62, 0.82, 0.95, 1)[f]
        pose = sway(blend(STRUCK, CHARGED, k), loop, 0.35)
        size = (6, 11, 5, 10, 7, 13, 14, 15)[f]
        wild, trail, reach = 1.2 - 0.4 * k, 0.2 - 0.45 * k, -3 * k
    x, y = held(pose, size)
    if state == 'heavy' and 2 <= f <= 5:
        burst(c, pose[0], loop, 1 if f < 5 else 0.45)
    paint(c, pose, loop, wild=wild, trail=trail, reach=reach, hook=0, stars=rising, eyes=False,
          hollow=1.3 if state == 'heavy' and 2 <= f <= 5 else 0.84)
    mend(c)
    if size:
        glow(c, x, y, size + 13)
        night(c, x, y, size, -loop)
    elif 2 <= f <= 5:
        glow(c, *THROW, (0, 0, 60, 53, 57, 34)[f])
    if state != 'heavy' or f < 5:
        blaze(c, pose[1], 0.5 if state == 'hurt' and f < 4 else 1)
    for e in pose[1]:
        eye(c, *e)
    c.outline()
    if state == 'charge' or (state == 'heavy' and f < 2) or (state == 'hurt' and f > 4):
        streaming(c, x, y, loop, 20, 68)
    if state == 'hurt' and 1 <= f <= 4:  # the light sputters: sparks of it knocked loose
        for i in range(6):
            a, d = 2.0 + i * 0.75, 12 + 7 * f + 6 * noise(i, 3, 1)
            q = (int(x + math.cos(a) * d), int(y + math.sin(a) * d + f * f * 0.8))
            if q not in c.px and q[1] < GROUND - 3:
                c.put([(q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)], STAR[0] if f < 4 else HALO[1])
                c.put([q], STAR[1])
    im = c.image(208, 40, 64)
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


# ── Moves of its own ───────────────────────────────────────────────────────────────────────────

REACH: Pose = (  # its foot runs out ahead along the ground and the crest stoops after it
    [(70, 120, 46), (72, 112, 33), (77, 99, 23), (75, 81, 20), (60, 64, 18.5), (41, 61, 12.5), (28, 73, 7.5), (31, 86, 2)],
    [(58, 82, 4.8, 3.8, 2.2), (73, 80, 6.2, 4.6, -2.4)],
)
DRAWN: Pose = (  # then it pours itself up over that foot
    [(69, 120, 32), (71, 110, 25), (77, 93, 20.5), (78, 70, 19), (67, 48, 17.5), (48, 42, 12.5), (34, 53, 7.6), (37, 66, 2)],
    [(64, 67, 4.9, 4.5, 2.1), (78, 65, 6.3, 5.3, -2.5)],
)
LOW: Pose = (  # sunk down over the arm it sends out
    [(84, 120, 34), (84, 112, 27), (87, 101, 22), (85, 85, 20.5), (73, 69, 19), (54, 66, 13), (41, 78, 7.8), (45, 90, 2)],
    [(69, 86, 4.8, 3.2, 2.6), (84, 84, 6.2, 3.8, -2.8)],
)


def move(f: int) -> Image.Image:
    """It creeps: the foot spreads out ahead over the ground, and the rest of it flows up after."""
    c = Canvas()
    t = f / 8
    k = 0.5 - 0.5 * math.cos(t * math.tau)
    pose = blend(DRAWN, REACH, k)
    dx = 5 * math.sin(t * math.tau)  # drawn up it slides ahead; spread out it holds the ground
    pose = ([(x - dx * (0.3 + 0.7 * i / 7), y, r) for i, (x, y, r) in enumerate(pose[0])], [(x - dx * 0.6, *e) for x, *e in pose[1]])
    paint(c, sway(pose, t, 0.5), t, wild=0.4 * k, trail=0.28, reach=-2 - 6 * (1 - k))
    c.outline()
    return c.image()


def lash(c: Canvas, pts: list) -> None:
    """A long arm of dark along the ground, lit along its top like the rest of it."""
    surf = {p: v for p, v in tube(pts, 8).items() if p[1] <= GROUND}
    c.solid(surf, T, EDGE, bands=(-0.2, 0.2, 0.62, 0.9), seam=T[0])


def trick(f: int) -> Image.Image:
    """It sends a long arm of dark creeping out along the ground, which snatches at the hero's feet."""
    c = Canvas()
    k = (0.45, 1.0, 1.0, 1.0, 0.9, 0.8, 0.5, 0.2)[f]
    pose = blend(REST, LOW, k)
    def body() -> None:
        paint(c, sway(pose, f / 8, 0.3), f / 8, wild=(0, 0.1, 0.2, 0.4, 0.5, 0.3, 0.1, 0)[f], trail=(0, 0.2, 0.3, 0, -0.25, -0.1, 0, 0)[f], reach=(0, -6, -8, -8, -8, -8, -5, -1)[f])

    arm = (
        None,
        [(84, 116, 7), (66, 115, 7), (50, 116, 5), (40, 113, 3), (38, 107, 1.3)],
        [(84, 116, 8), (62, 114, 8), (42, 116, 6.5), (28, 115, 4.5), (20, 109, 3), (22, 103, 1.3)],
        [(84, 116, 8), (60, 113, 8.5), (38, 115, 7.5), (20, 112, 6), (10, 99, 4.8), (12, 86, 3.4), (20, 82, 1.4)],  # it rears up
        [(84, 116, 8), (60, 112, 9), (38, 109, 8.5), (20, 98, 7.5), (7, 101, 6), (5, 112, 4.4), (14, 115, 2.8), (19, 110, 1.3)],  # and snatches
        [(84, 116, 8), (62, 114, 8.5), (42, 112, 8), (26, 106, 7), (14, 108, 5.4), (13, 115, 3.6), (21, 115, 1.6)],
        [(84, 116, 7), (66, 115, 7.5), (50, 114, 6.5), (37, 113, 4.6), (30, 115, 2.4), (33, 117, 1.2)],
        None,
    )[f]
    if arm:
        lash(c, arm)  # from behind its foot
    body()
    c.outline()
    return c.image()


EXTRAS = {'move': move, 'trick': trick}
