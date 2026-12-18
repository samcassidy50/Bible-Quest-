"""
Body-plan templates. Each plan turns a foe spec's `shape` numbers into rig parts, and animates the
four rows every foe sheet has (idle 8, attack 8, hurt 4, death 8), facing LEFT.

  beast   four legs, body, neck and head, tail (cows, goats, wolves, beetles…)
  flyer   body, head with beak, two wings, tail fan, dangling legs; hovers
  object  a thing come alive (basket, jar, purse…): body, rim, lid, face, little arms; hops

Angles: positive turns clockwise on screen (a point left of its pivot goes up). Every spec
number is a multiplier on the template's default, so 1.0 is the plan's own proportions.
"""

from __future__ import annotations

import math

from rig import GY, Part, Pose, Rig, dust

ROWS = {'idle': 8, 'attack': 8, 'hurt': 4, 'death': 8}


def _s(spec: dict, key: str, default):
    return spec.get('shape', {}).get(key, default)


def _wave(i: int, n: int = 8, phase: float = 0.0) -> float:
    return math.sin(2 * math.pi * i / n + phase)


# =====================================================================================  beast

def beast(spec: dict):
    L = _s(spec, 'bodyLength', 1.0)
    Hh = _s(spec, 'bodyHeight', 1.0)
    LL = _s(spec, 'legLength', 1.0)
    LT = _s(spec, 'legThick', 1.0)
    HS = _s(spec, 'headSize', 1.0)
    gaunt = _s(spec, 'ribs', False)

    leg = 22 * LL
    ry = 12 * Hh
    rx = 24 * L
    cy = GY - leg - ry * 0.55
    cx = 70
    top = cy + ry * 0.35
    fr, bk = cx - rx * 0.62, cx + rx * 0.62
    lr = 3.2 * LT
    parts = [
        Part('tail', 'capsule', (cx + rx * 0.95, cy - ry * 0.4, cx + rx * 1.25, cy + ry * 0.9, 1.4, 1.0), 'dark', (cx + rx * 0.95, cy - ry * 0.4), 'body', 0),
        Part('tuft', 'ellipse', (cx + rx * 1.27, cy + ry * 1.05, 3, 4), 'dark', (cx + rx * 1.25, cy + ry * 0.9), 'tail', 0.1),
        Part('leg_fb', 'capsule', (fr + 5, top, fr + 5, GY - 1.5, lr, lr * 0.8), 'dark', (fr + 5, top), 'body', 1),
        Part('leg_bb', 'capsule', (bk + 5, top, bk + 5, GY - 1.5, lr * 1.1, lr * 0.8), 'dark', (bk + 5, top), 'body', 1),
        Part('body', 'ellipse', (cx, cy, rx, ry), 'body', (cx, cy), None, 2),
        Part('belly', 'ellipse', (cx - 2, cy + ry * 0.45, rx * 0.7, ry * 0.45), 'belly', (cx, cy), 'body', 2.1),
        Part('leg_ff', 'capsule', (fr, top, fr - 1, GY - 1.5, lr, lr * 0.8), 'body', (fr, top), 'body', 3),
        Part('leg_bf', 'capsule', (bk, top, bk + 1, GY - 1.5, lr * 1.1, lr * 0.8), 'body', (bk, top), 'body', 3),
        Part('hoof_ff', 'ellipse', (fr - 1, GY - 2, lr + 0.6, 2.2), 'hoof', (fr, top), 'leg_ff', 3.1),
        Part('hoof_bf', 'ellipse', (bk + 1, GY - 2, lr + 0.6, 2.2), 'hoof', (bk, top), 'leg_bf', 3.1),
        Part('hoof_fb', 'ellipse', (fr + 5, GY - 2, lr + 0.4, 2.0), 'hoof', (fr + 5, top), 'leg_fb', 1.1),
        Part('hoof_bb', 'ellipse', (bk + 5, GY - 2, lr + 0.4, 2.0), 'hoof', (bk + 5, top), 'leg_bb', 1.1),
    ]
    nx, ny = cx - rx * 0.8, cy - ry * 0.45  # neck base
    hx, hy = nx - 14 * HS, ny - 2 * HS  # head centre
    parts += [
        Part('neck', 'capsule', (nx, ny, hx + 4, hy, 7 * HS, 5 * HS), 'body', (nx, ny), 'body', 4),
        Part('head', 'ellipse', (hx, hy, 9 * HS, 7 * HS), 'body', (nx, ny), 'neck', 5),
        Part('snout', 'ellipse', (hx - 7 * HS, hy + 3 * HS, 5.5 * HS, 4.5 * HS), 'belly', (nx, ny), 'head', 5.1),
        Part('nostril', 'ellipse', (hx - 10 * HS, hy + 2.5 * HS, 1.0, 1.0), 'outline', (nx, ny), 'head', 5.2, False),
        Part('ear', 'ellipse', (hx + 6 * HS, hy - 5 * HS, 4 * HS, 2 * HS), 'dark', (nx, ny), 'head', 4.9),
        Part('eye', 'ellipse', (hx - 2 * HS, hy - 2 * HS, 2.3 * HS, 2.0 * HS), 'eye', (nx, ny), 'head', 5.3, False),
        Part('pupil', 'ellipse', (hx - 2.8 * HS, hy - 1.6 * HS, 1.1 * HS, 1.2 * HS), 'pupil', (nx, ny), 'head', 5.4, False),
    ]
    if _s(spec, 'horns', True):
        parts.append(Part('horn', 'capsule', (hx + 2 * HS, hy - 6 * HS, hx - 3 * HS, hy - 14 * HS, 2.2 * HS, 0.8), 'horn', (nx, ny), 'head', 5.5))
    if gaunt:
        for i, off in enumerate((-8, -2, 4)):
            parts.append(Part(f'rib{i}', 'capsule', (cx + off, cy - ry * 0.5, cx + off - 2, cy + ry * 0.25, 0.9, 0.7), 'dark', (cx, cy), 'body', 2.2, False))
    rig = Rig(parts)
    legs = ['leg_ff', 'leg_fb', 'leg_bf', 'leg_bb']

    def base() -> Pose:
        return Pose()

    def plant(p: Pose, body_dy: float):
        # keep hooves on the ground when the body bobs: stretch the legs (children of the body)
        for lg in legs:
            a = p.parts.get(lg, (0, 0, 0, 1, 1))[0]
            p.parts[lg] = (a, 0, 0, 1, max(0.3, 1 - body_dy / leg))

    idle = []
    for i in range(8):
        p = base()
        dy = round(_wave(i) * 1.0)
        p.set('body', dy=dy)
        plant(p, dy)
        p.set('neck', a=_wave(i, phase=0.6) * 4)
        p.set('tail', a=_wave(i, phase=1.2) * 14)
        idle.append(p)

    atk = [  # (root dx, head angle, front legs angle, body dy)
        (3, 10, 6, 0), (5, 16, 10, 1), (5, 18, 10, 1), (-8, -18, -14, 0),
        (-16, -30, -20, -1), (-13, -24, -12, 0), (-6, -8, -4, 0), (-1, 0, 0, 0),
    ]
    attack = []
    for dx, ha, la, bdy in atk:
        p = base()
        p.root = (0, dx, 0, 1, 1)
        p.set('body', dy=bdy)
        p.set('neck', a=ha)
        p.set('leg_ff', a=la)
        p.set('leg_fb', a=la * 0.7)
        p.set('leg_bf', a=-la * 0.5)
        p.set('leg_bb', a=-la * 0.4)
        plant(p, bdy)
        p.set('tail', a=-ha)
        attack.append(p)

    hurt = []
    for i, (dx, fl) in enumerate(((6, 0.85), (5, 0.45), (3, 0.0), (1, 0.0))):
        p = base()
        p.root = (0, dx, 0, 1, 1)
        p.set('neck', a=16 - 4 * i)
        p.set('tail', a=20)
        if fl:
            p.effects.append(('flash', fl))
        hurt.append(p)

    death = []
    sink = leg * 0.55
    for i in range(8):
        p = base()
        t = min(1.0, i / 3)
        p.set('body', dy=sink * t)
        for lg in legs:
            p.set(lg, a=(30 if 'f' == lg[4] else -30) * t, sy=max(0.35, 1 - 0.6 * t))
        p.set('neck', a=18 - 50 * t, dy=2 * t)
        p.set('tail', a=-10 * t)
        if i == 0:
            p.effects.append(('flash', 0.6))
        if i >= 4:
            f = (i - 3) / 4
            p.effects.append(('dissolve', min(1.0, f * 1.05), i))
            p.effects.append(('specks', dust(cx, GY - 8, f, 22, spec['palette'].get('dust', spec['palette']['body']), seed=i)))
        death.append(p)

    return rig, {'idle': idle, 'attack': attack, 'hurt': hurt, 'death': death}, {'gait': 'hop', 'impact': 4}


