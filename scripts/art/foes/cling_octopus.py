"""
Cling Octopus (clinging, not letting go): a pouting teal octopus that hugs odds and ends, a clay jar, a
sandal and a rolled blanket, and watches sideways for anyone who might want them. It flings out two arms
and squeezes the air, hauls itself along with its things in tow, wraps itself up in its own arms, and
slaps the ground. Painted by paint_foes.py (`cling-octopus`); AI-drafted, needs human review.

Every pose is a dict of numbers, so any two can be blended (`blend`). An arm is a shoulder, a length and
the directions it points from shoulder to tip, in degrees: 0 right, 90 down, 180 left, 270 up. All places
are measured from the middle of the body, HOME; arms and things never sink below the ground.
"""

from __future__ import annotations

import math

from PIL import Image

from foe_engine import GY, Canvas, ball, curve, disc, ease, fine, flash, hexc, lerp, poly, polyline, ramp, spline, tube, union, wave01
from paint_foes import FRAMES, SMOKE, SMOKE_EDGE, spark

SKIN = ramp('0b3f4c', '11606a', '1a8587', '35aba0', '7ad3bd')
FAR = ramp('092f3c', '0d4653', '11606a', '17757b', '1a8587')  # arms on the far side
EDGE = hexc('06212c')
SUCKER = ramp('d9805c', 'ffc8a0', 'ffe6cc')
SPOT = hexc('0f5560')
EYE = ramp('e6cf98', 'fff6d8')
PUPIL = hexc('1a1020')
LIP = ramp('35aba0', '7ad3bd', 'b4ecd8')
MAW = ramp('4c1024', '8e2a3a')
TONGUE = hexc('e8707a')
CLAY = ramp('7a3018', 'a84a24', 'd06c34', 'e8935a', 'f8bf88')
CLAY_EDGE = hexc('40160e')
WOOL = ramp('8e6a48', 'c09a6c', 'e6cc9c', 'f6e6c2', 'fff8e4')
STRIPE = ramp('5e1626', '8a2032', 'b43442', 'cc4c50', 'e07468')
WOOL_EDGE = hexc('3c2018')
HIDE = ramp('6a3c1a', '96602c', 'c48a48', 'deac68', 'f0cc90')
STRAP = ramp('4a2210', '74381a', '9a5226')
HIDE_EDGE = hexc('2e160a')

HOME = (69.0, 94.0)
FLOOR = GY + 0.0

REST = dict(
    x=0.0, lift=0.0, sx=1.0, sy=1.0, tilt=0.0, sink=0.0,  # the body; `tilt` leans the head, `sink` lowers it
    look=-1.0, glance=0.25, lid=0.42, brow=0.0, eye='open', mouth='pout', gape=0.0,
    # Each arm: shoulder x, y, length, thickness, which side its suckers are on, then its directions.
    far=[18, 4, 37, 6.0, -1, 40, 10, -5, -40, -130],
    foot=[10, 8, 34, 6.6, -1, 85, 45, 5, -50, -170],
    low=[-12, 8, 48, 7.0, 1, 125, 168, 185, 235, 370],
    high=[-3, 9, 36, 6.8, 1, 110, 150, 185, 245, 380],
    jar_arm=[-14, 0, 47, 6.4, 1, 150, 180, 196, 265, 385],
    roll_arm=[17, -3, 44, 6.4, -1, 35, 0, -20, -80, -200],
    shoe_arm=[19, 6, 38, 5.6, 1, 165, 182, 188, 230, 330],
    jar=[-36, -9, -8], roll=[32, -13, -68], shoe=[2, 2, -8],
)


def blend(a, b, t: float):
    """Part way from one pose to another (words change over half way)."""
    if isinstance(a, dict):
        return {k: blend(a[k], b[k], t) for k in a}
    if isinstance(a, list):
        return [blend(p, q, t) for p, q in zip(a, b)]
    if isinstance(a, str):
        return b if t >= 0.5 else a
    return lerp(a, b, t)


def pose(base: dict | None = None, **changes) -> dict:
    return {**(base or REST), **changes}


# ── Arms ───────────────────────────────────────────────────────────────────────────────────────


