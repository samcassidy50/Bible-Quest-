"""
Dazzle Trap (temptation): a plant with a wide, two-lobed snapping trap, all sugary smile and sly
half-shut eyes, and a stalk curling over it that dangles a glittering golden bait, a shiny drop-shaped
berry. Its teeth are soft, blunt bristles. Painted by paint_foes.py (`dazzle-trap`); AI-drafted, needs
human review.

The trap is two thin shells hinged at the back, built in depth and turned by `yaw` (0 is side on, facing
left), so that it opens, closes and smiles the same from every side. Everything else is drawn flat. Each
frame is a `Pose`; the animations blend between a few of them.
"""

# No `from __future__ import annotations`: paint_foes.py loads this file in a way dataclasses cannot then read.
import math
from dataclasses import dataclass, replace

from PIL import Image

from foe_engine import GY, LIGHT, Canvas, ball, curve, disc, ease, fine, flash, hexc, lerp, poly, ramp, spline, tube, wave01
from paint_foes import FRAMES

LEAF = ramp('0e4650', '17686a', '25908a', '4dbba0', '9ee6c2')
FAR_LEAF = ramp('0b3644', '11505a', '1a6e70', '2f8f88', '5cb4a0')
LEAF_EDGE = hexc('08262f')
STEM = ramp('1c5a4c', '2f8058', '55a866', '8ccc7c', 'c6eba0')
MAW = ramp('4a0a2c', '74103f', 'a81c56', 'd63a74', 'f2729a')
LIP = ramp('a82a5c', 'd94f80', 'f58aa6', 'ffc2cc')
BLUSH = ramp('3a1a48', '6e2f62', '9a4a78', 'c06a8c')  # where leaf turns to wine at the rim
BRISTLE = ramp('5f9a50', '94c862', 'c8ea8a', 'eefcc0')
TIP = ramp('b8386c', 'ea6a94', 'ffa4ba', 'ffd4d8')
BRISTLE_EDGE = hexc('3c1434')
ROOT = ramp('4a2c40', '6e4250', '966060', 'bc8a78', 'dcb498')
ROOT_EDGE = hexc('28142a')
GOLD = ramp('c8680c', 'f2a016', 'ffcc30', 'ffec80', 'fffbe0')
DULL = ramp('5e4a34', '7c6440', '96804e', 'ac9a68', 'c0b084')
GOLD_EDGE = hexc('6e3208')
EYE = ramp('b9a8d4', 'e2d8f0')
IRIS = ramp('5c1a7c', '9a34b8')
INK = hexc('1c0c26')

# The trap: half its length (front to back), half its width, and how deep each lobe is.
LONG, WIDE, UP, LOW = 25.0, 29.0, 19.0, 15.0
CAMERA = 0.2  # looking a little down on it


@dataclass(frozen=True)
class Pose:
    hx: float = 71.0  # the middle of the trap
    hy: float = 69.0
    yaw: float = 0.92
    roll: float = 0.0  # positive tips its nose up
    gape: float = 0.3  # how far each lobe opens, in radians
    wide: float = 1.0  # squash and stretch
    tall: float = 1.0
    bx: float = 20.0  # the bait
    by: float = 52.0
    ax: float = 52.0  # the top of the stalk's curl
    ay: float = 15.0
    fold: float = 0.0  # leaves folded up round everything
    lids: float = 0.5  # 0 wide open, 1 shut
    eyes: str = 'sly'
    dull: float = 0.0
    glint: float = 0.0  # 0..1: the star of light on the bait
    flare: float = 0.0  # bristles spread
    grin: float = 1.0  # the curl of the smile; below 0 it frowns
    foot: float = 76.0  # where the stem meets the roots
    sway: float = 0.0  # of the leaves


def blend(a: Pose, b: Pose, t: float, **extra) -> Pose:
    keep = {k: (lerp(v, getattr(b, k), t) if not isinstance(v, str) else v if t < 0.5 else getattr(b, k)) for k, v in vars(a).items()}
    return replace(Pose(**keep), **extra)


# ── The trap ───────────────────────────────────────────────────────────────────────────────────