# =====================================================================================  flyer

def flyer(spec: dict):
    B = _s(spec, 'bodySize', 1.0)
    W = _s(spec, 'wingSpan', 1.0)
    HS = _s(spec, 'headSize', 1.0)
    hover = _s(spec, 'hover', 1.0)

    cx, cy = 68, GY - 40 * hover
    rx, ry = 15 * B, 10 * B
    sx, sy = cx + 2, cy - ry * 0.55  # shoulder
    hx, hy = cx - rx - 5 * HS, cy - ry * 0.75
    wing_far = ((sx - 4, sy), (sx + 6, sy - 6 * W), (sx + 26 * W, sy - 16 * W), (sx + 33 * W, sy - 12 * W), (sx + 22 * W, sy - 2), (sx + 6, sy + 6))
    wing_near = ((sx - 6, sy + 1), (sx + 6, sy - 5 * W), (sx + 30 * W, sy - 14 * W), (sx + 38 * W, sy - 8 * W), (sx + 30 * W, sy - 1 * W), (sx + 20 * W, sy + 6), (sx + 4, sy + 9))
    tail = ((cx + rx * 0.7, cy - 3), (cx + rx + 16 * B, cy - 8 * B), (cx + rx + 19 * B, cy + 1), (cx + rx + 14 * B, cy + 7 * B), (cx + rx * 0.7, cy + 5))
    beak = ((hx - 6 * HS, hy - 2 * HS), (hx - 17 * HS, hy + 2 * HS), (hx - 6 * HS, hy + 4 * HS))
    parts = [
        Part('wing_far', 'poly', wing_far, 'dark', (sx, sy), 'body', 0),
        Part('tail', 'poly', tail, 'dark', (cx + rx * 0.7, cy), 'body', 1),
        Part('leg_b', 'capsule', (cx + 3, cy + ry - 1, cx + 5, cy + ry + 9, 1.3, 1.0), 'accent', (cx + 3, cy + ry - 1), 'body', 1.5),
        Part('body', 'ellipse', (cx, cy, rx, ry), 'body', (cx, cy), None, 2),
        Part('breast', 'ellipse', (cx - rx * 0.35, cy + ry * 0.3, rx * 0.6, ry * 0.6), 'belly', (cx, cy), 'body', 2.1),
        Part('leg_f', 'capsule', (cx - 4, cy + ry - 1, cx - 5, cy + ry + 10, 1.4, 1.1), 'accent', (cx - 4, cy + ry - 1), 'body', 2.5),
        Part('claw', 'capsule', (cx - 8, cy + ry + 10, cx - 3, cy + ry + 10, 1.0, 1.0), 'accent', (cx - 4, cy + ry - 1), 'leg_f', 2.6),
        Part('head', 'ellipse', (hx, hy, 8 * HS, 7.5 * HS), 'body', (cx - rx * 0.7, cy - ry * 0.3), 'body', 3),
        Part('beak', 'poly', beak, 'accent', (cx - rx * 0.7, cy - ry * 0.3), 'head', 3.1),
        Part('eye', 'ellipse', (hx - 2 * HS, hy - 1.5 * HS, 2.4 * HS, 2.4 * HS), 'eye', (cx - rx * 0.7, cy - ry * 0.3), 'head', 3.2, False),
        Part('pupil', 'ellipse', (hx - 3 * HS, hy - 1.3 * HS, 1.2 * HS, 1.4 * HS), 'pupil', (cx - rx * 0.7, cy - ry * 0.3), 'head', 3.3, False),
        Part('crest', 'poly', ((hx + 2, hy - 6 * HS), (hx + 9 * HS, hy - 11 * HS), (hx + 6 * HS, hy - 4 * HS)), 'dark', (cx - rx * 0.7, cy - ry * 0.3), 'head', 2.9),
        Part('wing_near', 'poly', wing_near, 'wing', (sx, sy), 'body', 4),
    ]
    rig = Rig(parts)
    root_pivot = (cx, cy)
    flap = [-48, -28, 0, 24, 38, 20, -6, -32]

    def pose(dx=0.0, dy=0.0, ang=0.0, wing=0.0, head=0.0, legs=0.0) -> Pose:
        p = Pose(root_pivot=root_pivot)
        p.root = (ang, dx, dy, 1, 1)
        p.set('wing_near', a=wing)
        p.set('wing_far', a=wing * 0.8 - 6)
        p.set('head', a=head)
        p.set('leg_f', a=legs)
        p.set('leg_b', a=legs * 0.8)
        p.set('tail', a=-wing * 0.12)
        return p

    idle = [pose(dy=-round(_wave(i, phase=0.4) * 2.0), wing=flap[i], head=_wave(i) * 4, legs=_wave(i, phase=1) * 8) for i in range(8)]
    attack = [
        pose(dx=4, dy=-4, ang=8, wing=-50, head=10, legs=10),
        pose(dx=7, dy=-8, ang=12, wing=-30, head=14, legs=14),
        pose(dx=6, dy=-9, ang=10, wing=-55, head=10, legs=10),
        pose(dx=-8, dy=0, ang=-14, wing=20, head=-10, legs=-24),
        pose(dx=-20, dy=6, ang=-20, wing=36, head=-18, legs=-34),
        pose(dx=-16, dy=3, ang=-12, wing=-10, head=-8, legs=-20),
        pose(dx=-8, dy=-1, ang=-4, wing=-40, head=0, legs=-6),
        pose(dx=-2, dy=0, ang=0, wing=-20, head=0, legs=0),
    ]
    hurt = []
    for i, (dx, ang, fl) in enumerate(((6, 18, 0.85), (5, 14, 0.45), (3, 8, 0.0), (1, 2, 0.0))):
        p = pose(dx=dx, dy=-2, ang=ang, wing=-55 + 20 * i, head=14, legs=18)
        if fl:
            p.effects.append(('flash', fl))
        hurt.append(p)
    death = []
    fall = GY - (cy + ry + 3)
    for i in range(8):
        t = min(1.0, i / 3.5)
        p = pose(dx=4 * t, dy=fall * t * t, ang=28 * t, wing=-40 * (1 - t) + 10 * t, head=20 * t, legs=30 * t)
        if i == 0:
            p.effects.append(('flash', 0.6))
        if i >= 4:
            f = (i - 3) / 4
            p.effects.append(('dissolve', min(1.0, f * 1.05), i))
            p.effects.append(('specks', dust(cx, GY - 6, f, 18, spec['palette'].get('dust', spec['palette']['dark']), seed=i)))
        death.append(p)
    return rig, {'idle': idle, 'attack': attack, 'hurt': hurt, 'death': death}, {'gait': 'glide', 'impact': 4}


