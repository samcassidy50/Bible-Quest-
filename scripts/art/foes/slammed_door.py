"""
The Slammed Door (being shut out, refusing to listen): a heavy old plank door with iron bands in a
rough stone frame, a keyhole for a nose and iron brows, stomping on two stone feet. It throws itself
wide open and slams. Behind it there is only plain darkness; when it is beaten it opens to warm light.
Its second, heavy attack: it bolts itself shut until it glows through every crack, then jumps and falls
flat on its face like a toppled door.

The door and its frame are boxes in depth, turned three-quarters to the left and seen through a small
perspective camera, so the door really swings on its hinges and covers what is behind it. A guide
sheet: the game's sheet is a smooth redraw (/smooth-foe).
"""

from __future__ import annotations

import math

from foe_engine import GY, Canvas, ball, ease, flash, hexc, lerp, mix, noise, poly, ramp, tube, union, wave01
from paint_foes import FRAMES, WHITE

WOOD = ramp('3d2013', '66371d', '8f5428', 'b87638', 'd99c52')
IRON = ramp('23232e', '3b3c4b', '5a5d70', '8a8ea3', 'c9cede')
STONE = ramp('5a4a3f', '85705c', 'ab9478', 'cdb996', 'ebdcbb')
FAR = ramp('43372f', '64533f', '85705c', 'a48d72', 'bfa988')  # the foot farther away
EYE = ramp('fff6da', 'd9bd8a', '1c1118')
MOUTH = ramp('1c0c10', '4a1a1e')
DUST = ramp('8d7a68', 'b8a68f', 'dccdb4', 'f4ead6')
DUST_EDGE = hexc('5a4a3f')
GLOW = ramp('f0a63c', 'ffd069', 'ffeaa6', 'fffbe6')
HOT = ramp('b8381a', 'f0702a', 'ffb63e', 'ffe89a')  # shut in, and glowing through the cracks
DARK = hexc('17111c')
EDGE = hexc('20130f')

HOME = 69.0  # where the middle of the frame stands
YAW_DEG = 32
YAW = math.radians(YAW_DEG)  # how far it is turned to the left
EYE_UP, FAR_OFF = 150.0, 420.0  # the camera: its height over the ground, and how far away it is
LIGHT = (-0.55, 0.62, 0.56)  # here y points up

DOOR_W, DOOR_H, THICK = 50.0, 62.0, 8.0
SILL, POST, DEEP = 6.0, 9.5, 9.0  # the stone frame: threshold, post width, half its depth
CELL = 128
LEG = 17.0  # how high the frame rides over the ground
TOES = 13.0  # how far in front of its middle it touches the ground when it topples

Vec = tuple[float, float, float]


def sub(a: Vec, b: Vec) -> Vec:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def dot(a: Vec, b: Vec) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a: Vec, b: Vec) -> Vec:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