def arm_path(ox: float, oy: float, spec: list) -> list[tuple[float, float, float]]:
    """The arm as (x, y, radius) points: it keeps its length however it bends."""
    x, y, length, r, _, *turns = spec
    x, y = ox + x, oy + y
    n = 18
    knots = spline([(float(a),) for a in turns], 8)
    out = [(x, min(y, FLOOR - r), r)]
    for i in range(1, n + 1):
        k = i / n
        a = math.radians(knots[round((k - 0.5 / n) * (len(knots) - 1))][0])
        x, y = x + math.cos(a) * length / n, y + math.sin(a) * length / n
        rr = r * lerp(1, 0.42, k ** 1.3)
        y = min(y, FLOOR - rr)
        out.append((x, y, rr))
    return out


def paint_arm(c: Canvas, path: list, side: float, tones: list = SKIN) -> tuple[float, float]:
    """A thick arm with a row of pale suckers along one side. Returns its tip."""
    c.solid(tube(path, smooth=0), tones, EDGE, lift=0.07)
    gone, due = 0.0, 7.0
    for (x0, y0, _), (x1, y1, r) in zip(path, path[1:]):
        seg = math.hypot(x1 - x0, y1 - y0) or 1e-6
        gone += seg
        if gone < due or r < 2.3:
            continue
        due = gone + r * 1.1 + 0.4
        q = r * 0.58 * side
        px, py = x1 - (y1 - y0) / seg * q, y1 + (x1 - x0) / seg * q
        s = max(1.3, r * 0.42)
        c.put(disc(px, py, s + 0.5), SUCKER[0], EDGE)
        c.put(disc(px - 0.3, py - 0.3, s - 0.3), SUCKER[1], EDGE)
    return path[-1][0], path[-1][1]


# ── Its things ─────────────────────────────────────────────────────────────────────────────────


def turned(x: float, y: float, ang: float):
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)


def paint_jar(c: Canvas, x: float, y: float, ang: float) -> None:
    """A round clay jar with one ear and a painted band."""
    at = turned(x, y, ang)
    c.solid(tube([(*at(4, -11), 1.7), (*at(11, -12), 1.7), (*at(12, -5), 1.7), (*at(8, -1), 1.7)]), CLAY, CLAY_EDGE)
    body = [(*at(0, v), r) for v, r in ((-13, 5), (-9, 5), (-3, 10.5), (3, 12.5), (8, 9.5), (10, 6.5))]

    def band(px: int, py: int, tone: int, s: float, u: float):
        v = -(px - x) * math.sin(math.radians(ang)) + (py - y) * math.cos(math.radians(ang))
        return WOOL[min(4, tone + 1)] if -2.6 < v < -0.4 else None

    c.solid(tube([(*at(-4.5, 14.5), 2.4), (*at(4.5, 14.5), 2.4)], smooth=0), CLAY, CLAY_EDGE)
    c.solid(tube(body, smooth=3), CLAY, CLAY_EDGE, pick=band, lift=0.05)
    c.solid(tube([(*at(-5.5, -16.5), 2.5), (*at(5.5, -16.5), 2.5)], smooth=0), CLAY, CLAY_EDGE, lift=0.1)
    c.put(polyline([at(-4, -17.5), at(4, -17.5)]), CLAY[0], CLAY_EDGE)


def paint_roll(c: Canvas, x: float, y: float, ang: float) -> None:
    """A rolled-up striped blanket, its near end showing the spiral."""
    at = turned(x, y, ang)

    def weave(px: int, py: int, tone: int, s: float, u: float):
        return STRIPE[tone] if 5 < s < 9 or 21 < s < 25 else None

    c.solid(tube([(*at(-15, 0), 8.4), (*at(15, 0), 8.4)], smooth=0), WOOL, WOOL_EDGE, pick=weave)
    ex, ey = at(17, 0)
    c.put(disc(ex, ey, 7.2), WOOL[3], WOOL_EDGE)
    c.put(fine(p for p in disc(ex, ey, 7.4) if p not in disc(ex, ey, 6.3)), WOOL_EDGE, WOOL_EDGE)
    c.put(curve([(ex + math.cos(a * 0.9) * (0.6 + a * 0.55), ey + math.sin(a * 0.9) * (0.6 + a * 0.55)) for a in range(9)], 4), STRIPE[2])


