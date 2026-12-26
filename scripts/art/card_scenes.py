"""
Story-card scenes, one function per passage, painted into a card_kit.Scene (168x176 native).
Original art. God is never drawn as a person, only as light.
"""

from __future__ import annotations

import math

import numpy as np

from card_kit import Scene, noise, ramp

W, H = 168, 176
SKIN = ramp('6e3b22 95552f bd7a48 dba06a f0c48e')
WOOD = ramp('3a2015 57321e 7a4a2a 9c6638 bd8650 d9a96c')
GOLD = ramp('6b3d10 9a6218 c98d24 e8b73c f8dc78 fff6c8')


def cloud(s: Scene, circles, r, **kw):
    m = np.zeros((s.h * s.k, s.w * s.k), dtype=bool)
    for c in circles:
        m |= s.oval(*c)
    s.solid(m, r, **{'soft': 3.5, 'gain': 0.7, 'dith': 0.6, 'tex': 0.25, 'cell': 9, 'line': None, **kw})
    return m


# ── gen-001 In the Beginning ─────────────────────────────────────────────────


def beginning(k: int) -> Scene:
    """“Let there be light”: light breaks over the dark, deep waters."""
    s = Scene(W, H, k, light=(0, -1))
    x, y = s.x, s.y
    cx, cy, sea = 84, 70, 116
    all_ = np.ones_like(x, dtype=bool)
    d = np.hypot(x - cx, (y - cy) * 1.05)
    ang = np.arctan2(y - cy, x - cx)
    # Rays: alternating broad and thin, soft at the ends.
    rays = 0.5 + 0.5 * np.cos(ang * 16)
    thin = 0.5 + 0.5 * np.cos(ang * 32 + 1.2)
    reach = d + 9 * (1 - rays) + 3 * (1 - thin) + 12 * (noise(x, y, 26, 5) - 0.5)
    night = ramp('070616 0e0b2a 1a1444 2e1d63 542a7c 8c3d80 c95f62 ee9650 fbc858 fee792 fffbe0 ffffff')
    s.fill(all_, night, 1.04 - (np.clip(reach, 0, 200) / 104) ** 0.62, dith=1.0)
    # Stars of gold dust carried outwards.
    rng = np.random.default_rng(4)
    for _ in range(46):
        a, r0 = rng.uniform(0, 2 * math.pi), rng.uniform(40, 100)
        px, py = cx + math.cos(a) * r0, cy + math.sin(a) * r0
        if py < sea - 4:
            s.ink(s.oval(px, py, rng.choice([0.6, 0.6, 1.0])), rng.choice(['fbc858', 'fee792', 'c98de0']))
    # Darkness rolled back like banks of cloud round the edge, their rims lit by the light.
    puff = ramp('05040f 0a0820 130f34 21184e 38246c 5e3488 a85a8c f0a668')
    rng = np.random.default_rng(21)
    for layer, (rad, size, n) in enumerate([(84, 11, 24), (97, 15, 20), (114, 20, 16)]):
        for i in rng.permutation(n):
            a = math.pi * (0.94 + 1.12 * i / (n - 1))
            r0 = rad + rng.uniform(-5, 5)
            ox, oy = cx + math.cos(a) * r0 * 0.88, cy + 10 + math.sin(a) * r0 * 0.88
            q = size * rng.uniform(0.85, 1.2)
            e = np.hypot(x - ox, y - oy) / q
            facing = -((x - ox) * math.cos(a) + (y - oy) * math.sin(a)) / q  # 1 on the lit side
            lit = np.clip(facing, 0, 1) * np.clip(e, 0, 1) ** 5
            tt = 0.34 - 0.10 * layer + 0.16 * facing + (0.62 - 0.13 * layer) * lit
            s.fill((e <= 1) & (y < sea), puff, tt, dith=0.7)
    s.light = (0, -1)
    # The deep: rows of waves, gold where the light falls.
    deep = ramp('04051a 081034 0e1d52 173274 28539a 4f86bc f0b860 ffe9a0 fffbe6')
    s.fill(y >= sea, deep, 0.3 - (y - sea) / 260 + 0.0 * x, dith=0.8)
    for row in range(8):
        y0 = sea + 1 + row * 5.2 + row * row * 0.42
        amp, per = 1.2 + row * 0.55, 13 + row * 4.5
        ph = row * 2.3
        crest = y0 + amp * np.abs(np.sin((x + ph * 5) * math.pi / per)) * 1.6
        m = y >= crest
        path = np.exp(-(((x - cx) / (13 + row * 5.5)) ** 2))
        depth = np.clip((y - crest) / (6 + row * 1.6), 0, 1)
        t = 0.36 - 0.24 * depth - row * 0.012 + path * (0.62 - 0.34 * depth) * (0.75 + 0.5 * noise(x * 0.5, y * 2, 6, row + 9))
        s.fill(m, deep, t, dith=0.7)
        rim = (y >= crest) & (y < crest + 0.95)
        s.ink(rim & (path > 0.35), 'fffbe6')
        s.ink(rim & (path <= 0.35) & (path > 0.03), 'f0b860')
        s.ink(rim & (path <= 0.03), '4f86bc' if row < 5 else '28539a')
    # Wind over the water: sweeping ribbons of light (the Spirit hovering over the waters).
    for pts, wd in [
        ([(14, 104), (40, 97), (66, 103), (96, 109), (126, 101), (152, 92)], 1.7),
        ([(28, 111), (54, 105), (84, 109), (112, 113), (142, 106)], 1.1),
        ([(152, 92), (158, 86), (154, 81), (148, 84), (150, 89)], 1.1),
        ([(14, 104), (8, 100), (11, 95), (16, 98)], 1.1),
    ]:
        s.ink(s.stroke(pts, wd), 'fff3c0')
    # The heart of the light.
    core = np.clip(1.25 - d / 24, 0, 1)
    s.glow(core, 'ffffff')
    return s