class Trap:
    """Draws the two lobes, lips and bristles nearest first, then lays them on the canvas."""

    def __init__(self, p: Pose) -> None:
        self.p = p
        self.hit: dict = {}  # pixel: (depth, colour, part)
        self.cy, self.sy = math.cos(p.yaw), math.sin(p.yaw)
        self.cp, self.sp = math.cos(CAMERA), math.sin(CAMERA)
        self.cr, self.sr = math.cos(p.roll), math.sin(p.roll)

    def view(self, v):
        """From the trap's own (forward, side, up) to (right, down, near)."""
        f, s, u = v
        f, u = f * self.cr - u * self.sr, f * self.sr + u * self.cr
        x, d = -f * self.cy + s * self.sy, f * self.sy + s * self.cy
        return x, -(u * self.cp - d * self.sp), d * self.cp + u * self.sp

    def point(self, v):
        x, y, d = self.view(v)
        return self.p.hx + x * self.p.wide, self.p.hy + y * self.p.tall, d

    def jaw(self, v, side):
        """Swings a lobe open about the hinge at the back; side is 1 for the upper, -1 the lower."""
        a = self.p.gape * side * (1.0 if side > 0 else 0.8)
        c, s = math.cos(a), math.sin(a)
        f = v[0] + LONG
        return f * c - v[2] * s - LONG, v[1], f * s + v[2] * c

    def smile(self, t):
        """The rim is no flat line: it dips where we see its middle and curls up at the corners (or down, hurt)."""
        return (19 * ((1 - math.cos(t - 0.5)) / 2) ** 1.25 - 5.5) * self.p.grin

    def lobe(self, t, e, side, inset=1.0):
        """A place on a lobe: t round the rim from the front, e up to the crown."""
        h = UP if side > 0 else LOW
        ce, se = math.cos(e), math.sin(e)
        # The edge flares out like a leaf's, in soft scallops.
        rim = (max(ce, 0.0) ** 0.8 + 0.1 * max(0.0, 1 - e / 0.35) ** 2 * (1 + 0.35 * math.cos(t * 8))) * inset
        return self.jaw((LONG * math.cos(t) * rim, WIDE * math.sin(t) * rim, side * h * se * inset + self.smile(t) * ce), side)

    def outward(self, t, e, side):
        """Which way the lobe faces there, as seen: across its own slope in both directions."""
        e = min(e, 1.5)
        v, a, b = (self.lobe(*q, side) for q in ((t, e), (t + 0.02, e), (t, e + 0.02)))
        (ax, ay, az), (bx, by, bz) = ([m - n for m, n in zip(q, v)] for q in (a, b))
        n = (ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx)
        k = (math.sqrt(sum(q * q for q in n)) or 1.0) * side
        return self.view([q / k for q in n])

    def dot(self, x, y, d, color, part):
        q = (int(math.floor(x)), int(math.floor(y)))
        if q not in self.hit or d > self.hit[q][0]:
            self.hit[q] = (d, color, part)

    def shells(self):
        nt, ne = 300, 58
        for side in (1, -1):
            for i in range(nt):
                t = i / nt * math.tau
                for j in range(ne):
                    e = j / (ne - 1) * math.pi / 2
                    v = self.lobe(t, e, side)
                    x, y, d = self.point(v)
                    nx, ny, nz = self.outward(t, e, side)
                    if nz > 0:
                        lit = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
                        k = sum(lit > b for b in (0.0, 0.3, 0.62, 0.9))
                        # A leaf's midrib over the crown, side veins off it, and a wine blush at the rim.
                        fw, sw = v[0] / LONG, abs(v[1]) / WIDE
                        if side > 0 and sw < 0.035:
                            k = min(4, k + 1)
                        elif side > 0 and abs((fw * 3.2 + sw * 1.9) % 1 - 0.5) < 0.07 and sw > 0.05 and k > 0:
                            k -= 1
                        self.dot(x, y, d, BLUSH[min(k, 3)] if j < 6 else LEAF[k], ('out', side))
                    else:
                        x, y, d = self.point(self.lobe(t, e, side, 0.93))
                        # Deepest at the back of the mouth, brighter towards the lips.
                        deep = j / (ne - 1)
                        front = (1 + math.cos(t)) / 2
                        k = sum((1 - deep) * 0.55 + (0.5 if side < 0 else 0.22) * front + 0.1 > b for b in (0.2, 0.42, 0.66, 0.92))
                        self.dot(x, y, d, MAW[k], ('in', side))

    def blob(self, v, r, tones, part, lift=0.0):
        x, y, d = self.point(v)
        for (px, py), (h, nx, ny, nz, _, _) in ball(x, y, r).items():
            lit = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
            k = sum(lit > b for b in (0.05, 0.45, 0.8)[: len(tones) - 1])
            q = (px, py)
            z = d + h + lift
            if q not in self.hit or z > self.hit[q][0]:
                self.hit[q] = (z, tones[k], part)

    def rims(self):
        for side in (1, -1):
            for i in range(220):
                v = self.lobe(i / 220 * math.tau, 0.0, side)
                self.blob(v, 1.7, LIP, ('lip', side))
            count = 7
            for i in range(count):
                # The two rows stand in each other's gaps.
                t = ((i + (0.5 if side > 0 else 0.0)) / count - 0.5) * 4.0 + (0.0 if side > 0 else 0.25)
                v = self.lobe(t, 0.0, side)
                ct, st = math.cos(t), math.sin(t)
                steps = 12
                for k in range(steps + 1):
                    q = k / steps
                    out = (5 + 4 * self.p.flare) * math.sin(q * 1.5)
                    over = 6.5 * q * (1 - 0.7 * self.p.flare)
                    a = self.p.gape * side * 0.7
                    f, u = out * ct, -side * over
                    w = (v[0] + f * math.cos(a) - u * math.sin(a), v[1] + out * st, v[2] + f * math.sin(a) + u * math.cos(a))
                    self.blob(w, 2.2 + 0.15 * q, TIP if q > 0.66 else BRISTLE, ('bristle', side, i), 1.0)

    def onto(self, c: Canvas) -> None:
        self.shells()
        self.rims()
        for (x, y), mine in list(self.hit.items()):  # a lone pixel joins what is round it
            round_it = [self.hit.get(q) for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))]
            if all(o and o[2] != mine[2] for o in round_it) and len({o[2] for o in round_it}) == 1:
                self.hit[(x, y)] = round_it[0]
        edges = {'out': LEAF_EDGE, 'in': MAW[0], 'lip': BRISTLE_EDGE, 'bristle': BRISTLE_EDGE}
        for (x, y), (d, color, part) in self.hit.items():
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                o = self.hit.get(q)
                # A dark line behind whatever stands in front.
                if o and o[2] != part and o[0] > d + 0.8 and (o[2][0] == 'bristle' or part[0] == 'out'):
                    color = edges[o[2][0]]
                    break
            c.put([(x, y)], color, edges[part[0]])

    def crown(self, t, e):
        return self.point(self.lobe(t, e, 1))