def paint_shoe(c: Canvas, x: float, y: float, ang: float) -> None:
    """A leather sandal seen from above: a sole and crossed straps."""
    at = turned(x, y, ang)
    c.solid(tube([(*at(-13, 0), 6.2), (*at(-4, 0.4), 5.6), (*at(5, 0), 4.6), (*at(12, 0), 5.2)], smooth=4), HIDE, HIDE_EDGE, lift=0.16)
    for pts in ([(-15, 0), (-8, -5.4)], [(-15, 0), (-8, 5.4)], [(2, -4.8), (6, 0), (2, 5)], [(10, -5), (11.5, 0), (10, 5)]):
        c.solid(tube([(*at(*p), 1.4) for p in pts], smooth=3), STRAP, HIDE_EDGE, bands=(0.2, 0.6), seam=False)


# ── The head and its face ──────────────────────────────────────────────────────────────────────


def paint_eye(c: Canvas, x: float, y: float, rx: float, ry: float, side: int, p: dict) -> None:
    """A big round eye under a heavy lid. `side` is -1 for the viewer's left eye, 1 for the right."""
    if p['eye'] == 'shut':
        for v in (-4, 4):
            a, b = (x + side * 5, y + v), (x - side * 4, y)
            c.solid(tube([(*a, 1.1), (*b, 1.1)], smooth=0), [EDGE], EDGE, seam=False)
        return
    white = disc(x, y, rx, ry)
    c.put(disc(x, y, rx + 1, ry + 1), EDGE, EDGE)
    c.put(white, EYE[1], EDGE)
    c.put(fine(q for q in white if q[1] > y + ry * 0.55), EYE[0], EDGE)
    wide = p['eye'] == 'wide'
    pr = 2.4 if wide else 3.5
    px, py = x + p['look'] * (rx - pr - 0.4), y + p['glance'] * ry
    c.put(fine(q for q in disc(px, py, pr, pr + 0.9) if q in white), PUPIL, EDGE)
    c.put([(px - 1.5, py - 2), (px - 0.5, py - 2), (px - 1.5, py - 1)], EYE[1], EDGE, only=white)
    # The lid slopes down toward the middle of the face: grudging, suspicious.
    edge_y = y - ry + 2 * ry * p['lid'] + 0.5
    slope = -side * (0.42 - 0.02 * p['brow'])
    lid = fine(q for q in disc(x, y, rx + 1, ry + 1) if q[1] + 0.5 < edge_y + (q[0] - x) * slope)
    c.put(lid, SKIN[3], EDGE)
    c.put(fine(q for q in lid if q[1] + 1.8 > edge_y + (q[0] - x) * slope), EDGE, EDGE)
    # A thick brow ridge on top of it.
    by = y - ry - 0.5 - p['brow'] + 2.5 * p['lid']
    c.solid(tube([(x + side * (rx + 1), by - 2.6, 1.7), (x, by, 2.4), (x - side * rx, by + 3.6, 2.0)]), SKIN, EDGE, lift=0.2, seam=SKIN[0])