# ── gen-024 The Raven and the Dove ───────────────────────────────────────────


def dove(k: int) -> Scene:
    """Evening: the dove comes back to Noah with a fresh olive leaf."""
    s = Scene(W, H, k, light=(0.75, -0.6))
    x, y = s.x, s.y
    all_ = np.ones_like(x, dtype=bool)
    sea = 122
    sx, sy = 136, 108
    sky = ramp('27407c 3a63a0 5c8dbb 8fb6c4 c9cdb0 f3cf8e f9b566 f7995a')
    s.fill(all_, sky, (y / sea) ** 1.15 * 0.96 + 0.05 * (noise(x, y * 3, 30, 2) - 0.5), dith=1.0)
    d = np.hypot(x - sx, y - sy)
    s.glow(np.clip(0.95 - d / 52, 0, 1) * 0.85, 'ffe9a0')
    s.fill(s.oval(sx, sy, 11), ramp('ffe08a fff0b0 fffbe0 ffffff'), 1.1 - d / 14, dith=0.6)
    pink = ramp('7d6f98 a98aa6 d8a4a0 f6c49a ffe3b4 fff6dc')
    cloud(s, [(106, 15, 9, 6), (118, 11, 11, 8), (133, 14, 10, 7), (145, 17, 8, 5), (124, 18, 22, 5)], pink)
    cloud(s, [(152, 76, 10, 5), (162, 72, 10, 7), (140, 79, 10, 3.5)], pink)
    cloud(s, [(108, 86, 9, 4), (118, 84, 7, 4.5), (100, 88, 10, 3)], pink)
    # Mountain tops showing again above the water.
    far = ramp('4d4a78 6a6290 8d7ca0 b89aa8 e2bda6')
    for pts in [
        [(92, 124), (104, 108), (110, 112), (118, 101), (126, 111), (134, 124)],
        [(138, 124), (150, 104), (156, 109), (162, 98), (172, 112), (172, 124)],
    ]:
        s.solid(s.poly(pts), far, soft=6, gain=0.9, tex=0.5, cell=10, dith=0.6, line=None)
    # Quiet water, with the sun's road on it.
    water = ramp('12304f 1b4668 28607f 3f8198 6aa5ac a5c8b4 ffd98a fff4c4')
    s.fill(y >= sea, water, 0.52 - (y - sea) / 125, dith=0.9)
    rng = np.random.default_rng(12)
    for i in range(78):
        yy = sea + 1 + (i / 78) ** 1.25 * 52
        ln = 3 + (yy - sea) * 0.28 * rng.uniform(0.6, 1.5)
        xx = rng.uniform(0, 168)
        on = abs(xx - sx) < 8 + (yy - sea) * 0.35
        m = (np.abs(y - yy - 0.6 * np.sin((x - xx) / 3)) < 0.55) & (np.abs(x - xx) < ln)
        s.ink(m, 'fff0b4' if on else ('6aa5ac' if i % 3 else '1b4668'))
    # The mountain the ark rests on.
    rock = ramp('2c2a33 454148 625a58 85786a a89a80 cdbf9c')
    m = s.poly([(-2, 178), (-2, 126), (18, 130), (40, 127), (66, 131), (88, 126), (104, 133), (113, 143), (124, 149), (131, 160), (146, 168), (150, 178)])
    s.solid(m, rock, soft=7, gain=0.6, base=0.42, tex=0.6, cell=7, seed=8, dith=0.5)
    for pts in [[(20, 136), (32, 148), (28, 160), (40, 174)], [(74, 138), (82, 150), (98, 156), (102, 172)], [(56, 142), (52, 152), (62, 162)]]:
        s.ink(s.stroke(pts, 0.9), '2c2a33', clip=m)
    # The ark: hull, house, roof.
    top = lambda u: 86 - 20 * np.clip((u - 70) / 58, 0, 1) ** 2.2
    hull = s.smooth([(-14, 86), (30, 86), (70, 85), (100, 80), (125, 67), (121, 88), (109, 112), (90, 130), (62, 136), (20, 137), (-14, 137)])
    s.solid(hull, WOOD, soft=8, gain=0.55, base=0.48, tex=0.55, cell=16, seed=4, dith=0.5)
    for i in range(1, 7):  # planks, bending up to the bow
        f = i / 7
        s.ink(np.abs(y - (top(x) + (137 - top(x)) * f + 1.2 * np.sin(x / 19))) < 0.5, '3a2015', clip=hull)
    for i, bx in enumerate([12, 34, 26, 56, 78, 68, 92, 104, 46, 88]):
        f0 = (i % 6 + 1) / 7
        yy = 86 + 51 * f0
        s.ink((np.abs(x - bx) < 0.5) & (y > yy) & (y < yy + 7.2), '3a2015', clip=hull)
    rail = s.stroke([(-8, 86), (30, 86.4), (70, 85), (101, 79.5), (126, 65)], 4.2)
    s.solid(rail, ramp('57321e 7a4a2a 9c6638 c79458 e8c088'), soft=1.6, gain=0.7, dith=0.3)
    house = s.poly([(-4, 34), (88, 34), (90, 84), (-4, 86)])
    s.solid(house, ramp('4a2a1a 6b4026 8d5a34 ad7844 cd9c62'), soft=6, base=0.5, gain=0.5, tex=0.5, cell=13, dith=0.5)
    for vx in range(4, 90, 9):
        s.ink(np.abs(x - vx - (y - 34) * 0.01) < 0.5, '4a2a1a', clip=house)
    roof = s.poly([(-4, 10), (70, 12), (99, 36), (97, 40), (-4, 40)])
    s.solid(roof, ramp('4b2230 6e3238 954a40 b8684c d99364'), soft=5, base=0.52, gain=0.5, tex=0.3, cell=9, dith=0.4)
    for r_ in range(4):
        yy = 16 + r_ * 6
        s.ink(np.abs(y - yy) < 0.5, '4b2230', clip=roof)
        for q in range(0, 100, 9):
            xx = q + (r_ % 2) * 4.5
            s.ink((np.abs(x - xx) < 0.5) & (y > yy) & (y < yy + 6), '4b2230', clip=roof)
    # The window, warm inside, with Noah reaching out.
    s.solid(s.poly([(28, 41), (80, 41), (80, 82), (28, 82)]), ramp('57321e 7a4a2a 9c6638 c79458 e8c088'), soft=2, dith=0.3)
    win = s.poly([(32, 45), (76, 45), (76, 78), (32, 78)])
    s.fill(win, ramp('3a1c1c 6b3320 a9602c e09a40 f7cc6a'), 0.95 - np.hypot(x - 40, y - 54) / 46, dith=1.0)
    robe = ramp('1d3a5e 2a5580 3d76a2 6aa0bf a2c8d4')
    white = ramp('8d8794 b5afb4 d8d2cc f1ece0 ffffff')
    s.solid(s.smooth([(38, 80), (41, 70), (48, 67), (60, 67), (67, 71), (69, 80)]) & win, robe, soft=3, dith=0.4)
    hair = s.smooth([(44, 58), (45, 51), (50, 47), (57, 46.5), (62, 50), (62, 55), (50, 66), (45, 66)])
    s.solid(hair, white, soft=2.5, base=0.4, dith=0.3)
    s.solid(s.smooth([(49, 56), (51, 51.5), (57, 50), (62, 52), (64, 57), (66, 60), (63, 62), (61, 67), (54, 67), (49, 62)]), SKIN, soft=3, base=0.62, dith=0.2, line=None)
    beard = s.smooth([(49, 60), (53, 62.5), (59, 63), (64, 62.5), (65.5, 67), (63, 74), (58, 78), (52, 74), (48, 67)])
    s.solid(beard, white, soft=3, base=0.62, dith=0.2, line='8d8794')
    s.ink(s.stroke([(60, 65.6), (63.5, 65.2)], 0.9), '95552f')
    s.ink(s.oval(60.5, 56.6, 0.9, 1.4), '2a1510')
    s.ink(s.stroke([(58, 53.2), (62.5, 53.4)], 1.0), 'ffffff')
    s.ink(s.stroke([(53.5, 65), (53.5, 71)], 0.8), 'b5afb4')
    s.ink(s.stroke([(57.5, 68), (57.5, 74)], 0.8), 'b5afb4')
    s.ink(s.stroke([(52, 57), (52.5, 59.5)], 0.9), '95552f')
    # Arm out over the sill, hand open.
    s.solid(s.smooth([(88, 61.5), (94, 60), (99, 58), (102, 57.5), (103, 59.5), (100, 62.5), (95, 65), (88, 66)]), SKIN, soft=2, base=0.6, dith=0.2)
    s.ink(s.stroke([(97, 59.4), (102.5, 58.6)], 0.8), '95552f')
    s.solid(s.smooth([(62, 72), (70, 67), (80, 62), (89, 59.5), (91, 63), (90, 69), (80, 75), (68, 80), (62, 79)]), robe, soft=3, base=0.55, dith=0.4)
    s.ink(s.stroke([(89, 60), (90.6, 64), (89.6, 68.5)], 1.2), 'f3cf6a')
    s.ink(s.stroke([(70, 73), (78, 70), (84, 66)], 0.8), '1d3a5e')
    # The dove, wings high, olive sprig in its beak.
    bird = ramp('7f8fb4 a9b6cf d2dae4 f4f3ec ffffff')
    s.solid(s.smooth([(130, 48), (127, 36), (120, 24), (112, 17), (114, 27), (118, 38), (123, 48)]), ramp('6d7da6 8f9ec0 b4c0d6 d6dde6'), soft=3, dith=0.3, line='3a4470')
    s.solid(s.smooth([(142, 57), (152, 60), (163, 60), (161, 65), (152, 67), (141, 62)]), bird, soft=2.5, dith=0.3, line='3a4470')
    s.solid(s.smooth([(114, 47), (117, 43), (122, 43), (127, 47), (136, 51), (145, 57), (142, 63), (133, 65), (123, 62), (117, 55)]), bird, soft=4, base=0.62, dith=0.3, line='3a4470')
    wing = s.smooth([(124, 52), (128, 42), (132, 29), (141, 18), (156, 9), (155, 19), (159, 21), (153, 29), (155, 33), (148, 38), (148, 43), (141, 49), (136, 56), (129, 57)])
    s.solid(wing, bird, soft=4, base=0.62, dith=0.3, line='3a4470')
    for a, b in [((135, 40), (154, 20)), ((137, 45), (152, 31)), ((136, 50), (147, 41)), ((151, 62), (161, 62))]:
        s.ink(s.stroke([a, b], 0.8), 'a9b6cf')
    s.ink(s.oval(118.6, 47.2, 1.0), '20243c')
    s.solid(s.poly([(115, 46.5), (109.5, 49.5), (115, 50.5)]), ramp('b0602a e08a3c f6b45c'), line=None)
    s.ink(s.stroke([(114, 50), (109, 52), (105, 57)], 1.0), '5a4a20')
    leaf = ramp('24481f 3c7030 62993c 9cc850 d3ea84')
    for cx, cy, a in [(107, 48.5, -0.6), (103.5, 53.5, 0.1), (108.5, 57.5, 1.0), (104, 60.5, 1.9)]:
        dx, dy = math.cos(a) * 4, math.sin(a) * 4
        s.solid(s.smooth([(cx - dx, cy - dy), (cx - dy * 0.45, cy + dx * 0.45), (cx + dx, cy + dy), (cx + dy * 0.45, cy - dx * 0.45)]), leaf, soft=1.4, base=0.65, dith=0.2, line='1b3518')
    return s