class Scene:
    """Flat faces in depth: the nearest one wins at each pixel. World x is measured from HOME, y up."""

    def __init__(self) -> None:
        self.near: dict = {}  # pixel -> (z, colour, part)
        self.part = 0

    @staticmethod
    def project(p: Vec) -> tuple[float, float]:
        k = FAR_OFF / (FAR_OFF - p[2])
        return HOME + p[0] * k, GY - (EYE_UP + (p[1] - EYE_UP) * k)

    def face(self, o: Vec, pu: Vec, pv: Vec, w: float, h: float, paint) -> None:
        """The rectangle from `o` to `pu` (w long) and `pv` (h long); `paint(u, v, tone)` gives its colour."""
        U, V = sub(pu, o), sub(pv, o)
        n = cross(U, V)
        cam = (0.0, EYE_UP, FAR_OFF)
        if dot(n, sub(cam, o)) <= 0:
            return
        size = math.sqrt(dot(n, n))
        tone = 1.0 + 3.0 * max(-0.2, dot(n, LIGHT) / size)  # about 0.5 in shade to 4 facing the light
        corners = [self.project(q) for q in (o, pu, pv, (pu[0] + V[0], pu[1] + V[1], pu[2] + V[2]))]
        s = sub(cam, o)
        for y in range(int(min(q[1] for q in corners)) - 1, int(max(q[1] for q in corners)) + 2):
            for x in range(int(min(q[0] for q in corners)) - 1, int(max(q[0] for q in corners)) + 2):
                d = (x + 0.5 - HOME, GY - y - 0.5 - EYE_UP, -FAR_OFF)
                m = cross(d, V)
                det = dot(U, m)
                if abs(det) < 1e-9:
                    continue
                a, b = dot(s, m) / det, dot(d, cross(s, U)) / det
                if not (0 <= a <= 1 and 0 <= b <= 1):
                    continue
                z = o[2] + a * U[2] + b * V[2]
                if (x, y) in self.near and self.near[(x, y)][0] >= z:
                    continue
                colour = paint(a * w, b * h, tone)
                if colour is not None:
                    self.near[(x, y)] = (z, colour, self.part)

    def box(self, at, lo: Vec, hi: Vec, side, front=None, back=None) -> None:
        """A box between two corners of the space `at` maps to the world; `side(w, h)` makes a face's paint."""
        self.part += 1
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        w, h, t = x1 - x0, y1 - y0, z1 - z0
        faces = (
            ((x0, y0, z1), (x1, y0, z1), (x0, y1, z1), w, h, front),
            ((x1, y0, z0), (x0, y0, z0), (x1, y1, z0), w, h, back),
            ((x1, y0, z1), (x1, y0, z0), (x1, y1, z1), t, h, None),
            ((x0, y0, z0), (x0, y0, z1), (x0, y1, z0), t, h, None),
            ((x0, y1, z1), (x1, y1, z1), (x0, y1, z0), w, t, None),
        )
        for o, u, v, fw, fh, own in faces:
            self.face(at(o), at(u), at(v), fw, fh, own or side(fw, fh))

    def paint(self, c: Canvas) -> None:
        for (x, y), (z, colour, part) in self.near.items():
            hidden = any(q in self.near and self.near[q][2] != part and self.near[q][0] - z > 5 for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
            c.put([(x, y)], EDGE if hidden else colour, EDGE)


def pick(tones: list, t: float):
    return tones[max(0, min(len(tones) - 1, int(round(t))))]


# ── What the faces look like ───────────────────────────────────────────────────────────────────


def stone(salt: int):
    """A rough block: worn corners, a lit top edge, a dark joint, a few pits."""
    def side(w: float, h: float):
        def paint(u: float, v: float, tone: float):
            du, dv = min(u, w - u), min(v, h - v)
            if du + dv < 1.6:
                return None
            if dv < 0.7 or du < 0.5:
                return STONE[0]
            t = tone
            if h - v < 2.2 or u < 1.8:
                t += 1
            elif v < 2.2 or w - u < 1.8:
                t -= 1
            if noise(int(u / 2.6), int(v / 1.7), salt) > 0.9 and du > 2 and dv > 2:
                t -= 1
            return pick(STONE, t)
        return paint
    return side


def iron_at(u: float, v: float, half: float, t: float, stud: float | None) -> tuple:
    """A strap's colour `v` from its middle; `stud` is how far along to the nearest stud."""
    if stud is not None and stud * stud + v * v < 3.2:
        return IRON[4] if stud < 0.4 and v > -0.4 else IRON[3] if v > -1 else IRON[0]
    if abs(v) > half - 0.8:
        return IRON[3] if v > 0 and t > 1.6 else IRON[0]
    return IRON[1]


def ember(heat: float):
    return HOT[max(0, min(3, int(heat * 4 - 0.4)))]


def plank_tone(u: float, v: float, t: float, heat: float = 0.0):
    """Five upright planks with grain, a dark gap between them (glowing with `heat`, 0..1)."""
    i, r = divmod(u, 10.0)
    if r < (0.9 if heat < 0.6 else 1.4):
        return ember(heat - 0.25 * noise(int(i), int(v / 5), 8)) if heat > 0.2 else WOOD[0]
    if heat > 0.5 and (r < 2.4 or r > 9.0):
        return mix(WOOD[3], HOT[1], 0.6 * heat)
    t += (-0.25, 0.3, -0.1, 0.35, -0.35)[int(i) % 5] - 0.9 * heat
    if r < 2.1:
        t += 0.8
    elif r > 8.8:
        t -= 0.8
    elif noise(int(r / 1.4), int((v + 7 * i) / 9), 5) > 0.72:
        t -= 1
    return pick(WOOD, t)


def door_front(face: dict):
    """The face: iron brows, two eyes, the keyhole nose in its lock plate and a scowling mouth."""
    mode, look, gape = face['mode'], face['look'], face['gape']
    lb, rb, slant, frown = face['lb'], face['rb'], face['slant'], face['frown']
    heat = face['heat']
    crack = ember(heat) if heat > 0.2 else EDGE
    mid = DOOR_W / 2

    def paint(u: float, v: float, tone: float):
        if min(u, DOOR_W - u) < (0.9 if heat < 0.6 else 1.6) or min(v, DOOR_H - v) < (0.8 if heat < 0.6 else 1.5):
            return crack
        x = u - mid
        side = -1 if x < 0 else 1
        ax = abs(x)
        # Brows: two heavy straps that slope down to the nose (a negative slant lifts them, softened).
        bv = 47.5 + (lb if side < 0 else rb) + slant * (ax - 11) * 0.42
        if 2.2 < ax < 20.5 and abs(v - bv) < 3.3:
            if abs(v - bv) > 2.5 or ax < 3.1 or ax > 19.6:
                return EDGE
            return iron_at(u, v - bv, 2.7, tone, min(abs(ax - 6), abs(ax - 16.5)))
        # Eyes: under the brows.
        ex, ey = ax - 11.5, v - 40.5
        rx, ry = {'wide': (7.6, 7.2), 'soft': (6.8, 5.6)}.get(mode, (7.2, 5.6))
        if mode == 'shut':
            if abs(ex) < 6 and abs(abs(ey) - (ex + 6) * 0.36) < 1.0:  # > <
                return EDGE
        else:
            q = (ex / rx) ** 2 + (ey / ry) ** 2
            if q < 1 and v < bv:
                pr = 2.2 if mode == 'wide' else 2.8
                px, py = (x - side * 11.5) - look, ey + (0.6 if mode != 'soft' else 0)
                if px * px + py * py * 0.8 < pr * pr:
                    return EYE[0] if (px + 1.0) ** 2 + (py - 1.3) ** 2 < 0.5 else EYE[2]
                return EYE[1] if ey < -ry * 0.45 else EYE[0]
            if (ex / (rx + 1.3)) ** 2 + (ey / (ry + 1.3)) ** 2 < 1:
                return EDGE
        # The nose: a lock plate with a keyhole.
        nx, ny = x, v - 30
        if abs(nx) < 6.2 and abs(ny) < 7.4 and abs(nx) + abs(ny) < 12:
            if abs(nx) > 5.2 or abs(ny) > 6.4 or abs(nx) + abs(ny) > 11:
                return EDGE
            if nx * nx + (ny - 1.8) ** 2 < 6.8 or (-4.8 < ny < 1.8 and abs(nx) < 1.1 + (1.8 - ny) * 0.3):
                return HOT[3] if heat > 0.7 and abs(nx) < 1.4 else crack
            if heat > 0.5 and nx * nx + (ny + 0.6) ** 2 * 0.6 < 16:
                return mix(IRON[3], HOT[2], 0.75 * heat)
            return IRON[4] if ny > 5 or nx < -4 else IRON[2] if ny < -5 or nx > 4 else IRON[3]
        # The mouth: a split in the planks, turned down; it tears open on a roar, with splinter teeth.
        half = 14.5
        if ax < half:
            top = 19.5 - frown * 4.6 * (ax / half) ** 2 + 1.6 * gape
            low = top - 2.2 - gape * 9.5 * math.sqrt(max(0.0, 1 - (ax / half) ** 2))
            if low < v < top:
                if gape > 0.25:
                    tooth = 1 - abs((ax % 6.4) - 3.2) / 3.2
                    if top - v < 0.8:
                        return EDGE
                    if top - v < 0.8 + 3.6 * tooth and ax < 12.5:
                        return WOOD[4]
                    if v - low < 2.6 * (1 - tooth) and ax < 9 and gape > 0.6:
                        return WOOD[3]
                    if heat > 0.5:
                        return HOT[2] if v < lerp(low, top, 0.35) else HOT[1] if v < lerp(low, top, 0.7) else HOT[0]
                    return MOUTH[1] if v < lerp(low, top, 0.4) else MOUTH[0]
                return crack
            if low - 1.6 < v <= low:
                return pick(WOOD, tone + 1)  # the lower lip catches the light
        # Two straight iron bands, top and bottom.
        for bv in (57.2, 4.8):
            if abs(v - bv) < 3.6:
                if abs(v - bv) > 2.9:
                    return EDGE
                return iron_at(u, v - bv, 2.9, tone, min(abs(u - s) for s in (5, 15, 25, 35, 45)))
        return plank_tone(u, v, tone, heat)
    return paint


def door_back(u: float, v: float, tone: float):
    """The plain inside of the door: planks, two cross boards and a slanting brace."""
    tone = max(tone, 1.7)
    if min(u, DOOR_W - u) < 0.9 or min(v, DOOR_H - v) < 0.8:
        return EDGE
    for d, half in ((v - 53, 4.5), (v - 9, 4.5), ((v - 31) - (u - 25) * 0.8, 4.6)):
        if abs(d) < half and (half == 4.5 or 13.5 < v < 48.5):
            if abs(d) > half - 0.9:
                return EDGE
            return pick(WOOD, tone + (1.4 if d > half - 2.2 else 0.6))
    return plank_tone(u, v, tone - 0.4)


def door_edge(w: float, h: float):
    def paint(u: float, v: float, tone: float):
        if min(v, h - v) < 0.8 or min(u, w - u) < 0.6:
            return EDGE
        if any(abs(v - b) < 2.9 for b in (57.2, 4.8)) and h > 20:
            return pick(IRON, tone)
        return pick(WOOD, tone + 0.8)
    return paint


def iron_side(w: float, h: float):
    def paint(u: float, v: float, tone: float):
        if min(u, w - u) < 0.6 or v < 0.7:
            return IRON[0]
        return pick(IRON, tone + (1 if h - v < 1.6 else 0))
    return paint


# ── The whole door ─────────────────────────────────────────────────────────────────────────────

FACE = dict(mode='open', look=-2.2, gape=0.0, lb=0.0, rb=0.0, slant=1.0, frown=1.0, heat=0.0)


def egg(cx: float, cy: float, rx: float, ry: float, turn: float = 0.0) -> dict:
    """A ball that can be turned (radians, counter-clockwise on screen)."""
    if not turn:
        return ball(cx, cy, rx, ry)
    ct, st = math.cos(turn), math.sin(turn)
    out, reach = {}, max(rx, ry)
    for y in range(int(cy - reach) - 1, int(cy + reach) + 2):
        for x in range(int(cx - reach) - 1, int(cx + reach) + 2):
            ox, oy = x + 0.5 - cx, y + 0.5 - cy
            u, v = (ox * ct - oy * st) / rx, (ox * st + oy * ct) / ry
            q = u * u + v * v
            if q <= 1:
                out[(x, y)] = (min(rx, ry) * math.sqrt(1 - q), u * ct + v * st, -u * st + v * ct, math.sqrt(1 - q), 0.0, 0.0)
    return out


def foot(c: Canvas, x: float, y: float, top: tuple[float, float], tones: list, tip: float = 0.0, turn: float = 0.0) -> None:
    """A stone foot with three blunt toes to the left, on a short leg; `y` is its sole. `turn` tips it forward."""
    ct, st = math.cos(turn), math.sin(turn)

    def at(ox: float, oy: float) -> tuple[float, float]:
        return x + ox * ct + oy * st, y - ox * st + oy * ct

    def cut(surf: dict) -> dict:  # flat under the sole
        if not turn:
            return {p: v for p, v in surf.items() if p[1] < y}
        return {p: v for p, v in surf.items() if (p[0] + 0.5 - x) * st + (p[1] + 0.5 - y) * ct < 0.5}

    c.solid(tube([(top[0], top[1], 7.5), (*at(2, -7), 7.5)], smooth=0), tones, EDGE)
    c.solid(cut(union(egg(*at(1, -6.0), 12.0, 7.6, turn), egg(*at(4, -4.5), 10.5, 5.0, turn))), tones, EDGE)
    for i, (ox, r) in enumerate(((3.5, 4.0), (-3.5, 4.3), (-10.0, 4.4))):
        c.solid(cut(egg(*at(ox, -3.4 - tip * (i + 1) / 3), r + 0.4, r, turn)), tones, EDGE, lift=0.06)


def paint_door(
    c: Canvas,
    dx: float = 0.0,
    lift: float = 0.0,
    squash: float = 0.0,
    tilt: float = 0.0,
    swing: float = 0.0,
    steps: tuple[float, float] = (0.0, 0.0),
    yaw: float = 0.0,
    latch: bool = True,
    lit: float = 0.0,
    pitch: float = 0.0,
    dz: float = 0.0,
    loose: bool = False,
    view: float = 0.0,
    bolts: tuple = (None, None, 0.0),
    **face,
) -> None:
    """
    The door facing left. `tilt` leans it (radians, positive tips its top to the right, away from the
    hero), `swing` opens it (degrees), `steps` lifts the left and the right foot, `lift` the whole of
    it. `lit` (0..1) fills the doorway with light instead of darkness; the rest sets the face (FACE).
    `pitch` (degrees) topples it forward onto its face, about its toes, and `loose` lets its feet go with
    it; `dz` moves it away from the viewer, and `view` (degrees) looks at it from higher up. `bolts`: how far the extra top and bottom bolts are shot
    (0..1, None: not there) and how far the middle one has rattled loose.
    """
    turn = YAW + yaw
    cy, sy = math.cos(turn), math.sin(turn)
    ct, st = math.cos(tilt), math.sin(tilt)
    wide, tall = 1 + 0.05 * squash, 1 - 0.07 * squash
    leg = LEG - 5 * max(0.0, squash)
    cv, sv = math.cos(math.radians(view)), math.sin(math.radians(view))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

    def body(p: Vec) -> Vec:  # squash, turn to the left, lean about the ground, move
        x, y, z = p[0] * wide, leg + p[1] * tall, p[2]
        if pitch:
            y, z = y * cp - (z - TOES) * sp, TOES + y * sp + (z - TOES) * cp
        x, z = x * cy - z * sy, x * sy + z * cy
        x, y = x * ct + y * st, -x * st + y * ct
        z += dz
        if view:
            y, z = y * cv - z * sv, y * sv + z * cv
        return (x + dx, y + lift, z)

    a = math.radians(swing)
    ca, sa = math.cos(a), math.sin(a)

    def leaf(p: Vec) -> Vec:  # the door's own space: from its hinges on the left, from its front face back
        x, z = p[0] * ca - p[2] * sa, p[0] * sa + p[2] * ca
        return body((x - DOOR_W / 2, p[1] + SILL, z + DEEP + 1))

    # Feet: under the frame, the far (left) one first.
    for fx, fz, up, tones in ((-19, 2, steps[0], FAR), (19, 2, steps[1], STONE)):
        x, y = Scene.project((fx * cy - fz * sy + dx, 0, 0))
        hip = Scene.project(body((fx, 4, fz)))
        if loose:  # the foot goes with the body, its sole square to the leg
            sx, sy_ = Scene.project(body((fx, (up - leg) / tall, 0)))
            foot(c, sx, sy_, hip, tones, turn=math.atan2(sx - hip[0], sy_ - hip[1]))
            continue
        foot(c, x - 3, y - up - lift, hip, tones, tip=1.5 if up > 1 else 0)

    s = Scene()
    half, top = DOOR_W / 2, SILL + DOOR_H
    # The doorway: plain darkness, or at the end warm light.
    def beyond(u: float, v: float, tone: float):
        if lit <= 0:
            return DARK
        q = math.hypot((u - half) / half, (v - 26) / 40) + 0.7 * (1 - lit)
        return GLOW[3] if q < 0.75 else GLOW[2] if q < 1.05 else GLOW[1] if q < 1.3 else GLOW[0]
    s.face(body((-half, SILL, -DEEP + 1)), body((half, SILL, -DEEP + 1)), body((-half, top, -DEEP + 1)), DOOR_W, DOOR_H, beyond)
    if pitch > 45:  # seen from behind: the plain planks of its back, flush with the frame
        s.face(body((half, SILL, -DEEP + 0.5)), body((-half, SILL, -DEEP + 0.5)), body((half, top, -DEEP + 0.5)), DOOR_W, DOOR_H,
               lambda u, v, tone: door_back(u, v, 2.6))
    # The frame: a threshold, two posts of rough blocks, one long lintel.
    s.box(body, (-half - POST - 1, 0, -DEEP), (half + POST + 1, SILL, DEEP + 1), stone(1))
    for way in (-1, 1):
        y = SILL
        for i, tall_ in enumerate((17, 14, 18, 13) if way < 0 else (13, 18, 14, 17)):
            out = half + POST + (1.4 if (i + (way > 0)) % 2 else -0.6)
            lo, hi = (-out, -half) if way < 0 else (half, out)
            s.box(body, (lo, y, -DEEP), (hi, y + tall_, DEEP), stone(10 + i + 5 * way))
            y += tall_
    s.box(body, (-half - POST - 3, top, -DEEP - 1), (half + POST + 3, top + 11, DEEP + 2.5), stone(30))
    # The door, its hinges and its bolt.
    s.box(leaf, (0, 0.5, -THICK), (DOOR_W, DOOR_H, 0), door_edge, door_front({**FACE, **face}),
          lambda u, v, tone: door_back(u, v, tone + 1.6 * lit))
    for v in (4.8, 57.2):
        s.box(leaf, (-3.5, v - 4, -1), (2.5, v + 4, 3), iron_side)
    if latch:
        s.box(leaf, (39 - bolts[2], 25.5, 0), ((57 if swing < 3 else 51.5) - bolts[2], 30.5, 3), iron_side)
    for v, shot in ((48.5, bolts[0]), (11.5, bolts[1])):
        if shot is not None:
            s.box(leaf, (39 + 6 * shot, v, 0), (50 + 8 * shot, v + 5, 3), iron_side)
    s.paint(c)


def chips(c: Canvas, cx: float, cy: float, k: float, n: int, salt: int, spread: float = 44.0) -> None:
    """Splinters thrown up and falling (k = 0..1)."""
    for i in range(n):
        t = k * 1.3
        x = cx + (noise(i, 1, salt) - 0.5) * spread * t
        y = min(GY - 3, cy - (10 + noise(i, 2, salt) * 18) * t + 30 * t * t)
        a = noise(i, 3, salt) * 6 + 5 * t
        c.solid(tube([(x, y, 1.6), (x + math.cos(a) * 4, y + math.sin(a) * 4, 1.0)], smooth=0), WOOD[1:], EDGE, seam=False)


def dust(c: Canvas, x: float, k: float, way: int, salt: int, size: float = 1.0) -> None:
    """Dust rolling along the ground away from a stomp (k = 0..1)."""
    for i in range(4):
        r = (6.5 - i) * size * (1 - 0.75 * k) * (0.8 + 0.4 * noise(i, 2, salt))
        if r > 1.1:
            c.solid(ball(x + way * (i * 4.5 + 8 * ease(k)), GY - r - 5 * k * noise(i, 4, salt), r), DUST, DUST_EDGE, bands=(0.15, 0.45, 0.8), seam=False)


def shock(c: Canvas, x: float, y: float, r: float, width: float, reach: float = 0.95) -> None:
    """A curved blast of air thrown to the left, thick in the middle."""
    def arc(rad: float, w: float) -> list:
        out = [(x - math.cos(t / 10 * reach) * rad, y + math.sin(t / 10 * reach) * rad * 1.25) for t in range(-10, 11)]
        back = [(x - math.cos(t / 10 * reach) * (rad - w * (1 - (t / 10) ** 2)), y + math.sin(t / 10 * reach) * rad * 1.25) for t in range(10, -11, -1)]
        return out + back
    c.put(poly(arc(r, width)), WHITE, DUST[0])
    c.put(poly(arc(r - width * 0.6, width * 0.4)), DUST[2], DUST[0])


def frame(state: str, f: int):
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        # It rocks from foot to foot with a stomp each side; the door creaks open a crack on each lift.
        a = wave01(f, n)
        up = max(0.0, a)
        paint_door(c, dx=2.2 * a, tilt=0.055 * a, steps=(6 * up, 6 * max(0.0, -a)), squash=(0.45, 0, -0.1, 0, 0.45, 0, -0.1, 0)[f],
                   swing=(0, 4, 9, 5, 0, 2, 4, 2)[f], lb=1.6 * a, rb=-1.6 * a, look=(-2.2, -2.6, -3, -2.6, -2.2, -1.6, -1.2, -1.6)[f],
                   frown=1 + 0.25 * wave01(f, n, 0.1))
    elif state == 'attack':
        poses = (
            dict(dx=3, squash=0.8, tilt=0.03, slant=1.2),
            dict(dx=3, squash=0.1, tilt=0.1, swing=26, steps=(5, 0), mode='wide', gape=0.6),
            dict(dx=4, squash=-0.2, tilt=0.14, swing=104, steps=(10, 0), mode='wide', gape=1),
            dict(dx=-3, squash=-0.2, tilt=0.03, lift=5, swing=38, steps=(4, 0), mode='wide', gape=1),
            dict(dx=-9, squash=1.0, tilt=-0.1, mode='wide', gape=0.45, slant=1.25),
            dict(dx=-8, squash=0.5, tilt=-0.06, swing=7, mode='wide', gape=0.3, slant=1.2),
            dict(dx=-4, squash=0.1, tilt=0.02, swing=2, steps=(3, 0)),
            dict(dx=-1, squash=0.2),
        )
        if f == 4:
            dust(c, 92, 0.15, 1, 6)
            shock(c, 50, 74, 45, 9)
        elif f == 3:  # the air streaks behind the closing door
            for y, w in ((38, 1.6), (62, 2.2), (86, 1.6)):
                arc = [math.radians(YAW_DEG + t) for t in (98, 88, 78, 68)]
                c.solid(tube([(44 + 52 * math.cos(a), y + 7 * math.sin(a), w * k) for a, k in zip(arc, (0.3, 0.7, 1, 1))]), [DUST[2], WHITE], DUST[0])
        paint_door(c, **poses[f])
        if f == 4:
            dust(c, 26, 0.1, -1, 3)
        elif f == 5:
            shock(c, 48, 74, 45, 3.5, 0.6)
            dust(c, 24, 0.45, -1, 3)
        elif f == 6:
            dust(c, 24, 0.85, -1, 3)
    elif state == 'hurt':
        k = (1.0, 0.75, 0.4, 0.1)[f]
        paint_door(c, dx=4 * k, tilt=0.12 * k, squash=0.4 * k, swing=(16, 8, 11, 3)[f], steps=(5 * k, 0), mode='shut', gape=0.6 * k)
        if f < 3:
            chips(c, 48, 66, 0.25 + 0.25 * f, 4, 7, spread=60)
    else:
        soft = dict(mode='soft', slant=-0.7, frown=-0.5, lb=2, rb=2, look=-1)
        poses = (
            dict(dx=3, tilt=0.09, squash=0.4, mode='shut', gape=0.4),
            dict(dx=2, tilt=0.03, squash=0.3, mode='soft', slant=0.0, frown=0.2, lb=1, rb=1, look=-1),
            dict(dx=1, latch=False, swing=14, lit=0.5, **soft),
            dict(dx=3, latch=False, swing=36, lit=0.8, **soft),
            dict(dx=6, latch=False, swing=106, lit=1.0, **soft),
            dict(dx=7, latch=False, swing=110, lit=1.0, **soft),
        )
        if f < 6:
            paint_door(c, **poses[f])
        c.outline()
        if f == 5:
            for p, col in c.px.items():
                c.px[p] = mix(col, GLOW[2], 0.5)
        if f == 6:  # only the light is left, closing up like the last gap of a door
            for half, tone in ((8, 1), (5.5, 2), (3, 3)):
                c.put(poly([(80 - half, 41 - half), (80 + half, 44 - half), (80 + half, 96 + half), (80 - half, 92 + half)]), GLOW[tone], GLOW[0])
        for i in range((0, 0, 0, 3, 7, 12, 14, 7)[f]):  # motes of light drifting up and away
            k = max(0.0, (f - 3 + noise(i, 1, 4)) / 5)
            x, y = 80 + (noise(i, 2, 4) - 0.5) * (30 + 60 * k), 104 - noise(i, 3, 4) * 56 - 22 * k
            c.solid(ball(x, y, 2.8 * (1 - 0.55 * k)), GLOW, GLOW[0], seam=False)
        return c.image()
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


def sparks(c: Canvas, f: int, n: int, salt: int) -> None:
    """Hot flecks rising off the cracks; they loop over charge frames 4-7."""
    for i in range(n):
        k = ((f % 4) / 4 + noise(i, 1, salt)) % 1.0
        x, y = 32 + (i + 0.6 * noise(i, 2, salt)) * 76 / n + 3 * math.sin(k * 5 + i), 24 - noise(i, 3, salt) * 6 - 26 * k
        r = 2.7 * (1 - 0.65 * k)
        c.solid(ball(x, y, max(0.8, r)), HOT[1:], HOT[0], seam=False)


def heavy(state: str, f: int):
    """The second attack, one cell of the heavy sheet: `charge`, `heavy` (the fall) or `hurt` while charged."""
    c = Canvas()
    held = dict(squash=0.5, tilt=0.03, slant=1.35, bolts=(1, 1, 0), look=-2.6, frown=1.2)

    def shaking(k: int) -> dict:  # the held charge: it trembles, and the glow swells and sinks
        a = math.sin(k / 4 * math.tau)
        return dict(held, dx=1 + (1.3, -1.3, 1.3, -1.3)[k % 4], squash=0.5 + 0.2 * a, tilt=0.03 + 0.012 * (-1) ** k, heat=0.86 + 0.14 * a)

    if state == 'charge':
        if f < 4:
            # It hunches down and its bolts shoot home one by one: middle, top, bottom; the light builds.
            pose = (
                dict(dx=-1, squash=0.3, bolts=(0, 0, 7), slant=1.1),
                dict(dx=2, squash=0.1, tilt=0.05, bolts=(0, 0, 0), slant=1.2, heat=0.3),
                dict(dx=-1, squash=0.5, tilt=0.01, bolts=(1, 0, 0), slant=1.3, heat=0.5),
                dict(dx=2, squash=0.3, tilt=0.05, bolts=(1, 1, 0), slant=1.35, heat=0.7, frown=1.2),
            )[f]
            paint_door(c, **pose)
        else:
            paint_door(c, **shaking(f))
            sparks(c, f, 7, 21)
    elif state == 'heavy':
        poses = (
            dict(held, dx=2, squash=1.5, tilt=-0.03, heat=1),
            dict(held, dx=6, squash=-0.7, tilt=0.17, steps=(7, 0), heat=1, mode='wide', gape=0.7),
            dict(held, dx=12, lift=5, squash=-0.3, yaw=0.24, pitch=27, loose=True, heat=1, mode='wide', gape=1),
            dict(held, dx=12, lift=5, squash=-0.3, yaw=0.24, pitch=33, loose=True, heat=0.85, mode='wide', gape=1),
            dict(held, dx=36, lift=8, squash=0, tilt=0, yaw=0.85, pitch=90, dz=-34, view=20, loose=True, heat=0.8),
            dict(dx=30, yaw=0.7, pitch=56, dz=-24, view=12, loose=True, mode='shut'),
            dict(dx=9, squash=0.3, yaw=0.2, pitch=17, mode='shut', gape=0.3, slant=0.6),
            dict(dx=2, squash=0.5, tilt=0.03, slant=0.7, look=-1.2),
        )
        paint_door(c, **poses[f])
    else:
        k = (1.0, 0.95, 0.75, 0.5, 0.3, 0.15, 0.05, 0.0)[f]
        rattle = (5, 1, 4, 0, 2, 0, 0, 0)[f]
        pose = shaking(f)
        pose.update(dx=pose['dx'] + 7 * k, tilt=pose['tilt'] + 0.13 * k, squash=pose['squash'] - 0.3 * k, steps=(7 * k if k > 0.2 else 0, 0),
                    bolts=(1 - rattle / 8, 1 - ((rattle + 3) % 5 if k else 0) / 8, rattle), heat=pose['heat'] * (1 - 0.45 * k))
        if f < 5:
            pose.update(mode='shut', gape=0.6 * k)
        paint_door(c, **pose)
        if f < 3:
            chips(c, 48, 66, 0.25 + 0.25 * f, 4, 7, spread=60)
        elif f > 4:
            sparks(c, f, 7, 21)
    c.outline()
    im = c.image(CELL + 80, 40, 64)
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im