def eye(c: Canvas, x: float, y: float, r: float, inner: int, p: Pose) -> None:
    """A bulging eye under a heavy lid; `inner` is the way to the other eye (1 right, -1 left)."""
    lid = c.solid(ball(x, y, r + 1.3, r + 1.0), LEAF[1:], LEAF_EDGE, bands=(0.15, 0.5, 0.82))
    if p.eyes == 'wince':
        for dy in (-1, 0, 1):
            c.put(curve([(x - inner * r * 0.7, y - r * 0.6 + dy), (x + inner * r * 0.6, y + dy), (x - inner * r * 0.7, y + r * 0.6 + dy)], 24), INK)
        return
    white = [q for q in disc(x, y + 0.6, r, r - 0.3)]
    line_y = lambda px: y - r + 2 * r * p.lids + 0.28 * inner * (px - x)
    shown = {q for q in white if q[1] + 0.5 > line_y(q[0])}
    c.put(fine(shown), EYE[1], LEAF_EDGE)
    c.put(fine(q for q in shown if q[1] > y + r * 0.45), EYE[0], LEAF_EDGE)
    px, py = x - r * 0.3, y + r * 0.22
    c.put(fine(disc(px, py, r * 0.56, r * 0.68) & shown), IRIS[0], LEAF_EDGE)
    c.put(fine(disc(px, py + 1.4, r * 0.42, r * 0.36) & shown), IRIS[1], LEAF_EDGE)
    c.put(fine(disc(px, py, r * 0.26, r * 0.46) & shown), INK, LEAF_EDGE)
    c.put(fine(q for q in white if q not in shown and (q[0], q[1] + 1) in shown), INK, LEAF_EDGE)
    gx, gy = int(px + 1), int(max(py - 1, line_y(px) + 1))
    c.put([q for q in ((gx, gy), (gx + 1, gy)) if q in shown], hexc('ffffff'), LEAF_EDGE)