# ── gen-118 Joseph's Dreams ──────────────────────────────────────────────────


def star(s: Scene, cx, cy, r, c='ffe792', core='ffffff'):
    pts = []
    for i in range(16):
        a = i * math.pi / 8 - math.pi / 2
        rr = [r, r * 0.3, r * 0.55, r * 0.3][i % 4]
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    s.fill(s.poly(pts), GOLD, 0.8, dith=0)
    s.ink(s.oval(cx, cy, r * 0.28), core)


def sheaf(s: Scene, bx, base, h, bend, seed, bright=0.0):
    """A bundle of grain tied at the waist; `bend` is how far its head bows sideways."""
    rng = np.random.default_rng(seed)
    stalks = []
    for i in range(11):
        f = (i - 5) / 5
        foot = (bx + f * h * 0.17, base + (1 - f * f) * 1.2)
        waist = (bx + f * h * 0.07 + bend * 0.05, base - h * 0.42)
        mid = (bx + f * h * 0.19 + bend * 0.38, base - h * (0.80 - 0.10 * abs(f)))
        drop = h * 0.42 * min(1, abs(bend) / (h * 0.8))
        tip = (bx + f * h * 0.24 + bend, base - h * (0.98 - 0.12 * abs(f)) + drop + rng.uniform(-1, 1))
        stalks.append((abs(f), [foot, waist, mid, tip]))
    union = np.zeros_like(s.detail)
    ms = []
    for f, pts in sorted(stalks, key=lambda q: -q[0]):
        a = s.stroke(pts, h * 0.055)
        (mx, my), (tx, ty) = pts[2], pts[3]
        L = math.hypot(tx - mx, ty - my) or 1
        ux, uy = (tx - mx) / L, (ty - my) / L
        ear = s.stroke([(tx - ux * h * 0.12, ty - uy * h * 0.12), (tx + ux * h * 0.07, ty + uy * h * 0.07)], h * 0.095, taper=h * 0.045)
        ms.append((f, a, ear))
        union |= a | ear
    s.outline(union, ramp('4a260c')[0])
    s.solid(union, GOLD, soft=2.5, base=0.34, gain=0.4, dith=0.2, line=None)
    for i, (f, a, ear) in enumerate(ms):
        t = 0.30 + 0.16 * (i % 3) + bright
        s.fill(a, GOLD, t, dith=0, new=False)
        s.fill(ear, GOLD, t + 0.22, dith=0, new=False)
    w = h * 0.11
    s.solid(s.stroke([(bx - w + bend * 0.05, base - h * 0.42), (bx + w + bend * 0.05, base - h * 0.42)], h * 0.075), ramp('6d1f22 a83232 d85a44'), soft=1, dith=0)