def paint_head(c: Canvas, x: float, y: float, p: dict) -> None:
    """A big round head, its top heavy and leaning back, with the face low on the left."""
    sx, sy, t = p['sx'], p['sy'], p['tilt']
    cy = y - 32 * sy + p['sink']
    cx = x - 1 + 0.35 * t
    top = (cx + 5 + t, cy - 12 * sy)
    skull = union(ball(cx, cy, 27 * sx, 23 * sy), ball(*top, 24 * sx, 22 * sy), ball((cx + top[0]) / 2, (cy + top[1]) / 2, 26.5 * sx, 23 * sy))
    # One smooth light over the whole dome, not one for each ball in it.
    mx, my, rx, ry = (cx + top[0]) / 2, cy - 6 * sy, 29 * sx, 31 * sy
    dome = {}
    for (px, py), v in skull.items():
        u, w = (px + 0.5 - mx) / rx, (py + 0.5 - my) / ry
        q = min(0.98, u * u + w * w)
        dome[(px, py)] = (v[0], u, w, math.sqrt(1 - q), 0.0, 0.0)
    head = c.solid(dome, SKIN, EDGE, lift=0.05)
    for u, v, r in ((6, -25, 3.4), (16, -19, 2.6), (20, -8, 2.9), (12, -11, 1.7), (-4, -29, 1.9), (22, 3, 1.8)):
        k = -v / 27
        c.put(fine(q for q in disc(cx + u * sx + t * k, cy + v * sy, r * sx, r * 0.85 * sy) if q in head), SPOT, EDGE)
    # The face.
    fx, fy = cx - 5 + 0.1 * t, cy - 1 * sy
    big = 1.14 if p['eye'] == 'wide' else 1.0
    my = fy + 15.5 * sy
    if p['gape'] > 0.05:
        g = p['gape']
        c.put(disc(fx, my + 1, 8 * sx + 1.6, 3 + 5 * g + 1.6), LIP[1], EDGE)
        hole = disc(fx, my + 1, 8 * sx, 3 + 5 * g)
        c.put(hole, MAW[0], EDGE)
        c.put(fine(q for q in disc(fx + 1, my + 3 + 5 * g, 6, 4.2 * g) if q in hole), TONGUE, EDGE)
    elif p['mouth'] == 'wobble':
        line = curve([(fx - 8, my + 2), (fx - 5, my - 1), (fx - 1, my + 2), (fx + 3, my - 1), (fx + 7, my + 2)])
        c.put(line + [(a, b + 1) for a, b in line], EDGE, EDGE)
    else:
        # A pout: a fat lower lip stuck out under a mouth that turns down.
        lip = {q: v for q, v in ball(fx - 0.5, my + 2.2, 7.4, 4.1).items() if q[1] > my - 1}
        c.solid(lip, LIP, EDGE, bands=(0.3, 0.72), seam=SKIN[0], lift=0.22)
        line = curve([(fx - 8.5, my + 3), (fx - 5, my - 0.4), (fx, my - 1.4), (fx + 5, my - 0.4), (fx + 8, my + 3)])
        c.put(line + [(a, b + 1) for a, b in line[3:-3]], EDGE, EDGE)
    paint_eye(c, fx - 9.5 * sx, fy, 7.4 * big, 8.2 * big, -1, p)
    paint_eye(c, fx + 9.5 * sx, fy, 8.0 * big, 8.6 * big, 1, p)


def tidy(c: Canvas) -> None:
    """Drops the single pixels that stick out at the very edge of a round shape."""
    for x, y in [(x, y) for x, y in c.px if sum(q in c.px for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))) == 1]:
        c.erase([(x, y)])


def paint(c: Canvas, p: dict, paths: dict | None = None, hide: tuple = ()) -> dict:
    """The whole octopus. `paths` lays some arms along points of their own, `hide` leaves some out. Returns where each arm ends."""
    ox, oy = HOME[0] + p['x'], HOME[1] - p['lift']
    tips = {}

    def arm(name: str, tones: list = SKIN) -> None:
        if name in hide:
            return
        path, side = (paths or {}).get(name) or (arm_path(ox, oy, p[name]), p[name][4])
        tips[name] = paint_arm(c, path, side, tones)

    def thing(draw, spec: list, half: float) -> None:
        draw(c, ox + spec[0], min(oy + spec[1], FLOOR - half), spec[2])

    arm('far', FAR)
    thing(paint_roll, p['roll'], 10)
    c.solid(ball(ox, oy + 3, 21 * p['sx'], 15 * p['sy']), SKIN, EDGE)
    paint_head(c, ox, oy, p)
    arm('foot')
    if not paths:
        arm('roll_arm')
    thing(paint_shoe, p['shoe'], 6)
    arm('shoe_arm')
    thing(paint_jar, p['jar'], 17)
    for name in ('low', 'high', 'roll_arm', 'jar_arm') if paths else ('jar_arm', 'low', 'high'):
        arm(name)
    tidy(c)
    return tips


# ── Effects ────────────────────────────────────────────────────────────────────────────────────


def puffs(c: Canvas, spots: list) -> None:
    for x, y, r in spots:
        c.solid(ball(x, y, r), SMOKE, SMOKE_EDGE, bands=(0.1, 0.35, 0.7), seam=False)


# ── The animations ─────────────────────────────────────────────────────────────────────────────


def wag(spec: list, curl: float, lift: float = 0.0) -> list:
    """An arm with its tip curled tighter (`curl`, degrees) and its middle raised a little."""
    out = list(spec)
    way = out[4]
    out[9] += way * curl
    out[8] += way * curl * 0.5
    out[7] += way * lift
    return out