# ── The rest of the plant ──────────────────────────────────────────────────────────────────────


BROAD = (0.25, 0.8, 1.0, 0.72, 0.12)


def leaf_body(pts, width: float, shape=BROAD):
    path = spline([(float(x), float(y)) for x, y in pts], 8)
    n = len(path) - 1
    body = []
    for i, (x, y) in enumerate(path):
        q = i / n * (len(shape) - 1)
        k = min(len(shape) - 2, int(q))
        body.append((x, y, max(0.6, width * lerp(shape[k], shape[k + 1], ease(q - k)))))
    return body


def leaf(c: Canvas, pts, width: float, tones, shape=BROAD) -> None:
    """A broad leaf along the points, with a pale midrib."""
    surf = tube(leaf_body(pts, width, shape), 0, depth=0.5)
    c.solid(surf, tones, LEAF_EDGE, bands=(0.05, 0.3, 0.62, 0.93))
    c.smooth(tones, surf, 4)
    c.put([q for q in curve(pts, 40) if q in surf][2:-3], tones[4], LEAF_EDGE)


def star(c: Canvas, x: float, y: float, r: float, turn: float = 0.0, points: int = 4, pinch: float = 0.16, color=GOLD[4]) -> None:
    pts = []
    for i in range(points * 2):
        a = turn + i / (points * 2) * math.tau - math.pi / 2
        k = r if i % 2 == 0 else r * pinch + 0.5
        pts.append((x + 0.5 + math.cos(a) * k, y + 0.5 + math.sin(a) * k))
    c.put(poly(pts), color)


def bait(c: Canvas, x: float, y: float, p: Pose) -> None:
    """A plump golden drop, pointed below, hung from a little leafy cap."""
    tones = [tuple(int(lerp(a, b, p.dull)) for a, b in zip(g, d)) for g, d in zip(GOLD, DULL)]
    c.solid(tube([(x, y - 0.5, 8.2), (x, y + 2.5, 7.4), (x, y + 7.5, 3.8), (x, y + 11, 1.0)], 3), tones, GOLD_EDGE, bands=(-0.05, 0.2, 0.55, 0.93))
    for dx in (-5, 0, 5):
        c.solid(tube([(x, y - 9, 2.0), (x + dx * 0.7, y - 7, 2.0), (x + dx * 1.15, y - 4.5 + (dx == 0), 0.9)], 4), STEM, LEAF_EDGE)
    if p.dull < 0.5:
        c.put(fine(disc(x - 2.8, y - 1, 1.6, 2.4)), GOLD[4], GOLD_EDGE)


def rays(c: Canvas, x: float, y: float, k: float) -> None:
    """Short strokes of light round the bait, reaching out as k grows."""
    for i in range(8):
        a = i / 8 * math.tau + math.pi / 8
        r0, r1 = 12.5 + 2 * k, 12.5 + 2 * k + 1 + 3 * k
        pts = [(x + math.cos(a) * r, y + 1 + math.sin(a) * r) for r in (r0, (r0 + r1) / 2, r1)]
        c.put([q for q in {(int(u), int(v)) for u, v in pts} if q not in c.px and 1 < q[0] < 126 and q[1] > 1], GOLD[3])


def root(c: Canvas, x0: float, x1: float, lift: float, far: bool, tipx: float = 0.0) -> None:
    """A stubby root from the foot of the stem to the ground at x1, its tip curling along it."""
    y1 = GY - 2.2 - lift
    way = 1 if x1 > x0 else -1
    tones = ROOT[:4] if far else ROOT
    c.solid(
        tube([(x0, 108, 4.4), (lerp(x0, x1, 0.45), 106.5 - lift * 1.2, 4.0), (lerp(x0, x1, 0.85), lerp(108, y1, 0.75), 3.1), (x1, y1, 2.3), (x1 + way * 5 + tipx, y1 + 0.4 - lift * 0.3, 1.5)], 6),
        tones, ROOT_EDGE,
    )


REST_ROOTS = ((-24, 0.0), (-11, 0.0), (11, 0.0), (23, 0.0))