# =====================================================================================  object

def obj(spec: dict):
    Wd = _s(spec, 'width', 1.0)
    Ht = _s(spec, 'height', 1.0)
    taper = _s(spec, 'taper', 0.12)
    arms = _s(spec, 'arms', True)

    w, h = 26 * Wd, 34 * Ht
    cx, top, bot = 64, GY - 34 * Ht, GY - 1
    tw, bw = w, w * (1 - taper)
    body = ((cx - tw, top), (cx + tw, top), (cx + bw, bot), (cx - bw, bot))
    hinge = (cx + tw + 1, top - 1)
    lid = ((cx - tw - 3, top + 1), (cx + tw + 3, top + 1), (cx + tw, top - 6), (cx + tw * 0.4, top - 10), (cx - tw * 0.4, top - 10), (cx - tw, top - 6))
    ey = top + h * 0.38
    mouth_y = top + h * 0.7
    parts = [
        Part('arm_b', 'capsule', (cx + bw + 2, top + h * 0.35, cx + bw + 9, top + h * 0.62, 2.4, 2.0), 'dark', (cx + bw + 2, top + h * 0.35), 'body', 0),
        Part('body', 'poly', body, 'body', (cx, bot), None, 1),
        Part('band', 'capsule', (cx - tw * 0.97, top + h * 0.55, cx + tw * 0.94, top + h * 0.55, 1.6, 1.6), 'dark', (cx, bot), 'body', 1.1, False),
        Part('rim', 'capsule', (cx - tw - 1, top + 1, cx + tw + 1, top + 1, 3.2, 3.2), 'rim', (cx, bot), 'body', 1.2),
        Part('mouth', 'ellipse', (cx - 2, mouth_y, 9 * Wd, 3.0), 'mouth', (cx - 2, mouth_y), 'body', 1.3, False),
        Part('tooth_l', 'poly', ((cx - 8, mouth_y - 2.5), (cx - 4, mouth_y - 2.5), (cx - 6, mouth_y + 0.5)), 'eye', (cx - 2, mouth_y), 'mouth', 1.35, False),
        Part('tooth_r', 'poly', ((cx + 1, mouth_y - 2.5), (cx + 5, mouth_y - 2.5), (cx + 3, mouth_y + 0.5)), 'eye', (cx - 2, mouth_y), 'mouth', 1.35, False),
        Part('eye_l', 'ellipse', (cx - 11, ey, 5, 5.5), 'eye', (cx - 11, ey), 'body', 1.4, False),
        Part('eye_r', 'ellipse', (cx + 5, ey, 4.5, 5.0), 'eye', (cx + 5, ey), 'body', 1.4, False),
        Part('pupil_l', 'ellipse', (cx - 13, ey + 1, 2.2, 2.6), 'pupil', (cx - 11, ey), 'eye_l', 1.5, False),
        Part('pupil_r', 'ellipse', (cx + 3, ey + 1, 2.0, 2.4), 'pupil', (cx + 5, ey), 'eye_r', 1.5, False),
        Part('brow_l', 'capsule', (cx - 17, ey - 8, cx - 6, ey - 5, 1.4, 1.4), 'outline', (cx - 11, ey - 6), 'body', 1.6, False),
        Part('brow_r', 'capsule', (cx + 0, ey - 5, cx + 10, ey - 8, 1.3, 1.3), 'outline', (cx + 5, ey - 6), 'body', 1.6, False),
        Part('lid', 'poly', lid, 'lid', hinge, 'body', 2),
        Part('knob', 'ellipse', (cx, top - 11, 3, 2.4), 'rim', hinge, 'lid', 2.1),
    ]
    if arms:
        parts.append(Part('arm_f', 'capsule', (cx - tw + 1, top + h * 0.38, cx - tw - 8, top + h * 0.66, 2.6, 2.2), 'rim', (cx - tw + 1, top + h * 0.38), 'body', 3))
    else:
        parts = [p for p in parts if p.name != 'arm_b']
    rig = Rig(parts)
    feet = (cx, GY)
    spill = spec['palette'].get('spill', spec['palette'].get('accent', '#d8b45a'))

    def pose(dx=0.0, dy=0.0, ang=0.0, sx=1.0, sy=1.0, lid_a=0.0, mouth=1.0, arm=0.0, pivot=feet) -> Pose:
        p = Pose(root_pivot=pivot)
        p.root = (ang, dx, dy, sx, sy)
        p.set('lid', a=lid_a)
        p.set('mouth', sx=1.0, sy=mouth)
        if arms:
            p.set('arm_f', a=arm)
            p.set('arm_b', a=-arm * 0.6)
        return p

    hop = [(0, 1, 0.94), (0, 1.02, 0.9), (-3, 0.96, 1.05), (-6, 0.95, 1.07), (-7, 0.96, 1.05), (-5, 0.98, 1.02), (-1, 1.04, 0.92), (0, 1.02, 0.96)]
    idle = [pose(dy=dy, sx=sxx, sy=syy, lid_a=max(0, -dy) * 1.4, arm=_wave(i) * 14, mouth=1) for i, (dy, sxx, syy) in enumerate(hop)]
    attack = [
        pose(sx=1.08, sy=0.86, arm=20),
        pose(sx=1.12, sy=0.8, lid_a=6, arm=30),
        pose(dx=-6, dy=-10, sx=0.94, sy=1.08, lid_a=32, mouth=2.4, arm=-30),
        pose(dx=-13, dy=-12, sx=0.95, sy=1.06, lid_a=42, mouth=2.8, arm=-55),
        pose(dx=-19, dy=-3, sx=1.02, sy=0.98, lid_a=0, mouth=1.0, arm=-70),
        pose(dx=-17, dy=0, sx=1.1, sy=0.86, lid_a=4, arm=-30),
        pose(dx=-8, dy=-4, sx=0.98, sy=1.03, arm=-6),
        pose(dx=-2, dy=0, sx=1.02, sy=0.96, arm=0),
    ]
    hurt = []
    for i, (dx, fl) in enumerate(((5, 0.85), (4, 0.45), (2, 0.0), (1, 0.0))):
        sq = (0.82, 0.88, 0.96, 1.0)[i]
        p = pose(dx=dx, sx=2 - sq, sy=sq, lid_a=(18, 12, 4, 0)[i], arm=40 - 10 * i, mouth=1.8 - 0.25 * i)
        if fl:
            p.effects.append(('flash', fl))
        hurt.append(p)
    death = []
    corner = (cx + bw, GY)
    for i in range(8):
        t = min(1.0, i / 3)
        p = pose(ang=72 * t * t, lid_a=40 * t, pivot=corner, arm=50 * t, mouth=1.6)
        p.add('lid', dx=10 * t, dy=-10 * t + 20 * t * t)
        if i == 0:
            p.effects.append(('flash', 0.6))
        if i >= 2:
            f = (i - 1) / 6
            p.effects.append(('specks', dust(cx + 14, GY - 10, f, 26, spill, spread=34, seed=7)))
        if i >= 4:
            f = (i - 3) / 4
            p.effects.append(('dissolve', min(1.0, f * 1.05), i))
        death.append(p)
    return rig, {'idle': idle, 'attack': attack, 'hurt': hurt, 'death': death}, {'gait': 'hop', 'impact': 4}


PLANS = {'beast': beast, 'flyer': flyer, 'object': obj}


def build(spec: dict):
    return PLANS[spec['plan']](spec)