def idle(f: int) -> dict:
    a, b = wave01(f, 8), wave01(f, 8, -0.2)
    hug = 0.5 - 0.5 * math.cos(f / 8 * math.tau)
    look = (-1, -1, -0.7, 0.6, 1, 1, 0.3, -0.7)[f]
    return pose(
        sx=1 + 0.025 * hug, sy=1 - 0.045 * hug, tilt=1.5 * a, look=look, lid=(0.42, 0.44, 0.38, 0.34, 0.42, 0.44, 0.38, 0.4)[f],
        jar=[-36 + 3 * hug, -9 + hug, -8 + 5 * hug], roll=[32 - 3 * hug, -13 + hug, -68 - 4 * hug], shoe=[2, 2 - 1.5 * hug, -8 + 3 * a],
        jar_arm=wag(REST['jar_arm'], 26 * hug, 4 * hug), roll_arm=wag(REST['roll_arm'], 26 * hug, 4 * hug), shoe_arm=wag(REST['shoe_arm'], 18 * hug),
        low=wag(REST['low'], 30 * b, 5 * b), high=wag(REST['high'], -26 * a, 0), foot=wag(REST['foot'], 26 * a, 0), far=wag(REST['far'], -28 * b, 4 * a),
    )


# The jar clutched low on its chest, out of the way of the arms it throws.
TUCKED = dict(jar=[-10, 7, 8], jar_arm=[-20, 12, 34, 6.2, 1, 10, 0, -5, -30, -110], shoe=[14, 2, -14], roll=[29, -13, -72])


def attack(f: int) -> dict:
    return (
        pose(x=1, sy=0.9, sx=1.05, sink=2, lid=0.5, low=wag(REST['low'], 50), high=wag(REST['high'], 50)),
        pose(x=4, sy=0.98, tilt=5, eye='wide', lid=0.2, gape=0.2, **TUCKED, low=[-16, 6, 48, 7.0, 1, 180, 205, 265, 330, 440], high=[-22, -6, 50, 6.8, -1, 200, 235, 275, 245, 140]),
        pose(x=6, sy=1.05, sx=0.98, tilt=8, eye='wide', lid=0.12, gape=0.45, **TUCKED, low=[-16, 6, 52, 7.0, 1, 175, 195, 250, 325, 450], high=[-23, -8, 62, 6.8, -1, 205, 250, 290, 250, 110]),
        pose(x=2, sink=-2, tilt=-2, eye='wide', lid=0.1, gape=0.8, **TUCKED, low=[-16, 8, 49, 7.0, 1, 170, 176, 182, 186, 176], high=[-20, -4, 48, 6.8, -1, 225, 215, 195, 180, 190]),
        pose(x=-3, sink=-3, sy=0.94, sx=1.04, tilt=-7, eye='wide', lid=0.1, gape=1.0, **TUCKED, low=[-16, 9, 64, 7.0, 1, 170, 180, 200, 275, 420], high=[-20, -2, 62, 6.8, -1, 212, 198, 172, 85, -60]),
        pose(x=-2, sink=-2, sy=0.96, sx=1.03, tilt=-5, lid=0.35, gape=0.6, **TUCKED, low=[-16, 9, 62, 7.0, 1, 165, 180, 215, 310, 470], high=[-20, -2, 60, 6.8, -1, 208, 190, 150, 55, -100]),
        pose(x=-1, tilt=-2, lid=0.4, jar=[-27, -4, 0], low=[-14, 8, 50, 7.0, 1, 145, 175, 200, 268, 410], high=[-8, 7, 42, 6.8, 1, 135, 160, 185, 245, 390]),
        pose(sy=0.98, sx=1.01, low=wag(REST['low'], 15), high=wag(REST['high'], 15)),
    )[f]


def hurt(f: int) -> dict:
    k = (1.0, 0.85, 0.6, 0.15)[f]
    hit = pose(
        x=5, lift=0, sx=0.96, sy=0.94, tilt=8, sink=3, eye='shut', mouth='wobble',
        jar=[-30, -7, 14], roll=[28, -13, -84], shoe=[2, 1, 6],
        jar_arm=wag(REST['jar_arm'], 45, 10), roll_arm=wag(REST['roll_arm'], 45, 10), shoe_arm=wag(REST['shoe_arm'], 40),
        low=[-12, 5, 46, 7.0, 1, 140, 195, 240, 290, 400], high=[-3, 9, 38, 6.8, 1, 115, 160, 215, 290, 420],
        foot=[10, 8, 34, 6.6, -1, 80, 20, -40, -100, -210], far=[18, 4, 36, 6.0, -1, 30, -10, -50, -100, -190],
    )
    p = blend(REST, hit, k)
    return {**p, 'eye': 'shut', 'mouth': 'wobble', 'gape': (0.5, 0.25, 0, 0)[f]}


def frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    p = {'idle': idle, 'attack': attack, 'hurt': hurt}[state](f)
    paint(c, p)
    if state == 'attack' and f == 4:
        for x, y, big in ((8, 74, True), (17, 68, False), (5, 85, False)):
            spark(c, x, y, big)
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


def reach(k: float, sx: float, sy: float) -> list[tuple[float, float, float]]:
    """One hauling arm at k (0..1) of its stroke: planted and pulling for the first half, then swung forward."""
    if k < 0.5:
        tx, up = lerp(12, 38, k * 2), 0.0
    else:
        u = ease(k * 2 - 1)
        tx, up = lerp(38, 12, u), math.sin(u * math.pi) * 22
    bend = (tx - 12) / 26  # how near the hand has come
    elbow = (lerp(tx, sx, 0.5) - 3 * bend, sy - 2 - 9 * bend - 0.6 * up)
    pts = [(sx, sy, 7.2), (*elbow, 6.4), (tx + 7, FLOOR - 9 - up, 4.8), (tx, FLOOR - 4 - up, 3.8), (tx - 6, FLOOR - 5 - up * 1.1, 2.8)]
    return [(x, min(y, FLOOR - r), r) for x, y, r in spline(pts, 5)]


def move(f: int) -> Image.Image:
    """Arm over arm: each in turn reaches out, takes hold and pulls; the blanket trails behind."""
    c = Canvas()
    k = f / 8
    pull = math.sin(k * 2 * math.tau)  # two pulls to a loop
    soft = math.sin(k * 2 * math.tau - 1.0)
    p = pose(
        x=3 - 2 * pull, lift=1 + soft, sink=-2, tilt=5 * soft - 2, sx=1 + 0.03 * pull, sy=1 - 0.035 * pull, lid=0.4 + 0.08 * pull,
        jar=[-4, 7 - soft, 8 + 5 * soft], jar_arm=[-12, 12, 36, 6.2, 1, 10, 0, -5, -40, -130], shoe=[20, 1, -18 + 3 * soft], shoe_arm=[27, 9, 32, 5.6, 1, 185, 190, 200, 240, 330],
        roll=[27 + 2 * pull, 15, -6 + 5 * soft], roll_arm=[18, -2, 40, 6.4, 1, 10, 45, 85, 140, 240],
    )
    ox, oy = HOME[0] + p['x'], HOME[1] - p['lift']
    paint_arm(c, reach((k + 0.5) % 1, ox - 12, oy + 2), -1, FAR)
    paint(c, p, hide=('low', 'high', 'foot', 'far'))
    paint_arm(c, reach(k, ox - 16, oy + 7), -1)
    tidy(c)
    c.outline()
    return c.image()


WRAPPED = pose(sy=0.86, sx=0.98, sink=9, lid=0.3, glance=0.1, jar=[-9, 10, -78], roll=[12, 9, -12], shoe=[4, 8, 0])
# Where each arm lies when it is wrapped up: three bands under the eyes, two over the brow.
WRAPS = {
    'low': (1, [(47, 112, 7.4), (37, 106, 7.4), (40, 97, 7.2), (56, 94, 6.8), (78, 95, 5.6), (97, 91, 3.4)]),
    'foot': (-1, [(90, 114, 7.0), (103, 108, 7.0), (98, 101, 6.6), (80, 104, 6.2), (60, 105, 5.4), (43, 103, 3.2)]),
    'high': (1, [(40, 112, 7.0), (52, 113, 6.8), (66, 113, 6.4), (80, 113, 5.8), (92, 112, 4.8), (101, 108, 3.2)]),
    'jar_arm': (1, [(42, 94, 6.6), (36, 82, 6.8), (38, 67, 6.8), (50, 57, 6.6), (72, 55, 5.6), (95, 62, 3.2)]),
    'roll_arm': (-1, [(96, 95, 6.6), (103, 80, 6.8), (100, 63, 6.8), (86, 50, 6.4), (66, 46, 5.4), (47, 51, 3.2)]),
    'shoe_arm': (1, [(86, 100, 5), (78, 101, 5), (70, 101, 4.6), (62, 101, 4), (56, 101, 3.4), (52, 101, 2.6)]),
    'far': (-1, [(88, 106, 6), (98, 102, 6), (103, 96, 5.4), (104, 90, 4.6), (102, 84, 3.6), (98, 80, 2.6)]),
}