def plant(p: Pose, roots=REST_ROOTS, over=None) -> Image.Image:
    c = Canvas()
    fx, k = p.foot, ease(p.fold)
    hx, hy = p.hx, p.hy
    bx, by = p.bx, p.by

    def folded(rest, shut):
        return [(lerp(a[0], b[0], k), lerp(a[1], b[1], k)) for a, b in zip(rest, shut)]

    # Two leaves behind, and the stalk rising from behind the trap.
    s = p.sway
    leaf(c, folded([(fx - 2, 108), (fx - 22, 99 + s), (fx - 40, 104 + s * 2)], [(fx - 4, 106), (fx - 25, 74), (fx - 15, 31)]), lerp(6, 13, k), FAR_LEAF)
    leaf(c, folded([(fx + 2, 108), (fx + 22, 95 - s), (fx + 37, 99 - s * 2)], [(fx + 4, 106), (fx + 24, 74), (fx + 12, 29)]), lerp(6.5, 13, k), FAR_LEAF)
    reach = hx + lerp(33, 20, k) - p.ax
    stalk = [(hx + 15, hy + 9, 3.4), (hx + lerp(33, 20, k), hy - 12, 3.0), (p.ax + reach * 0.5 + 6, p.ay + 7 + max(0.0, 34 - reach) * 0.2, 2.6), (p.ax, p.ay, 2.2), (lerp(p.ax, bx, 0.78), lerp(p.ay, by - 9, 0.3), 1.8), (bx, by - 8, 1.5)]
    c.solid(tube(stalk, 8), STEM, LEAF_EDGE)
    if k < 0.5:  # a pair of small leaves on the stalk
        x, y = stalk[2][0], stalk[2][1]
        leaf(c, [(x, y), (x + 7, y - 4), (x + 14, y - 2 + s)], 3.6, LEAF)

    if k < 0.6:  # sepals behind the trap, like a collar; they tip back with the upper lobe
        turn, q = p.roll + max(0.0, p.gape - 0.36), 1 - k
        for a, far, w in ((0.1, 27, 6), (0.75, 35, 8), (1.3, 42, 8.5), (1.85, 42, 7)):
            a -= turn
            x, y = hx + 13, hy + 3
            far = far * q * (0.5 + 0.5 * p.tall)
            leaf(c, [(min(x + math.cos(a) * far * d + bend, 117.5), y - math.sin(a) * far * d + (1 - d) * 2) for d, bend in ((0.35, 0), (0.7, 1.5), (1.0, 3 + s * 0.6))], w * q, FAR_LEAF, (0.8, 1.0, 0.95, 0.6, 0.08))

    for i, (dx, lift) in enumerate(roots):
        if i in (1, 2):
            root(c, fx + (dx > 0) * 4 - 2, fx + dx, lift, True)
    c.solid(tube([(fx, 111, 8.5), (lerp(fx, hx + 6, 0.35), 102, 6.5), (hx + 8, hy + 8, 8)], 6), STEM, LEAF_EDGE)
    for i, (dx, lift) in enumerate(roots):
        if i in (0, 3):
            root(c, fx + (4 if dx > 0 else -4), fx + dx, lift, False)

    trap = Trap(p)
    if p.fold > 0.9:  # out of sight in the bud
        c.solid(ball(fx - 1, 74, 15, 32), LEAF[:1], LEAF_EDGE)
    else:
        trap.onto(c)
    for t, r, inner in ((-0.62, 6.0, 1), (0.5, 6.8, -1)) if p.fold < 0.9 else ():
        x, y, _ = trap.crown(t, 0.62)
        # On screen the far eye is the left one.
        eye(c, x, y - 1, r, inner, p)

    if over:
        over(c)
    if k < 0.75:
        bait(c, bx, by, p)
    # The leaves in front lie on the ground, or fold up and shut.
    near = folded([(fx + 1, 110), (fx + 14, 106 + s), (fx + 30, 113 + s)], [(fx + 7, 110), (fx + 12, 80), (fx + 6, 36)])
    left = folded([(fx - 1, 110), (fx - 15, 107 - s), (fx - 31, 114 - s)], [(fx - 6, 110), (fx - 18, 80), (fx - 11, 38)])
    shut = p.fold > 0.9
    g = p.glint if shut else 0.0
    if shut:  # the bait's light shines out between the tips
        c.solid(ball(fx - 1, 41 - g, 8 + 0.6 * g, 9 + 0.8 * g), GOLD[1:], GOLD_EDGE, bands=(0.0, 0.35, 0.8))
    leaf(c, left, lerp(5.5, 14 - 0.5 * g, k), LEAF)
    if shut:  # and through the seam where one leaf laps over the other
        under = tube([(x, y, w + (1.8 + 0.8 * g) * math.sin(math.pi * max(0.0, min(1.0, (y - 50) / 50)))) for x, y, w in leaf_body(near, 15 - 0.5 * g)], 0)
        c.put(fine(q for q in under if q[0] < fx + 2 and 52 < q[1] < 98 and q in c.px), GOLD[2 if g < 1 else 3], GOLD_EDGE)
    leaf(c, near, lerp(5.5, 15 - 0.5 * g, k), LEAF)
    c.outline()
    if k < 0.5 and p.dull < 0.5:
        rays(c, bx, by, 0.3 + 0.7 * p.glint)
        if p.glint > 0.25:
            star(c, bx - 3, by - 3, 3 + 7 * p.glint)
    if shut:
        for i in range(7):
            a = -math.pi / 2 + (i - 3) * 0.42
            for d in range(2 + int(2.2 * g)):
                x, y = int(fx - 1 + math.cos(a) * (15 + 1.5 * g + d)), int(41 + math.sin(a) * (18 + 1.5 * g + d))
                if (x, y) not in c.px:
                    c.put([(x, y)], GOLD[3])
    return c.image()