def joseph(k: int) -> Scene:
    """Joseph in his robe of many colours, with his two dreams: sheaves, and sun, moon, stars."""
    s = Scene(W, H, k, light=(0.35, -0.9))
    x, y = s.x, s.y
    all_ = np.ones_like(x, dtype=bool)
    cx, hor = 84, 122
    sky = ramp('0d1038 141a50 1f2a6c 2f3f8a 4a5aa4 7a76b4 b58fb0 e6b09c f8d29a')
    s.fill(all_, sky, 0.06 + 0.74 * (y / hor) ** 2 + 0.10 * (noise(x, y * 2, 30, 3) - 0.5), dith=1.0)
    rng = np.random.default_rng(9)
    for _ in range(40):  # far-off stardust
        px, py = rng.uniform(0, W), rng.uniform(0, 88)
        s.ink(s.oval(px, py, 0.55), rng.choice(['7a86c8', 'a9b2e0']))
    # Sun, moon and eleven stars, gathered round him in an arch.
    rays = []
    for i in range(12):
        a = i * math.pi / 6
        rays.append(s.poly([(24 + math.cos(a - 0.16) * 13, 48 + math.sin(a - 0.16) * 13), (24 + math.cos(a) * (20 if i % 2 else 17), 48 + math.sin(a) * (20 if i % 2 else 17)), (24 + math.cos(a + 0.16) * 13, 48 + math.sin(a + 0.16) * 13)]))
    s.fill(np.any(rays, axis=0), GOLD, 0.62, dith=0)
    s.solid(s.oval(24, 48, 11), ramp('d98a28 f0b03c fbd468 ffeb9c fffbe0'), soft=5, base=0.6, dith=0.4, line='9a6218')
    moon = s.oval(144, 48, 13) & ~s.oval(138, 44, 11.5)
    s.solid(moon, ramp('8f9cc4 bcc6de e2e6ec ffffff'), soft=3, base=0.7, dith=0.3, line='2f3f8a')
    for i in range(11):
        a = math.pi * (1.2 + 0.6 * i / 10)
        star(s, cx + math.cos(a) * 66, 78 + math.sin(a) * 64, 6.2 if i % 2 == 0 else 5.0)
    # Hills and the field.
    s.solid(y > 113 + 5 * np.sin(x / 23 + 1) + 2 * np.sin(x / 9), ramp('2c3560 414a78 5f6390 8a80a0'), base=0.45, soft=5, line=None, tex=0.4)
    s.solid(y > 122 + 4 * np.sin(x / 31 + 4), ramp('5a4a30 7d6634 a5853c cda84e e9cb74'), base=0.62, soft=5, line=None, tex=0.6, cell=14, extra=-(y - 122) / 130)
    ground = y > 130
    for i in range(130):
        px, py = rng.uniform(0, W), rng.uniform(130, 175)
        s.ink(s.stroke([(px, py), (px + rng.uniform(-1.5, 1.5), py - rng.uniform(2, 4))], 0.7), rng.choice(['7d6634', 'e9cb74', 'cda84e']), clip=ground)
    # Eleven bundles bow to his.
    for i, (bx, base, h) in enumerate([(46, 134, 24), (28, 137, 26), (9, 135, 25), (163, 135, 25)]):
        sheaf(s, bx, base, h, (1 if bx < cx else -1) * h * 0.55, i)
    sheaf(s, 137, 154, 66, 0, 40, bright=0.14)
    for i, (bx, base, h) in enumerate([(37, 155, 33), (13, 158, 34), (160, 158, 32), (44, 176, 31), (20, 178, 33), (122, 176, 27), (153, 178, 31)]):
        sheaf(s, bx, base, h, (1 if bx < cx else -1) * h * 0.6, 20 + i)
    # Joseph.
    s.fill(s.oval(84, 165, 27, 4), ramp('5a4a30 7d6634'), 0.0, dith=0)
    for fx in (76, 91):
        s.solid(s.smooth([(fx - 5, 165), (fx - 3, 158), (fx + 4, 158), (fx + 6, 165), (fx, 167)]), SKIN, soft=2, dith=0.2)
        s.ink(s.stroke([(fx - 3.5, 161.5), (fx + 4.5, 161.5)], 1.2), '57321e')
    robe = s.smooth([(72, 86), (84, 83), (96, 86), (101, 104), (105, 132), (110, 157), (97, 161), (84, 162), (71, 161), (58, 157), (63, 132), (67, 104)])
    sleeves = [
        s.smooth([(74, 87), (66, 92), (57, 101), (47, 105), (45, 115), (52, 122), (60, 120), (68, 113), (75, 107)]),
        s.smooth([(94, 87), (102, 92), (111, 101), (120, 103), (123, 112), (117, 120), (108, 118), (100, 112), (93, 107)]),
    ]
    stripes = [
        ramp('5a1220 8e1f2a c23a34 e2674a f5a070'),
        ramp('7c4a10 b57a1c e0a930 f6d060 fff0a8'),
        ramp('12285c 1f4488 336cb4 5d9ad0 9fcbe6'),
        ramp('14442c 236b3c 3d9450 6fbc68 b0dc90'),
        ramp('3a1a58 5a2c80 8248a6 aa76c4 d4acdc'),
        ramp('8a4a34 c08058 e8c090 f8e4c0 ffffff'),
    ]
    def striped(mask, u, wd, base=0.55):
        s.outline(mask, ramp('2a0f1c')[0])
        folds = 0.16 * np.sin(x / 2.6 + (y - 90) * 0.02) * np.clip((y - 96) / 30, 0, 1)
        idx = np.floor(u / wd).astype(int)
        for j in range(idx[mask].min(), idx[mask].max() + 1):
            s.solid(mask & (idx == j), stripes[j % 6], soft=0.01, gain=0, line=None, dith=0.35, base=base,
                    extra=folds + 0.30 * np.clip((x - 84) / 28, -1, 1) - 0.0 * y)
    striped(robe, y - 80 + 0.012 * (x - 84) ** 2 * -1 + 6 , 7.4)
    s.ink(np.abs(x - 84 - (y - 88) * 0.02) < 1.6, 'f6d060', clip=robe & (y > 88))
    s.ink(np.abs(x - 86.3 - (y - 88) * 0.02) < 0.5, '7c4a10', clip=robe & (y > 88))
    sash = robe & (np.abs(y - 113 + 0.004 * (x - 84) ** 2) < 3.4)
    s.solid(sash, ramp('5a1220 8e1f2a c23a34 e2674a'), soft=2, line=None, dith=0.2)
    s.ink(sash & (np.abs(y - 113 + 0.004 * (x - 84) ** 2) > 2.6), 'f6d060')
    # Hands, then sleeves over the wrists.
    s.solid(s.smooth([(50, 108), (43, 103), (38, 98), (36, 100), (38, 105), (36, 107), (42, 112), (48, 114)]), SKIN, soft=2, base=0.6, dith=0.2)
    s.solid(s.smooth([(118, 106), (125, 101), (130, 96), (132, 98), (130, 103), (132, 105), (126, 110), (120, 112)]), SKIN, soft=2, base=0.6, dith=0.2)
    striped(sleeves[0], np.hypot(x - 78, y - 90) + 4, 7.0)
    striped(sleeves[1], np.hypot(x - 90, y - 90) + 4, 7.0, base=0.6)
    # Neck, head and hair.
    s.solid(s.smooth([(78, 78), (90, 78), (91, 87), (84, 91), (77, 87)]), SKIN, soft=3, base=0.4, dith=0.2)
    hair = ramp('1c0f0c 33190f 4f2a18 754224 9c6236')
    s.solid(s.smooth([(67, 67), (64, 58), (65, 50), (69, 46), (72, 40), (78, 40), (83, 36), (89, 39), (96, 39), (99, 45), (104, 49), (103, 58), (101, 67), (96, 70), (72, 70)]), hair, soft=5, base=0.4, tex=0.5, cell=5, dith=0.3)
    s.solid(s.oval(68.5, 66, 3, 4) | s.oval(99.5, 66, 3, 4), SKIN, soft=2, base=0.45, dith=0.2)
    face = s.smooth([(70, 62), (72, 52), (84, 49), (96, 52), (98, 62), (96, 72), (90, 79), (84, 81), (78, 79), (72, 72)])
    s.solid(face, SKIN, soft=6, base=0.68, gain=0.45, dith=0.25, line=None)
    fringe = s.smooth([(69, 63), (67, 51), (76, 43), (88, 41), (98, 47), (100, 63), (97, 56), (94, 53), (88, 57), (90, 51), (82, 56), (76, 57), (79, 51), (73, 55)])
    s.solid(fringe, hair, soft=4, base=0.5, tex=0.4, cell=4, dith=0.3, line=None)
    for a, b, c in [((74, 48), (80, 44), (87, 44)), ((90, 45), (96, 49), (98, 54))]:
        s.ink(s.stroke([a, b, c], 0.9), '9c6236')
    for ex in (77.5, 90.5):
        s.ink(s.oval(ex, 65, 2.6, 3.4), 'ffffff')
        s.ink(s.oval(ex + 0.2, 64.8, 1.9, 3.0), '3a1c10')
        s.ink(s.oval(ex + 0.9, 63.5, 0.75), 'ffffff')
        s.ink(s.stroke([(ex - 3, 62.4), (ex, 61), (ex + 3, 62.4)], 0.9), '1c0f0c')
        s.ink(s.stroke([(ex - 2.6, 58.3), (ex + 2.4, 57.8)], 1.0), '33190f')
    s.ink(s.stroke([(84, 68.5), (85.2, 70)], 0.9), '95552f')
    s.ink(s.stroke([(80, 73.4), (84, 75.2), (88, 73.4)], 1.0), '7a3020')
    s.ink(s.oval(74.5, 70.5, 1.8, 1.0) | s.oval(93.5, 70.5, 1.8, 1.0), 'e08c62')
    return s


SCENES = {'gen-001': beginning, 'gen-024': dove, 'gen-118': joseph}