def even(pts: list, n: int = 19) -> list:
    """The same line, with `n` points the same distance apart."""
    path = spline(pts, 8)
    at = [0.0]
    for a, b in zip(path, path[1:]):
        at.append(at[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    out, j = [], 0
    for i in range(n):
        d = at[-1] * i / (n - 1)
        while j < len(path) - 2 and at[j + 1] < d:
            j += 1
        out.append(blend(list(path[j]), list(path[j + 1]), (d - at[j]) / (at[j + 1] - at[j] or 1)))
    return out


def guard(f: int) -> Image.Image:
    """It pulls every arm round itself and its things until only its eyes look out."""
    c = Canvas()
    a = (0, 1, -1)[f - 3] if f in (3, 4, 5) else 0
    t = (0.3, 0.72, 1.05, 1, 1, 1, 0.66, 0.25)[f]
    p = blend(REST, WRAPPED, t)
    p.update(look=(-1, -1, -1, -1, -1, 1, 0, -1)[f], lid=(0.42, 0.36, 0.2, 0.28, 0.42, 0.34, 0.36, 0.42)[f], sx=p['sx'] + 0.01 * a, sy=p['sy'] - 0.012 * a)
    paths = {}
    for name, (side, pts) in WRAPS.items():
        held = [(x, y + 0.7 * a * (1 if y < 75 else -0.5), r) for x, y, r in pts]
        rest = arm_path(*HOME, REST[name])
        path = blend([list(q) for q in rest], even(held), t)
        paths[name] = ([(x, min(y, FLOOR - r), r) for x, y, r in path], side if t > 0.5 else REST[name][4])
    paint(c, p, paths)
    c.outline()
    return c.image()


def trick(f: int) -> Image.Image:
    """One long arm goes up, hangs there, and comes down flat."""
    c = Canvas()
    L = 7.4
    p = (
        pose(sy=0.95, sink=1, low=[-12, 8, 50, L, 1, 145, 190, 225, 290, 410]),
        pose(x=3, tilt=3, lid=0.35, low=[-20, 2, 58, L, -1, 200, 235, 265, 250, 190]),
        pose(x=6, tilt=7, sy=1.04, eye='wide', lid=0.15, gape=0.3, low=[-24, -2, 72, L, -1, 205, 255, 282, 285, 230]),
        pose(x=3, tilt=1, sy=1.02, eye='wide', lid=0.15, gape=0.5, low=[-22, -2, 53, L, -1, 220, 232, 218, 195, 165]),
        pose(x=-1, tilt=-7, sy=0.9, sx=1.05, sink=2, lid=0.5, gape=0.8, low=[-18, 6, 45, L, -1, 150, 155, 172, 182, 184]),
        pose(x=0, tilt=-3, sy=0.97, lid=0.45, gape=0.3, low=[-16, 4, 48, L, -1, 195, 165, 170, 190, 215]),
        pose(lid=0.42, low=[-14, 7, 50, L, 1, 150, 178, 190, 235, 340]),
        pose(low=wag(REST['low'], -10)),
    )[f]
    if f == 4:  # dust jumps up behind the arm
        puffs(c, [(8, GY - 11, 5.2), (17, GY - 15, 5.0), (26, GY - 17, 3.8), (6, GY - 21, 2.8), (20, GY - 25, 2.2)])
    if f == 5:
        puffs(c, [(8, GY - 24, 2.0), (19, GY - 27, 1.5)])
    paint(c, p)
    if f == 4:
        for x, y, big in ((9, GY - 31, True), (28, GY - 30, False)):
            spark(c, x, y, big)
    c.outline()
    return c.image()


EXTRAS = {'move': move, 'guard': guard, 'trick': trick}