# ── Animations ─────────────────────────────────────────────────────────────────────────────────

REST = Pose()


def idle(f: int) -> Image.Image:
    w, w2 = wave01(f, 8), wave01(f, 8, 0.25)
    glint = (0.0, 0.3, 1.0, 0.45, 0.0, 0.0, 0.5, 0.15)[f]
    return plant(replace(
        REST, hx=71 + w, hy=69 - w2 * 1.2, gape=0.26 + 0.12 * w2, roll=0.05 * w2, bx=20 + 3.5 * w, by=52 + 1.5 * w2,
        ax=52 + w, ay=15 + w2, glint=glint, lids=0.5 + 0.06 * w2, sway=1.2 * w, tall=1 + 0.02 * w2, wide=1 - 0.015 * w2,
    ))


OFFER = replace(REST, hx=75, hy=70, gape=0.36, bx=14, by=58, ax=48, ay=18, glint=1.0, lids=0.58)
DRAWN = replace(REST, hx=82, hy=73, yaw=0.8, roll=0.28, gape=0.5, wide=0.95, tall=1.03, bx=36, by=24, ax=66, ay=13, lids=0.3, glint=0.3, foot=78, flare=0.5)
LEAP = replace(REST, hx=60, hy=73, yaw=0.62, roll=0.1, gape=0.72, wide=1.04, tall=0.97, bx=27, by=22, ax=57, ay=14, lids=0.1, flare=0.7, foot=75)
SNAP = replace(REST, hx=43, hy=74, yaw=0.62, roll=-0.08, gape=0.0, wide=1.08, tall=0.92, bx=34, by=27, ax=57, ay=14, lids=0.45, glint=0.2, foot=73)


def attack(f: int) -> Image.Image:
    p = (
        blend(REST, OFFER, 0.6, glint=0.5), OFFER, DRAWN, LEAP, SNAP,
        replace(SNAP, hx=45, hy=72, wide=1.0, tall=1.0, gape=0.03, bx=28, by=31, lids=0.58),
        blend(SNAP, REST, 0.55, gape=0.1, by=32, ay=14), blend(SNAP, REST, 0.88, gape=0.2),
    )[f]
    im = plant(p)
    if f in (4, 5):
        c = Canvas()
        for a, r0, r1 in ((2.35, 37, 46), (2.75, 38, 45), (3.5, 38, 45), (3.95, 36, 46)) if f == 4 else ((2.35, 44, 47), (3.95, 43, 47)):
            for i in range(10):
                r = lerp(r0, r1, i / 9)
                x, y = 44 + math.cos(a) * r, 74 - math.sin(a) * r
                if x > 2:
                    c.put([(x, y), (x, y + 1)], GOLD[3] if f == 4 else GOLD[2])
        back = c.image()
        back.alpha_composite(im)
        im = back
    return im


OUCH = replace(REST, hx=78, hy=75, yaw=0.85, roll=0.22, gape=0.16, wide=1.06, tall=0.88, bx=36, by=38, ax=66, ay=22, eyes='wince', dull=1.0, flare=0.6, grin=-0.55, foot=77, sway=2.5)


def hurt(f: int) -> Image.Image:
    p = (
        OUCH, replace(OUCH, hx=80, hy=76, bx=42, by=36),
        replace(OUCH, hx=76, hy=75, tall=0.92, wide=1.03, bx=26, by=54, ax=56, ay=24, roll=0.08, gape=0.12),
        blend(OUCH, REST, 0.65, eyes='sly', lids=0.68, dull=0.4, flare=0.2, grin=0.5),
    )[f]
    im = plant(p)
    return flash(im, 0.62) if f == 0 else im


def frame(state: str, f: int) -> Image.Image:
    assert f < FRAMES[state]
    return {'idle': idle, 'attack': attack, 'hurt': hurt}[state](f)


def move(f: int) -> Image.Image:
    """Roots reach forward, grip, and haul the rest along after them."""
    roots = []
    for i, (dx, _) in enumerate(REST_ROOTS):
        q = (f / 8 + (0.0, 0.5, 0.0, 0.5)[i]) % 1
        # Five frames of the eight on the ground sliding back, three in the air reaching forward.
        on = q < 0.625
        reach = 1 - 2 * q / 0.625 if on else -math.cos((q - 0.625) / 0.375 * math.pi)
        roots.append((dx - 7 * reach, 0.0 if on else 8 * math.sin((q - 0.625) / 0.375 * math.pi)))
    w, w2 = wave01(f, 8), wave01(f, 8, 0.25)
    d, d2 = wave01(f * 2, 8), wave01(f * 2, 8, 0.25)
    return plant(replace(
        REST, hx=70 - 3.5 * w, hy=70 + 2.2 * d2, roll=-0.07 * w, gape=0.2 + 0.07 * d, bx=21 + 4.5 * w2, by=52 + 4 * d,
        ax=51 - 2 * w, ay=17 + 2 * d2, foot=76 - 1.5 * w, sway=2 * d, glint=max(0.0, w2) * 0.7, wide=1 + 0.03 * d2, tall=1 - 0.04 * d2,
    ), roots)


SHUT = replace(REST, hx=72, hy=72, gape=0.0, wide=0.72, tall=0.9, bx=75, by=41, ax=80, ay=44, fold=1.0, lids=1.0)


def guard(f: int) -> Image.Image:
    if f in (0, 1, 7, 6):
        t = {0: 0.3, 1: 0.62, 6: 0.62, 7: 0.3}[f]
        p = blend(REST, SHUT, t, lids=0.8)
    else:
        p = replace(SHUT, glint=(0.0, 0.0, 0.0, 1.2, 2.4, 1.2)[f])
    return plant(p)


def trick(f: int) -> Image.Image:
    wind = replace(REST, hx=78, hy=71, gape=0.14, bx=44, by=30, ax=68, ay=13, lids=0.62, glint=0.3)
    show = replace(REST, hx=74, hy=69, gape=0.42, bx=33, by=52, ax=56, ay=16, lids=0.68, glint=0.0)
    p = (
        blend(REST, wind, 0.5), wind, replace(wind, bx=47, by=28, glint=0.8), blend(wind, show, 0.6, glint=1.0), show, replace(show, bx=31),
        blend(show, REST, 0.5, glint=0.5), blend(show, REST, 0.85, glint=0.2),
    )[f]
    im = plant(p)
    if f in (4, 5, 6):
        c = Canvas()
        x, y = p.bx, p.by + 1
        r = {4: 31, 5: 26, 6: 17}[f]
        turn = {4: 0.0, 5: 0.2, 6: 0.3}[f]
        if f < 6:
            star(c, x, y, r, turn, 12, 0.5, GOLD[1])
            star(c, x, y, r * 0.84, turn, 12, 0.5, GOLD[2])
            star(c, x, y, r * 0.64, turn, 12, 0.5, GOLD[3])
        else:
            for i in range(9):
                a = i / 9 * math.tau
                star(c, x + math.cos(a) * r, y + math.sin(a) * r, 2.5, 0, 4, 0.1, GOLD[3])
        back = c.image()
        back.alpha_composite(im)
        im = back
    return im


EXTRAS = {'move': move, 'guard': guard, 'trick': trick}
