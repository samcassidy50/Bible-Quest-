#!/usr/bin/env python3
"""
Paints the original foes as pixel-art guides, from which the smooth sheets the game shows are redrawn
(see art/README.md). Deterministic, needs Pillow.

    python3 scripts/art/paint_foes.py [name…]    # writes art/foe-guides/<name>.png
    python3 scripts/art/paint_foes.py --preview  # also art/foe-previews/<name>.png (4x)

  hissling     a little coiled viper (the whisper of temptation)
  serpent      the great hooded serpent of the garden
  gust         a small whirlwind
  storm-cloud  a thunderhead that throws lightning
  wave         a wave reared up to break
  flood-surge  a wall of floodwater with two crests
  grabsack     a greedy coin pouch that hops and grabs, with coin teeth (the game's sheet is an
               SDXL redraw of this one; see art/README.md)
  squall       a racing raincloud that blows a gale
  pecking-crow a ragged crow that dives beak-first (the hungry birds of the baker's dream)
  empty-basket a grumpy wicker basket that hops and snaps its lid (the famine)
               (the game's crow and basket sheets are SDXL redraws of these; see art/README.md)
  tempest      a waterspout under a thunderhead
  stone-golem  a hunched boulder golem that slams its fist (the game's sheet is an SDXL redraw)
  chain-snarl  a padlock-faced heap of prison chain that whips an open cuff (guide for a smooth redraw)

Every sheet is a grid of 128x128 cells (chain-snarl: 192x192, for its long whip), COLS wide, one row per state: idle, attack, hurt, death
(frame counts in FRAMES; src/scenes/battle/FoeSprite.ts mirrors them). Foes face LEFT and meet
the ground at (GX, GY). The engine is foe_engine.py.

New foes each have a file of their own, scripts/art/foes/<name>.py (`lonely_blanket.py` paints
`lonely-blanket`), with a `frame(state, f)` that returns one cell; it is found by itself. It paints
idle, attack and hurt: every foe dies the same way, bursting into bits of what it is made of, which
burst_death.py makes from hurt frame 2 once KINDS there names the bits. A foe that
charges up and then strikes hard has a second function, `heavy(state, f)`, painted into
art/foe-guides/<name>-heavy.png: 8 frames each of charge (0-3 gather strength, 4-7 loop), heavy
(0 crouch, 1 rear up, 2-4 the attack, 5 easing off, 6-7 spent) and hurt (struck while charged, ending
charged again), as HeavySheet in FoeSprite.ts plays them. Its cells are 80px bigger, so a painter
working in its usual coordinates ends with `c.image(CELL + 80, 40, 64)` (128px foes: 208).

A foe may also have moves of its own, as functions of the frame (0-7) in a dict named EXTRAS. They are
painted into art/foe-guides/<name>-extra.png, in the foe's usual cells, one row each in this order (a
row it does not have stays empty): `move`, its own way of getting about, a loop on the spot facing
left; `guard`, its defence: 0-2 up, 3-5 held (a loop), 6-7 down again; `trick`, a quick second
attack, landing on frame 4. The game plays them from `extra` in FoeSprite.ts; watch the guides with
`?scene=foes&guide=<name>`, after listing them in src/scenes/debug/guideFoes.ts.
"""

from __future__ import annotations

import argparse
import importlib.util
import math
from pathlib import Path

from PIL import Image

import burst_death
import foe_engine
from foe_engine import (
    GX,
    GY,
    W,
    Canvas,
    ball,
    block,
    curve,
    disc,
    ease,
    fine,
    flash,
    hexc,
    lerp,
    line,
    noise,
    poly,
    polyline,
    ramp,
    tube,
    union,
    wave01,
)

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / 'art' / 'foe-guides'
PREVIEW_DIR = ROOT / 'art' / 'foe-previews'

ROWS = ('idle', 'attack', 'hurt', 'death')
FRAMES = {'idle': 8, 'attack': 8, 'hurt': 4, 'death': 8}
COLS = 8
HEAVY_ROWS = ('charge', 'heavy', 'hurt')
EXTRA_ROWS = ('move', 'guard', 'trick')
HEAVY_ROOM = 80  # a heavy cell is this much bigger: 40px each side, 64 above, 16 below

WHITE = hexc('ffffff')
INK = hexc('141222')

# Smoke for the "poof" when a creature is defeated.
SMOKE = ramp('6f6a8c', 'a9a6c4', 'dcdaf0', 'ffffff')
SMOKE_EDGE = hexc('4b4768')


def poof(c: Canvas, cx: float, cy: float, k: float, size: float = 1.0, salt: int = 0) -> None:
    """A burst of smoke puffs that spreads and thins (k = 0..1), with a few sparkles."""
    n = 7
    for i in range(n):
        a = i / n * math.tau + salt
        d = (4 + 15 * ease(k)) * size * (0.8 + 0.4 * noise(i, 3, salt))
        r = (6.5 * (1 - k) ** 0.8 + 0.6) * size * (0.75 + 0.5 * noise(i, 5, salt))
        if r < 1.2:
            continue
        x, y = cx + math.cos(a) * d * 1.25, cy + math.sin(a) * d * 0.8 - 7 * k * size
        c.solid(ball(x, y, r), SMOKE, SMOKE_EDGE, bands=(0.2, 0.5, 0.86), seam=False)
    if k < 0.45:
        c.solid(ball(cx, cy - 2, 8 * size * (1 - k * 1.6)), SMOKE, SMOKE_EDGE, bands=(0.1, 0.3, 0.6), seam=False)
    for i in range(6):
        a = i / 6 * math.tau + 0.5 + salt
        d = (8 + 22 * k) * size
        x, y = int(cx + math.cos(a) * d * 1.2), int(cy + math.sin(a) * d - 6 * k)
        if 0.15 < k < 0.9 and (x, y) not in c.px:
            c.put([(x, y)], WHITE)
            if k < 0.6:
                c.put([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], SMOKE[2])


# ── Shared face and weather pieces ─────────────────────────────────────────────────────────────

GLOW_EYE = ramp('f08a1c', 'ffe14a', 'fffbd0')  # burning yellow, for dark bodies
DARK_EYE = ramp('0c1030', '1a2150', '8fd8ff')  # deep navy with a cold glint, for pale bodies
BOLT = ramp('b8560c', 'ffab1c', 'ffe85a', 'fffde0')
RAIN = ramp('6f9fd0', 'b4d6f2')


def glare(c: Canvas, x: float, y: float, w: int, h: int, tilt: int, pal: list, edge, shut: bool = False, pupil=None, brow: int = 2) -> None:
    """
    An angry eye with its top-left corner at (x, y). The top edge drops `tilt` pixels toward the
    right (the viewer's left eye); a negative tilt drops it toward the left (the right eye).
    """
    x, y = int(round(x)), int(round(y))
    if shut:
        mid = y + h // 2
        pts = [(x, mid - 2), (x + w - 1, mid), (x, mid + 2)] if tilt > 0 else [(x + w - 1, mid - 2), (x, mid), (x + w - 1, mid + 2)]
        c.put(polyline(pts), edge)
        c.put([(px, py + 1) for (px, py) in polyline(pts[:2])], edge)
        return
    tops = []
    for i in range(w):
        t = abs(tilt) * (i / (w - 1) if tilt > 0 else (w - 1 - i) / (w - 1))
        tops.append(y + int(round(t)))
    cells = [(x + i, j) for i in range(w) for j in range(tops[i], y + h) if not (j == y + h - 1 and i in (0, w - 1))]
    c.put(cells, pal[1])
    c.put([(px, py) for (px, py) in cells if py == y + h - 1], pal[0])
    inner = w - 2 if tilt > 0 else 1  # the tall, inner side of the eye
    c.put([(x + inner, j) for j in range(tops[inner] + 1, y + h - 2)], pal[2])
    c.put([(x + inner + (-1 if tilt > 0 else 1), j) for j in range(tops[inner] + 2, y + h - 2)], pal[2])
    if pupil is not None:
        pxl = x + (1 if w > 4 else 0)
        c.put([(pxl, y + h - 3), (pxl + 1, y + h - 3), (pxl, y + h - 2), (pxl + 1, y + h - 2)], pupil)
    for b in range(brow):
        c.put([(x + i, tops[i] - 1 - b) for i in range(-1, w + 1) if 0 <= i < w] + [(x - 1, tops[0] - 1 - b), (x + w, tops[-1] - 1 - b)], edge)


def zigzag(a: tuple[float, float], b: tuple[float, float], n: int, amp: float, salt: int = 0) -> list[tuple[float, float]]:
    """A jagged path from a to b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy) or 1
    px, py = -dy / ln, dx / ln
    pts = [a]
    for i in range(1, n):
        t = i / n
        off = amp * (1 if i % 2 else -1) * (0.6 + 0.8 * noise(i, salt, 7))
        pts.append((a[0] + dx * t + px * off, a[1] + dy * t + py * off))
    pts.append(b)
    return pts


def bolt(c: Canvas, pts: list[tuple[float, float]], w: float = 1.6, taper: float = 0.5) -> None:
    """A lightning bolt along the points: orange rim, yellow body, white-hot core."""
    path = polyline(pts)
    n = max(1, len(path) - 1)
    for layer, col in ((0.0, BOLT[1]), (0.75, BOLT[2]), (1.5, BOLT[3])):
        for i, (x, y) in enumerate(path):
            r = w * (1 - (1 - taper) * i / n) - layer
            if r > 0.3:
                c.put(disc(x + 0.5, y + 0.5, r), col, BOLT[0])
            elif layer == 0.0:
                c.put([(x, y)], col, BOLT[0])


def spark(c: Canvas, x: float, y: float, big: bool = False) -> None:
    x, y = int(x), int(y)
    c.put([(x, y)], BOLT[3])
    arms = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
    c.put([p for p in arms if p not in c.px], BOLT[2])
    if big:
        c.put([p for p in ((x - 2, y), (x + 2, y), (x, y - 2), (x, y + 2)) if p not in c.px], BOLT[1])


def rain(c: Canvas, x0: float, x1: float, y0: float, y1: float, f: float, count: int, slant: float = 0.35, salt: int = 0) -> None:
    """Short streaks falling between y0 and y1 (drawn only on empty pixels)."""
    span = max(1.0, y1 - y0)
    for i in range(count):
        x = x0 + (i + 0.5) / count * (x1 - x0) + (noise(i, 2, salt) - 0.5) * 3
        fall = (noise(i, 5, salt) * span + f * span / 4) % span
        y = y0 + fall
        ln = 3 if noise(i, 9, salt) > 0.4 else 2
        for k in range(ln):
            p = (int(x - (fall + k) * slant), int(y + k))
            if p not in c.px and p[1] < y1:
                c.put([p], RAIN[1 if k == ln - 1 else 0])


# ══════════════════════════════════════════════════════════════════════════════════════════════
# Snakes: the hissling and the serpent
# ══════════════════════════════════════════════════════════════════════════════════════════════

SNAKES = {
    'hissling': dict(
        skin=ramp('17504a', '1f7a58', '35a85c', '7ad25c', 'c8f07e'),
        band=ramp('0f3038', '134846', '19644e', '26864f', '4aa854'),
        edge=hexc('0d2530'),
        belly=ramp('a56f34', 'e0b04e', 'f8de86', 'fff5c2'),
        eye=ramp('e8801c', 'ffd83a', 'fff6a8'),
    ),
    'serpent': dict(
        skin=ramp('112f3c', '164f4a', '1f7a52', '49ab52', '9ad866'),
        band=ramp('2a1238', '43184e', '6a2262', '963a6e', 'c4628a'),
        edge=hexc('0a1622'),
        belly=ramp('8a5a2c', 'd29a40', 'f4cf6a', 'fff0b0'),
        eye=ramp('f0621c', 'ffc22e', 'fff39a'),
    ),
}
MOUTH = ramp('4a0c26', '8a1436', 'c42a48')
TONGUE = ramp('a81c3c', 'ee4058')
FANG = ramp('b8bcd0', 'ffffff')


def snake_part(c: Canvas, pal: dict, surf, back_sign: float, period: float = 9.0, phase: float = 0.0, belly_at: float = 0.42, saddles: bool = True):
    """One length of snake: banded back, plated belly. `back_sign` says which side of the tube is the back."""
    skin, band, belly = pal['skin'], pal['band'], pal['belly']
    length = max(v[4] for v in surf.values())

    def pick(x: int, y: int, tone: int, s: float, u: float):
        side = u * back_sign  # 1 at the back edge, -1 at the belly edge
        if side < -belly_at:
            if int(s + phase) % 4 == 0:
                return belly[0]
            return belly[min(len(belly) - 1, max(1, tone - 1))]
        if not saddles or s < 0.5 or s > length - 0.5:  # (the rounded ends stay plain)
            return None
        # Saddle bands across the back, narrowing toward the flanks.
        k = abs((s + phase) % period - period / 2)
        width = 6.0 * math.sqrt(max(0.0, (side + 0.3) / 1.3))
        if side > 0.2 and k < 0.8 and width > 3.4:
            return skin[min(len(skin) - 1, tone + 1)]  # pale scale in the middle of each saddle
        if k < width / 2 + 0.4:
            return band[tone]
        return None

    return c.solid(surf, skin, pal['edge'], pick=pick)


def paint_hissling(
    c: Canvas,
    head: tuple[float, float] = (0, 0),
    jaw: float = 0.0,
    tongue: float = 0.0,
    eye: str = 'open',
    tail: float = 0.0,
    squash: float = 0.0,
    lean: float = 0.0,
) -> None:
    """
    `head` moves the head (x negative = toward the hero), `jaw` opens the mouth 0..1, `tongue`
    flicks 0..1, `tail` wags the tip -1..1, `squash` flattens the coils 0..1, `lean` tips the neck.
    """
    pal = SNAKES['hissling']
    sq = squash * 3.0
    base = GY

    # Tail tip, curling up behind.
    tx = 86
    c_tail = tube(
        [(tx - 8, base - 6, 4.6), (tx + 4, base - 5.5, 3.6), (tx + 11, base - 8 - tail * 1.5, 2.4), (tx + 14 + tail * 2, base - 15 - tail * 2, 1.2)]
    )
    snake_part(c, pal, c_tail, back_sign=-1, phase=3)

    # Two stacked coils.
    low = tube([(43, base - 7, 6.6), (64, base - 7.4, 7.2), (86, base - 7, 6.4)], smooth=4)
    snake_part(c, pal, low, back_sign=-1, phase=0, belly_at=0.62)
    up_y = base - 18.5 + sq
    high = tube([(50, up_y, 6.0), (65, up_y - 0.6, 6.6), (80, up_y, 5.8)], smooth=4)
    snake_part(c, pal, high, back_sign=-1, phase=4.5, belly_at=0.7)

    # Neck: an S rising from the right of the coils to the head.
    hx, hy = 55 + head[0], 77 + head[1] + sq
    nx0, ny0 = 77, up_y - 3
    neck = tube(
        [
            (nx0, ny0 + 3, 5.6),
            (nx0 + 2.5 + lean, lerp(ny0, hy, 0.38), 5.4),
            (lerp(nx0, hx, 0.42) + 3 + lean, lerp(ny0, hy, 0.8) - 1, 5.2),
            (hx + 9, hy + 1.5, 5.2),
            (hx + 3, hy + 1.5, 5.4),
        ]
    )
    snake_part(c, pal, neck, back_sign=1, phase=2, belly_at=0.3)

    snake_head(c, pal, hx, hy, 1.12, jaw, tongue, eye)


def snake_head(c: Canvas, pal: dict, hx: float, hy: float, k: float, jaw: float, tongue: float, eye: str, fangs: bool = False, eye_size: int = 5) -> None:
    """A snake's head looking left; `k` scales it."""
    skin, belly, edge = pal['skin'], pal['belly'], pal['edge']
    drop = jaw * 5.5 * k

    # Lower jaw (belly-coloured), dropping open.
    jaw_surf = tube([(hx + 3 * k, hy + 4 * k, 3.6 * k), (hx - 5 * k, hy + 4.6 * k + drop * 0.6, 3.0 * k), (hx - 11 * k, hy + 4.4 * k + drop, 2.0 * k)], smooth=3)
    c.solid(jaw_surf, belly, edge, bands=(0.05, 0.4, 0.8))
    if jaw > 0.15:
        # Inside of the mouth, between the jaws.
        gape = poly([(hx + 2 * k, hy + 2 * k), (hx - 12.5 * k, hy + 2.5 * k), (hx - 11 * k, hy + 3.4 * k + drop), (hx + 1 * k, hy + 4.5 * k + drop * 0.4)])
        c.put(gape, MOUTH[0], edge)
        c.put([(x, y) for (x, y) in gape if y >= hy + 3.4 * k + drop * 0.55], MOUTH[1], edge)
    if tongue > 0:
        ty = hy + 3.2 * k + drop * 0.5
        tl = (5 + 6 * tongue) * k
        x0 = hx - 10 * k
        c.put(line((x0, ty), (x0 - tl, ty + 1)), TONGUE[1], TONGUE[0])
        fx, fy = int(x0 - tl), int(ty + 1)
        c.put([(fx - 1, fy - 1), (fx - 2, fy - 2), (fx - 1, fy + 1), (fx - 2, fy + 2)], TONGUE[1], TONGUE[0])

    # Skull and snout.
    skull = union(
        ball(hx, hy - 0.5 * k, 8.4 * k, 6.6 * k),
        tube([(hx - 2 * k, hy + 0.4 * k, 5.6 * k), (hx - 8 * k, hy + 1.0 * k, 4.6 * k), (hx - 12 * k, hy + 1.6 * k, 3.0 * k)], smooth=3),
    )
    head_px = c.solid(skull, skin, edge, lift=0.04)
    # Pale lip line along the upper jaw.
    for x in range(int(hx - 13 * k), int(hx + 2 * k)):
        ys = [y for (px, y) in head_px if px == x]
        if ys and (x, max(ys)) in c.px and x < hx - 1 * k:
            c.px[(x, max(ys))] = belly[1]
    if fangs or jaw > 0.4:
        for fx, ln in ((hx - 10.5 * k, 3.4 * k), (hx - 6.5 * k, 2.6 * k)):
            n = max(2, int(round(ln * max(0.6, jaw))))
            c.put([(fx, hy + 4.2 * k + i) for i in range(n)], FANG[1], edge)
            c.put([(fx + 1, hy + 4.2 * k + i) for i in range(n - 1)], FANG[0], edge)

    # Eye, with an angry brow sloping down toward the snout.
    ex, ey = int(round(hx - 5 * k)), int(round(hy - 3 * k))
    s = eye_size - 3
    e = pal['eye']
    if eye == 'shut':
        c.put(polyline([(ex - 1, ey + 2), (ex + 1, ey + 1 + s), (ex + 3 + s, ey + 2)]), edge)
    else:
        w, h = eye_size, eye_size
        eye_px = [(ex + i, ey + j) for j in range(h) for i in range(w) if not ((i in (0, w - 1)) and (j in (0, h - 1)))]
        c.put(eye_px, e[1])
        c.put([(ex + i, ey + h - 1) for i in range(1, w - 1)], e[0])
        c.put([(ex + w - 1, ey + j) for j in range(1, h - 1)], e[0])
        c.put([(ex + 1, ey + j) for j in range(1, h - 1 if eye == 'open' else h - 2)], INK)  # slit pupil
        c.put([(ex + 2, ey + 1)], e[2])
        if eye == 'half':
            c.put([(ex + i, ey) for i in range(w)], skin[1])
            c.put([(ex + i, ey + 1) for i in range(w)], edge)
        # Dark rim and brow.
        c.put([(ex - 1, ey + j) for j in range(1, h - 1)], edge)
        c.put(polyline([(ex - 2, ey + 1), (ex + 1, ey - 1), (ex + w + 1, ey - 2)]), edge)
        c.put(polyline([(ex - 1, ey), (ex + 1, ey - 2 + 1)]), edge)
    # Nostril.
    c.put([(int(hx - 12.5 * k), int(hy + 0.2 * k))], edge)


def hissling_frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        paint_hissling(
            c,
            head=(wave01(f, n) * 1.6, wave01(f, n, 0.25) * 1.2),
            lean=wave01(f, n, 0.1) * 1.0,
            tongue=(0, 0, 0, 0, 0.5, 1, 0.6, 0)[f],
            eye='half' if f == 2 else 'open',
            tail=wave01(f, n, 0.4),
        )
    elif state == 'attack':
        # Rear back, strike, hold, recover.
        hx, hy, jw, ln = ((5, -3, 0.2, 2), (8, -5, 0.6, 3), (9, -6, 1, 3), (-20, 6, 1, -6), (-23, 8, 1, -7), (-17, 5, 0.8, -5), (-7, 1, 0.3, -2), (-1, 0, 0, 0))[f]
        paint_hissling(c, head=(hx, hy), jaw=jw, lean=ln, tail=(1, 1, 1, -1, -1, -0.5, 0, 0)[f], squash=(0, 0, 0, 0.5, 0.6, 0.4, 0.2, 0)[f])
    elif state == 'hurt':
        hx, hy = ((9, 3), (11, 4), (7, 3), (3, 1))[f]
        paint_hissling(c, head=(hx, hy), eye='shut', jaw=(0.5, 0.4, 0.2, 0)[f], lean=(4, 5, 3, 1)[f], squash=(0.8, 1, 0.6, 0.2)[f], tail=1)
    else:  # death
        if f < 3:
            paint_hissling(c, head=(8 + f * 2, 6 + f * 9), eye='shut', jaw=0.3, lean=4 + f, squash=1 + f * 1.4, tail=-1)
        c.outline()
        if f >= 2:
            poof(c, 64, GY - 16, (f - 2) / 5.5, 1.15, salt=1)
            c.outline()
        return c.image()
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


def paint_serpent(
    c: Canvas,
    head: tuple[float, float] = (0, 0),
    jaw: float = 0.0,
    tongue: float = 0.0,
    eye: str = 'open',
    tail: float = 0.0,
    squash: float = 0.0,
    lean: float = 0.0,
    flare: float = 0.0,
) -> None:
    """The great serpent: three coils, a spread hood and bared fangs. Parameters as the hissling's; `flare` spreads the hood."""
    pal = SNAKES['serpent']
    skin, band, edge = pal['skin'], pal['band'], pal['edge']
    sq = squash * 3.0
    base = GY

    # Tail, curling up behind.
    c_tail = tube(
        [(92, base - 8, 6.4), (104, base - 7.5, 5.0), (112, base - 12 - tail * 1.5, 3.4), (115 + tail * 2, base - 22 - tail * 2, 2.0), (112 + tail * 4, base - 30 - tail, 1.0)]
    )
    snake_part(c, pal, c_tail, back_sign=-1, phase=3, period=11)

    # Three stacked coils.
    y1 = base - 9.6
    snake_part(c, pal, tube([(27, y1, 8.8), (62, y1 - 0.6, 9.8), (97, y1, 8.6)], smooth=4), back_sign=-1, period=11, belly_at=0.64)
    y2 = base - 25 + sq * 0.5
    snake_part(c, pal, tube([(36, y2, 8.2), (63, y2 - 0.6, 9.0), (91, y2, 8.0)], smooth=4), back_sign=-1, period=11, phase=5.5, belly_at=0.72)
    y3 = base - 39.5 + sq
    snake_part(c, pal, tube([(46, y3, 7.6), (65, y3 - 0.5, 8.2), (84, y3, 7.4)], smooth=4), back_sign=-1, period=11, phase=1, belly_at=0.76)

    hx, hy = 55 + head[0], 43 + head[1] + sq
    nx0, ny0 = 81, y3 - 4
    spine = [
        (nx0, ny0 + 4, 7.8),
        (nx0 + 5 + lean, lerp(ny0, hy, 0.36), 7.6),
        (lerp(nx0, hx, 0.3) + 6 + lean, lerp(ny0, hy, 0.74), 7.4),
        (hx + 15, hy + 2.5, 7.2),
        (hx + 5, hy + 2, 7.4),
    ]
    # Hood, spread behind the upper neck: green rim, purple lining with two pale eye-spots.
    kx, ky = lerp(nx0, hx, 0.3) + 4.5 + lean * 0.8, lerp(ny0, hy, 0.7)
    rx, ry = 18.5 + flare * 2.5, 17.5 + flare
    c.solid(ball(kx, ky, rx, ry), skin, edge, bands=(0.3, 0.62, 0.9, 2.0), lift=-0.08)
    lining = ball(kx - 0.5, ky + 0.5, rx - 3, ry - 3)
    c.solid(lining, band, None, bands=(0.24, 0.52, 0.8, 0.97), seam=False)
    for p in lining:
        c.edge[p] = edge
    for ox in (-rx + 7.5, rx - 7.5):
        spot = disc(kx + ox, ky - 1.5, 2.6, 3.4)
        c.put([p for p in spot if p in lining], pal['belly'][1], edge)
        c.put([p for p in disc(kx + ox, ky - 1.5, 1.2, 1.8) if p in lining], band[0], edge)

    neck = tube(spine)
    snake_part(c, pal, neck, back_sign=1, phase=2, period=11, belly_at=0.26, saddles=False)
    snake_head(c, pal, hx, hy, 1.5, jaw, tongue, eye, fangs=True, eye_size=6)


def serpent_frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        paint_serpent(
            c,
            head=(wave01(f, n) * 2.2, wave01(f, n, 0.25) * 1.6),
            lean=wave01(f, n, 0.1) * 1.4,
            flare=wave01(f, n, 0.5) * 0.5 + 0.5,
            tongue=(0, 0, 0, 0.5, 1, 0.6, 0, 0)[f],
            eye='half' if f == 7 else 'open',
            tail=wave01(f, n, 0.4),
            jaw=0.12,
        )
    elif state == 'attack':
        hx, hy, jw, ln = ((6, -4, 0.3, 2), (10, -7, 0.7, 4), (11, -8, 1, 4), (-24, 14, 1, -8), (-28, 18, 1, -10), (-20, 12, 0.8, -7), (-8, 3, 0.4, -3), (-1, 0, 0.15, 0))[f]
        paint_serpent(c, head=(hx, hy), jaw=jw, lean=ln, flare=(0.6, 1, 1.3, 1.3, 1.2, 1, 0.7, 0.5)[f], tail=(1, 1, 1, -1, -1, -0.5, 0, 0)[f], squash=(0, 0, 0, 0.5, 0.6, 0.4, 0.2, 0)[f])
    elif state == 'hurt':
        hx, hy = ((11, 4), (14, 6), (9, 4), (4, 1))[f]
        paint_serpent(c, head=(hx, hy), eye='shut', jaw=(0.6, 0.5, 0.3, 0.15)[f], lean=(5, 6, 4, 1)[f], squash=(0.8, 1, 0.6, 0.2)[f], tail=1, flare=-0.6)
    else:  # death
        if f < 3:
            paint_serpent(c, head=(10 + f * 3, 8 + f * 14), eye='shut', jaw=0.4, lean=5 + f, squash=1 + f * 2.0, tail=-1, flare=-1)
        c.outline()
        if f >= 2:
            poof(c, 64, GY - 28, (f - 2) / 5.5, 2.0, salt=2)
            c.outline()
        return c.image()
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


# ══════════════════════════════════════════════════════════════════════════════════════════════
# Clouds: the squall and the storm cloud
# ══════════════════════════════════════════════════════════════════════════════════════════════

STORM = dict(
    tones=ramp('1a1d3c', '2b3259', '455180', '6a79a8', 'a2b0d4'),
    back=ramp('141630', '1f2446', '303962', '485284', '6a79a8'),
    edge=hexc('0b0d20'),
    # (dx, dy, radius, breathing phase) around the cloud's centre
    front=[(-28, 9, 13, 0.0), (-13, 1, 15, 0.3), (6, -2, 17, 0.6), (23, 5, 14, 0.9), (34, 13, 10, 0.2), (-37, 15, 9, 0.7),
           (-25, 19, 8, 0.5), (-9, 21, 9, 0.1), (8, 21, 9, 0.8), (24, 20, 8, 0.4)],
    behind=[(-21, -9, 11, 0.4), (-4, -16, 13, 0.8), (15, -12, 12, 0.1), (29, -3, 9, 0.6)],
    base=27,
)
SQUALL = dict(
    tones=ramp('44547e', '6a7ea8', '95a9cc', 'c2d2e8', 'f2f7fd'),
    back=ramp('3a486e', '586a94', '7d92b8', 'a6b9d8', 'ccdaee'),
    edge=hexc('20284a'),
    front=[(-15, 5, 10, 0.0), (-4, -1, 12, 0.3), (10, 1, 11, 0.6), (19, 8, 8, 0.9), (-21, 10, 7, 0.5),
           (-12, 12, 7, 0.2), (0, 13, 8, 0.7), (11, 12, 7, 0.4)],
    behind=[(-9, -8, 8, 0.4), (5, -9, 9, 0.8), (17, -3, 7, 0.1)],
    base=18,
)


def cloud_body(c: Canvas, spec: dict, cx: float, cy: float, f: float, n: int, sx: float = 1.0, sy: float = 1.0,
               spread: float = 0.0, shrink: float = 0.0, lift: float = 0.0, glow: float = 0.0) -> set:
    """
    The puffs of a cloud, breathing over an n-frame loop. `spread` pushes them apart and `shrink`
    (0..1) thins them (for breaking up); `lift` brightens the whole cloud; `glow` lights its
    underside from below.
    """
    def puffs(items, salt):
        out = []
        for i, (dx, dy, r, ph) in enumerate(items):
            rr = (r + 0.7 * math.sin((f / n + ph) * math.tau)) * (1 - shrink * (0.7 + 0.5 * noise(i, salt, 3)))
            if rr < 1.3:
                continue
            d = math.hypot(dx, dy) or 1
            push = spread * (0.6 + 0.8 * noise(i, salt, 4))
            out.append(ball(cx + (dx + dx / d * push) * sx, cy + (dy + dy / d * push * 0.8) * sy - spread * 0.25, rr * sx, rr * sy))
        return out

    base = cy + spec['base'] * sy + (spread * 0.6 if spread else 0)
    behind = {p: v for p, v in union(*puffs(spec['behind'], 1)).items()} if puffs(spec['behind'], 1) else {}
    front_list = puffs(spec['front'], 2)
    front = union(*front_list) if front_list else {}
    if not spread:
        behind = {p: v for p, v in behind.items() if p[1] < base}
        front = {p: v for p, v in front.items() if p[1] < base}
    def underlit(x: int, y: int, tone: int, s_: float, u_: float):
        # Lightning inside: the undersides of the puffs catch a warm light.
        ny = front[(x, y)][2]
        if glow <= 0 or spread or y < base - 8 or ny < 0.62 - glow * 0.2:
            return None
        return BOLT[2] if ny > 0.9 and glow > 0.6 else BOLT[1] if ny > 0.78 else spec['tones'][3]

    body = c.solid(behind, spec['back'], spec['edge'], lift=lift - 0.04, seam=False) if behind else set()
    body |= c.solid(front, spec['tones'], spec['edge'], lift=lift, seam=bool(behind), pick=underlit) if front else set()
    return body


def paint_storm_cloud(c: Canvas, f: float, n: int, at: tuple[float, float] = (0, 0), sx: float = 1.0, sy: float = 1.0,
                      eyes: str = 'open', mouth: str = 'scowl', glow: float = 0.0, lift: float = 0.0, flicker: int = 0,
                      strike: float = 0.0, charge: float = 0.0, rain_f: float | None = None) -> None:
    cx, cy = GX + at[0], 58 + at[1]
    base = cy + STORM['base'] * sy
    cloud_body(c, STORM, cx, cy, f, n, sx, sy, lift=lift, glow=glow)

    # Face, low on the side turned toward the hero.
    fx, fy = cx - 12 * sx, cy + 6 * sy
    shut = eyes == 'shut'
    big = 1 if eyes == 'wide' else 0
    glare(c, fx - 12, fy - big, 7, 5 + big, 3, GLOW_EYE, STORM['edge'], shut, pupil=INK if not big else None)
    glare(c, fx + 3, fy - big, 8, 6 + big, -3, GLOW_EYE, STORM['edge'], shut, pupil=INK if not big else None)
    mx, my = fx, fy + 11
    if mouth == 'roar':
        maw = poly([(mx - 8, my - 1), (mx + 7, my - 2), (mx + 6, my + 5), (mx - 6, my + 5)])
        c.put(maw, STORM['edge'])
        c.put(fine((x, y) for (x, y) in maw if y >= my + 3 and mx - 5 <= x <= mx + 4), BOLT[1])
        c.put(fine((x, y) for (x, y) in maw if math.floor(y) == my + 4 and mx - 4 <= x <= mx + 3), BOLT[2])
        c.put([(mx - 6 + k * 3, my - 1 + (1 if k % 2 else 0)) for k in range(5)], STORM['tones'][4])
    else:
        frown = [(mx - 7, my + 3), (mx - 5, my + 1), (mx - 2, my), (mx + 2, my), (mx + 5, my + 1), (mx + 7, my + 3)]
        if mouth == 'wince':
            frown = [(mx - 6, my + 1), (mx - 3, my + 2), (mx, my), (mx + 3, my + 2), (mx + 6, my + 1)]
        pts = polyline(frown)
        c.put(pts + [(x, y + 1) for (x, y) in pts], STORM['edge'])

    # Rain under the base.
    rain(c, cx - 30 * sx, cx + 30 * sx, base + 1, GY - 1, f if rain_f is None else rain_f, 9, salt=4)

    # Small flickers of lightning under the cloud while it broods.
    if flicker:
        x0 = cx + (-18 if flicker == 1 else 14)
        bolt(c, zigzag((x0, base - 2), (x0 - 5, base + 13), 3, 2.6, salt=flicker), w=1.2, taper=0.4)
    for i in range(int(charge * 6)):
        a = i * 2.4 + f
        spark(c, cx + math.cos(a) * (40 + 4 * (i % 2)) * sx, cy + 6 + math.sin(a) * 26 * sy, big=i % 3 == 0)
    if strike > 0:
        # The bolt: from the cloud's belly down to the ground in front of it.
        end = (cx - 46, GY - 2)
        pts = zigzag((cx - 14, base - 4), end, 5, 5.5, salt=3)
        bolt(c, pts, w=2.6 * strike + 0.6, taper=0.55)
        if strike > 0.7:
            fork = zigzag(pts[2], (pts[2][0] - 15, pts[2][1] + 4), 3, 2.5, salt=5)
            bolt(c, fork, w=1.3, taper=0.3)
        for i in range(5):
            a = math.pi * (1.05 + 0.9 * i / 4)
            d = 5 + 5 * strike + (i % 2) * 3
            spark(c, end[0] + math.cos(a) * d, end[1] + math.sin(a) * d * 0.7, big=i % 2 == 0)


def storm_cloud_frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        bob = wave01(f, n) * 1.6
        fl = (0, 0, 1, 0, 0, 0, 2, 0)[f]
        paint_storm_cloud(c, f, n, at=(0, bob), flicker=fl, glow=0.5 if fl else 0.0)
    elif state == 'attack':
        k = (0.3, 0.7, 1.0, 0, 0, 0, 0, 0)[f]
        strike = (0, 0, 0, 1.0, 0.8, 0.35, 0, 0)[f]
        s = (1.03, 1.07, 1.1, 1.02, 0.97, 0.98, 1.0, 1.0)[f]
        paint_storm_cloud(
            c, f, n, at=((2, 4, 5, -3, -4, -2, -1, 0)[f], (-2, -4, -5, 3, 4, 2, 1, 0)[f]), sx=s, sy=s,
            eyes='wide' if f in (1, 2, 3, 4) else 'open', mouth='roar' if 2 <= f <= 5 else 'scowl',
            charge=k, strike=strike, glow=(0.3, 0.6, 1, 1, 0.8, 0.4, 0, 0)[f], lift=(0, 0.03, 0.06, 0.2, 0.1, 0.03, 0, 0)[f],
        )
    elif state == 'hurt':
        sx, sy = ((1.1, 0.86), (1.13, 0.82), (1.06, 0.92), (1.02, 0.98))[f]
        paint_storm_cloud(c, f, n, at=((6, 3), (9, 4), (6, 2), (2, 1))[f], sx=sx, sy=sy, eyes='shut', mouth='wince')
    else:  # death: the cloud breaks into puffs that thin away
        k = f / (n - 1)
        if f < 2:
            paint_storm_cloud(c, f, n, at=(6 - f * 2, 3), sx=1.08, sy=0.9, eyes='shut', mouth='wince', lift=0.1 * f)
        else:
            kk = (f - 1) / (n - 2)
            cloud_body(c, STORM, GX, 58, f, n, spread=26 * ease(kk), shrink=kk ** 1.3, lift=0.12 + 0.2 * kk)
            if f == 2:
                spark(c, GX - 10, 62, big=True)
                spark(c, GX + 14, 52)
    c.outline()
    im = c.image()
    return flash(im, 0.5) if state == 'hurt' and f == 0 else im


def paint_squall(c: Canvas, f: float, n: int, at: tuple[float, float] = (0, 0), sx: float = 1.0, sy: float = 1.0,
                 eyes: str = 'open', blow: float = 0.0, puff: float = 0.0, lift: float = 0.0, tail: float = 1.0) -> None:
    """A racing little raincloud. `puff` swells its cheeks and `blow` (0..1) sends a gust out of its mouth."""
    cx, cy = GX + 2 + at[0], 80 + at[1]
    T, edge = SQUALL['tones'], SQUALL['edge']
    base = cy + SQUALL['base'] * sy

    # Streamers of cloud trailing behind (it is always rushing forward).
    if tail > 0:
        for i, (oy, ln, r) in enumerate(((-6, 26, 4.2), (3, 32, 4.8), (11, 22, 3.6))):
            w = math.sin((f / n + i * 0.33) * math.tau)
            x0, y0 = cx + 14 * sx, cy + oy * sy
            pts = [(x0, y0, r), (x0 + ln * 0.45 * tail, y0 + w * 1.5 - 1, r * 0.75), (x0 + ln * 0.8 * tail, y0 - w * 2, r * 0.45), (x0 + ln * tail, y0 - w * 3 - 1, 0.7)]
            c.solid(tube(pts), SQUALL['back'], edge, seam=False)

    cloud_body(c, SQUALL, cx, cy, f, n, sx * (1 + puff * 0.08), sy * (1 + puff * 0.1), lift=lift)

    # Face: narrowed eyes and a mouth pursed to blow.
    fx, fy = cx - 9 * sx, cy + 1 * sy
    shut = eyes == 'shut'
    glare(c, fx - 8, fy, 5, 4, 2, DARK_EYE, edge, shut, brow=1)
    glare(c, fx + 2, fy, 6, 5, -2, DARK_EYE, edge, shut, brow=1)
    if not shut:
        c.put([(fx - 7, fy + 2), (fx + 6, fy + 2)], DARK_EYE[2])
    mx, my = int(fx - 4), int(fy + 8 + puff)
    if blow > 0 or puff > 0.5:
        c.put([(mx + i, my + j) for i in range(-2, 2) for j in range(-2, 2) if not (i in (-2, 1) and j in (-2, 1))], edge)
        c.put([(mx - 1, my - 1), (mx, my - 1), (mx - 1, my), (mx, my)], DARK_EYE[1])
    else:
        c.put([(mx - 1, my - 1), (mx, my - 1), (mx - 2, my), (mx + 1, my), (mx - 1, my + 1), (mx, my + 1)], edge)
    # Cheeks.
    blush = hexc('e89ab4')
    c.put([(fx - 11, fy + 6), (fx - 10, fy + 6), (fx + 8, fy + 7), (fx + 9, fy + 7)], blush)

    rain(c, cx - 17 * sx, cx + 19 * sx, base + 1, GY - 1, f, 6, slant=0.6, salt=9)

    if blow > 0:
        # A cone of wind: curling white streamers and little puffs flying toward the hero.
        reach = 44 * blow
        for i, oy in enumerate((-8, 0, 8)):
            y0 = my + oy * 0.3
            ln = reach * (0.8 + 0.2 * noise(i, 1, 3))
            x1, y1 = mx - 5 - ln, y0 + oy * 1.0
            s_ = -1 if oy <= 0 else 1
            hook = [(x1 - 3, y1 + s_ * 2.5, 1.5), (x1 - 1, y1 + s_ * 5.5, 1.3), (x1 + 3, y1 + s_ * 4.5, 0.8)] if blow > 0.5 else []
            pts = [(mx - 4, y0, 0.9), (mx - 5 - ln * 0.5, y0 + oy * 0.45, 2.0), (x1, y1, 1.8)] + hook
            c.solid(tube(pts), T[3:], T[1], bands=(0.45,), seam=False)
        for i in range(3):
            d = reach * (0.4 + 0.3 * i)
            c.solid(ball(mx - 5 - d, my - 4 + (i % 2) * 8, 2.8 - i * 0.4), T[2:], T[1], bands=(0.3, 0.7), seam=False)


def spline_pts(pts: list[tuple[float, float]]) -> list:
    return curve(pts, 8)


def curl(x: float, y: float, r: float, up: bool = True) -> list:
    """A little hook at the end of a streak of wind."""
    s = -1 if up else 1
    return curve([(x, y), (x - r, y + s * r * 0.4), (x - r * 0.9, y + s * r * 1.5), (x + r * 0.2, y + s * r * 1.6), (x + r * 0.5, y + s * r * 0.9)], 6)


def squall_frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        paint_squall(c, f, n, at=(wave01(f, n, 0.25) * 1.2, wave01(f, n) * 2.2), puff=max(0.0, wave01(f, n, 0.5)) * 0.4)
    elif state == 'attack':
        puff = (0.5, 1.0, 1.4, 0.2, 0, 0, 0, 0)[f]
        blow = (0, 0, 0, 0.6, 0.8, 0.7, 0.4, 0)[f]  # 0.8 at most: a longer gust leaves the cell and is cut off
        paint_squall(c, f, n, at=((3, 5, 6, -4, -5, -3, -1, 0)[f], (-1, -2, -3, 1, 2, 1, 0, 0)[f]), puff=puff, blow=blow,
                     sx=(1, 1, 1, 0.94, 0.92, 0.95, 0.98, 1)[f])
    elif state == 'hurt':
        sx, sy = ((1.1, 0.86), (1.14, 0.8), (1.07, 0.9), (1.02, 0.97))[f]
        paint_squall(c, f, n, at=((5, 2), (8, 3), (5, 2), (2, 0))[f], sx=sx, sy=sy, eyes='shut', tail=0.7)
    else:
        if f < 2:
            paint_squall(c, f, n, at=(5 - f, 2), sx=1.1, sy=0.86, eyes='shut', lift=0.1 * f, tail=0.5)
        else:
            kk = (f - 1) / (n - 2)
            cloud_body(c, SQUALL, GX + 2, 80, f, n, spread=20 * ease(kk), shrink=kk ** 1.3, lift=0.1 + 0.1 * kk)
    c.outline()
    im = c.image()
    return flash(im, 0.5) if state == 'hurt' and f == 0 else im


# ══════════════════════════════════════════════════════════════════════════════════════════════
# Whirlwinds: the gust and the tempest
# ══════════════════════════════════════════════════════════════════════════════════════════════

GUST = dict(tones=ramp('4c5f90', '7489b8', 'a4b9da', 'd3e3f3', 'ffffff'), edge=hexc('222a4c'))
TEMPEST = dict(tones=ramp('1c2048', '2f386c', '4a5994', '7584b8', 'acbadd'), edge=hexc('0b0d24'))
SPRAY = ramp('4f93bd', '9fd3ea', 'e4f6fc', 'ffffff')
LEAF = (hexc('6fc04e'), hexc('b0803c'), hexc('e0c060'))


def funnel(c: Canvas, pal: dict, f: float, n: int, cx: float = GX, levels: int = 7, bottom: float = GY - 4,
           spacing: float = 7.6, r0: float = 3.6, grow: float = 3.1, ry: float = 5.6, sway: float = 1.6,
           lean: float = 0.0, squeeze: float = 1.0, shrink: float = 0.0, scatter: float = 0.0, tails: float = 1.0,
           lift: float = 0.0) -> list:
    """
    A whirlwind: stacked rings of wind, widening upward. Returns each ring's (x, y, rx), or None
    where it has thinned away. `lean` bends the top toward the hero, `squeeze` packs the rings
    together, `shrink` (0..1) thins them and `scatter` knocks them out of line.
    """
    T, edge = pal['tones'], pal['edge']
    rings: list = []
    for i in range(levels):
        t = i / (levels - 1)
        y = bottom - i * spacing * squeeze - scatter * i * 0.9
        rx = (r0 + grow * i) * max(0.0, 1 - shrink * (1.25 - 0.45 * noise(i, 3, 6)))
        x = cx - lean * t ** 1.6 + sway * math.sin((f / n + i * 0.14) * math.tau) * (0.25 + 0.75 * t)
        x += scatter * (noise(i, 1, 5) - 0.5) * 9
        if rx < 1.4:
            rings.append(None)
            continue
        rings.append((x, y, rx))
        yy = min(ry, rx * 0.8 + 1.6)
        # A wisp flicking off the ring's end, on alternate sides.
        if tails > 0 and i > 0:
            side = 1 if i % 2 else -1
            w = math.sin((f / n + i * 0.31) * math.tau)
            ln = (3.5 + 2.5 * w + t * 3) * tails
            if ln > 1.5:
                wisp = tube([(x + side * (rx - 2), y + 0.5, min(2.6, yy * 0.6)), (x + side * (rx + ln * 0.6), y - 1 - w, 1.7), (x + side * (rx + ln), y - 3.5 - w * 1.5, 0.6)], smooth=3)
                c.solid(wisp, T, edge, seam=False, lift=lift)
        ring = c.solid(ball(x, y, rx, yy), T, edge, seam=T[0], lift=lift)
        # Streaks sliding round the ring show it turning.
        a = (f / n) * math.tau + i * 1.9
        for k, (off, tone, dy) in enumerate(((0.0, 4, -1), (2.6, 1, 1))):
            ang = a + off
            if math.sin(ang) < -0.25 or rx < 5:
                continue
            sx_ = x + math.cos(ang) * rx * 0.72
            ln = max(2, int(rx * 0.42 * (0.4 + 0.6 * abs(math.sin(ang)))))
            for q in range(ln):
                p_ = (int(sx_ - ln / 2 + q), int(y + dy + (1 if yy > 4.5 and k == 0 else 0) - 1))
                if p_ in ring and c.px.get(p_) in T[1:4]:
                    c.px[p_] = T[tone]
    # The open mouth of the funnel.
    top = rings[-1]
    if top and top[2] > 8:
        x, y, rx = top
        hole = disc(x, y - ry * 0.42, rx - 4.5, ry * 0.36)
        c.tint(hole, T[1])
        c.tint([(px, py) for (px, py) in hole if (px, py - 1) not in hole], T[0])
    return rings


def debris(c: Canvas, rings: list, f: float, n: int, colours, count: int = 3, salt: int = 0) -> None:
    """Leaves and chips carried round the whirlwind (only where they pass in front)."""
    live = [r for r in rings if r]
    if not live:
        return
    for k in range(count):
        ring = live[int((0.25 + 0.6 * noise(k, 2, salt)) * (len(live) - 1))]
        a = (f / n) * math.tau + k * 2.3
        if math.sin(a) < 0.1:
            continue
        x, y = int(ring[0] + math.cos(a) * (ring[2] + 3)), int(ring[1] + 2 - 3 * math.sin(a))
        c.put([(x, y), (x + 1, y)], colours[k % len(colours)], INK)


def ground_puffs(c: Canvas, x: float, f: float, tones: list, edge, spread: float = 9.0, size: float = 2.6) -> None:
    """Dust or spray kicked up where a whirlwind touches the ground."""
    for i, side in enumerate((-1, 1, -1, 1)):
        ph = ((f + i * 2) % 4) / 4
        d = spread * (0.5 + ph * 0.8) + i
        r = size * (1.15 - ph * 0.7)
        if r > 1.0:
            c.solid(ball(x + side * d, GY - 1.5 - ph * 3, r), tones, edge, bands=(0.25, 0.6, 0.9), seam=False)


def paint_gust(c: Canvas, f: float, n: int, at: float = 0.0, lean: float = 0.0, squeeze: float = 1.0, eyes: str = 'open',
               shrink: float = 0.0, scatter: float = 0.0, lift: float = 0.0, streaks: float = 0.0) -> None:
    T, edge = GUST['tones'], GUST['edge']
    cx = GX + at
    if not shrink:
        ground_puffs(c, cx, f, T[1:], edge)
    rings = funnel(c, GUST, f, n, cx=cx, lean=lean, squeeze=squeeze, shrink=shrink, scatter=scatter, lift=lift)
    if not shrink:
        debris(c, rings, f, n, LEAF, salt=1)
    face = rings[4]
    if face and shrink < 0.25:
        fx, fy = face[0] - 4 - lean * 0.12, face[1] - 5 * squeeze
        shut = eyes == 'shut'
        glare(c, fx - 8, fy, 5, 5, 2, DARK_EYE, edge, shut, brow=1)
        glare(c, fx + 2, fy, 6, 6, -2, DARK_EYE, edge, shut, brow=1)
        if not shut:
            c.put([(fx - 7, fy + 3), (fx + 6, fy + 3)], DARK_EYE[2])
    if streaks > 0:
        # Speed lines as it whips forward.
        for i, (oy, ln) in enumerate(((-44, 16), (-33, 22), (-21, 14))):
            x0 = cx - lean * 0.9 - 16 - i * 3
            c.put(line((x0, GY + oy), (x0 - ln * streaks, GY + oy + 2)), T[4], T[1])


def gust_frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        paint_gust(c, f, n, lean=wave01(f, n, 0.2) * 1.5)
    elif state == 'attack':
        lean = (-5, -8, -10, 16, 22, 15, 6, 1)[f]
        paint_gust(c, f * 2, n, at=(2, 4, 5, -3, -5, -3, -1, 0)[f], lean=lean, squeeze=(0.94, 0.88, 0.84, 1.06, 1.08, 1.04, 1.0, 1.0)[f],
                   streaks=(0, 0, 0, 0.7, 1.0, 0.5, 0, 0)[f])
    elif state == 'hurt':
        paint_gust(c, f, n, at=(4, 6, 4, 1)[f], lean=(-6, -9, -5, -2)[f], squeeze=(0.8, 0.74, 0.85, 0.95)[f], scatter=(0.8, 1.0, 0.6, 0.2)[f], eyes='shut')
    else:
        k = f / (n - 1)
        paint_gust(c, f, n, at=4 - f * 0.5, lean=-6 + f, squeeze=0.8 + k * 0.5, scatter=1 + k * 2.5, shrink=max(0.0, (f - 1) / (n - 2)) ** 1.2, eyes='shut', lift=0.1 * k)
    c.outline()
    im = c.image()
    return flash(im, 0.5) if state == 'hurt' and f == 0 else im


TEMPEST_CAP = dict(
    tones=STORM['tones'], back=STORM['back'], edge=STORM['edge'],
    front=[(-25, 4, 10, 0.0), (-11, -2, 12.5, 0.3), (5, -4, 13.5, 0.6), (20, 0, 11.5, 0.9), (31, 6, 8, 0.2), (-34, 8, 7, 0.7),
           (-20, 10, 7, 0.5), (-5, 11, 8, 0.1), (10, 11, 8, 0.8), (23, 10, 7, 0.4)],
    behind=[(-15, -9, 9, 0.4), (0, -13, 10, 0.8), (16, -10, 9, 0.1)],
    base=15,
)


def paint_tempest(c: Canvas, f: float, n: int, at: float = 0.0, lean: float = 0.0, squeeze: float = 1.0, eyes: str = 'open',
                  mouth: str = 'scowl', shrink: float = 0.0, scatter: float = 0.0, lift: float = 0.0, strike: float = 0.0,
                  flicker: int = 0, glow: float = 0.0, cap: bool = True) -> None:
    """A waterspout under a thunderhead: the storm that will not let go."""
    T, edge = TEMPEST['tones'], TEMPEST['edge']
    cx = GX + 2 + at
    if not shrink:
        ground_puffs(c, cx, f, SPRAY, hexc('1f5a86'), spread=12, size=3.4)
    rings = funnel(c, TEMPEST, f, n, cx=cx, levels=8, bottom=GY - 4, spacing=7.4 , r0=4.6, grow=3.2, ry=5.8, sway=2.0,
                   lean=lean, squeeze=squeeze, shrink=shrink, scatter=scatter, lift=lift + 0.1)
    top = rings[-1]
    if not shrink:
        debris(c, rings, f, n, (SPRAY[2], SPRAY[1], SPRAY[3]), count=5, salt=4)
    face = rings[5]
    if face and shrink < 0.25:
        fx, fy = face[0] - 5 - lean * 0.1, face[1] - 5.5 * squeeze
        shut = eyes == 'shut'
        big = 1 if eyes == 'wide' else 0
        glare(c, fx - 10, fy - big, 6, 5 + big, 3, GLOW_EYE, edge, shut, pupil=None if big else INK)
        glare(c, fx + 3, fy - big, 7, 6 + big, -3, GLOW_EYE, edge, shut, pupil=None if big else INK)
        lower = rings[4]
        if lower:
            mx, my = int(lower[0] - 5 - lean * 0.08), int(lower[1] - 2)
            if mouth == 'roar':
                maw = poly([(mx - 6, my - 2), (mx + 6, my - 2), (mx + 4, my + 4), (mx - 4, my + 4)])
                c.put(maw, edge)
                c.put([(x, y) for (x, y) in maw if y >= my + 2 and mx - 3 <= x <= mx + 2], BOLT[1])
                c.put([(mx - 5 + k * 3, my - 2 + (k % 2)) for k in range(4)], T[4])
            else:
                pts = polyline([(mx - 6, my + 2), (mx - 3, my), (mx + 3, my), (mx + 6, my + 2)])
                c.put(pts + [(x, y + 1) for (x, y) in pts], edge)
    if cap and top:
        ccx, ccy = top[0] + 1, top[1] - 13 * squeeze
        cloud_body(c, TEMPEST_CAP, ccx, ccy, f, n, lift=lift, glow=glow, shrink=shrink * 0.9, spread=scatter * 3 if shrink else 0.0)
        if flicker and not shrink:
            x0 = ccx + (-24 if flicker == 1 else 22)
            bolt(c, zigzag((x0, ccy + 12), (x0 + (-6 if flicker == 1 else 5), ccy + 30), 3, 3.0, salt=flicker), w=1.3, taper=0.4)
        if strike > 0:
            end = (cx - 48, GY - 3)
            pts = zigzag((ccx - 22, ccy + 12), end, 6, 6.0, salt=8)
            bolt(c, pts, w=2.8 * strike + 0.6, taper=0.5)
            if strike > 0.7:
                bolt(c, zigzag(pts[3], (pts[3][0] - 14, pts[3][1] + 7), 3, 2.5, salt=6), w=1.3, taper=0.3)
            for i in range(5):
                a = math.pi * (1.05 + 0.9 * i / 4)
                d = 5 + 5 * strike + (i % 2) * 3
                spark(c, end[0] + math.cos(a) * d, end[1] + math.sin(a) * d * 0.7, big=i % 2 == 0)


def tempest_frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        fl = (0, 1, 0, 0, 0, 2, 0, 0)[f]
        paint_tempest(c, f, n, lean=wave01(f, n, 0.2) * 2.0, flicker=fl, glow=0.5 if fl else 0.0)
    elif state == 'attack':
        paint_tempest(
            c, f * 2, n, at=(2, 4, 5, -2, -3, -2, -1, 0)[f], lean=(-4, -7, -9, 9, 12, 8, 3, 1)[f],
            squeeze=(0.96, 0.92, 0.9, 1.03, 1.04, 1.02, 1.0, 1.0)[f], eyes='wide' if 1 <= f <= 4 else 'open',
            mouth='roar' if 2 <= f <= 5 else 'scowl', strike=(0, 0, 0, 1.0, 0.8, 0.35, 0, 0)[f],
            glow=(0.3, 0.6, 1, 1, 0.8, 0.4, 0, 0)[f], lift=(0, 0.03, 0.06, 0.18, 0.1, 0.03, 0, 0)[f],
        )
    elif state == 'hurt':
        paint_tempest(c, f, n, at=(4, 6, 4, 1)[f], lean=(-6, -9, -5, -2)[f], squeeze=(0.84, 0.78, 0.88, 0.96)[f], scatter=(0.8, 1.0, 0.6, 0.2)[f], eyes='shut', mouth='scowl')
    else:
        k = f / (n - 1)
        paint_tempest(c, f, n, at=4 - f * 0.5, lean=-6 + f, squeeze=0.85 + k * 0.35, scatter=1 + k * 2.5, shrink=max(0.0, (f - 1) / (n - 2)) ** 1.2, eyes='shut', lift=0.1 * k)
    c.outline()
    im = c.image()
    return flash(im, 0.5) if state == 'hurt' and f == 0 else im


# ══════════════════════════════════════════════════════════════════════════════════════════════
# Waves: the rising wave and the flood surge
# ══════════════════════════════════════════════════════════════════════════════════════════════

SEA = dict(
    tones=ramp('123c66', '1b6294', '2c90c4', '5ec2e4', 'b0ecf8'),
    edge=hexc('0a1c3a'), deep=ramp('0b2748', '103660'),
    foam=ramp('6fa9d2', 'bfe2f3', 'ffffff'), foam_edge=hexc('1b5a8c'),
    eye=ramp('9fd0ea', 'ffffff', 'ffffff'),
)
SURGE = dict(
    tones=ramp('0e2a56', '15487f', '1f72b0', '46a4d8', '9adcf2'),
    edge=hexc('06122c'), deep=ramp('081c3c', '0c2a52'),
    foam=ramp('6fa9d2', 'bfe2f3', 'ffffff'), foam_edge=hexc('164a80'),
    eye=ramp('ffd23a', 'fff6a0', 'ffffff'),
)


def foam(c: Canvas, pal: dict, x: float, y: float, r: float) -> None:
    if r >= 1.2:
        c.solid(ball(x, y, r), pal['foam'], pal['foam_edge'], bands=(0.22, 0.6), seam=False)


def droplets(c: Canvas, pal: dict, pts: list) -> None:
    for (x, y, big) in pts:
        x, y = int(x), int(y)
        if (x, y) in c.px:
            continue
        c.put([(x, y)], pal['foam'][2], pal['foam_edge'])
        if big:
            c.put([(x + 1, y), (x, y + 1), (x + 1, y + 1)], pal['foam'][1], pal['foam_edge'])


def paint_wave(c: Canvas, pal: dict, f: float, n: int, k: float = 1.0, cx: float = GX + 5, rise: float = 1.0, reach: float = 0.0,
               dip: float = 0.0, eyes: str = 'open', flat: float = 0.0, second: bool = False, splash: float = 0.0,
               lift: float = 0.0) -> None:
    """
    A wave that has reared up to break. `k` is its size, `rise` stretches it taller, `reach`
    throws the crest toward the hero and `dip` drops its tip; `flat` (0..1) lets it sink back
    into a puddle; `splash` (0..1) bursts spray where the crest lands.
    """
    T, edge = pal['tones'], pal['edge']
    g = GY
    live = 1 - flat
    h = rise * live  # height factor
    bob = math.sin(f / n * math.tau)

    # The water it stands in.
    pool_r = (31 + 9 * flat) * k
    pool = {p: v for p, v in ball(cx + 2 * k, g - 1.2, pool_r, 3.4).items() if p[1] <= g}
    c.solid(pool, T, edge, bands=(0.3, 0.7, 0.93, 2.0), seam=False)
    if live < 0.12:
        # Only ripples are left.
        for i in range(3):
            rr = pool_r * (0.35 + 0.25 * i)
            c.tint([(int(cx + 2 * k - rr + q), g - 2 - (i % 2)) for q in range(int(rr * 0.5))], T[3])
        return

    def P(x: float, y: float, r: float) -> tuple[float, float, float]:
        return (cx + x * k, g + y * k * h, r * k * (0.55 + 0.45 * live))

    # A second, smaller crest behind (the flood surge is a whole wall of water).
    if second:
        back = tube([P(24, -14, 11), P(20, -27, 9.5), P(13 - reach * 0.2 / k, -37, 7.5), P(5 - reach * 0.4 / k, -40 + dip * 0.2 / k, 5.4),
                     P(-1 - reach * 0.5 / k, -36 + dip * 0.4 / k, 3.4), P(-2 - reach * 0.5 / k, -30 + dip * 0.5 / k, 1.8)])
        c.smooth(T, c.solid(back, T[:4], edge, lift=lift - 0.06, seam=False))
        for i, (bx, by, br) in enumerate(((14, -45, 3.0), (7, -47, 3.4), (0, -44, 3.0), (-4, -38, 2.4))):
            foam(c, pal, cx + (bx - reach * 0.4 / k) * k, g + (by + dip * 0.3 / k) * k * h + bob * (i % 2), br * k * 0.8)

    # The body: a mound of water with the crest rising out of it and curling over.
    mound = {p: v for p, v in ball(cx + 7 * k, g - 3 * k, 27 * k, 21 * k * max(0.2, h)).items() if p[1] <= g - 1}
    rk, dk = reach / k, dip / k
    spine = [P(3, -17, 12.6), P(-4, -30, 11.2), P(-12 - rk * 0.3, -40, 8.8), P(-21 - rk * 0.7, -43 + dk * 0.3, 6.4),
             P(-28 - rk, -38.5 + dk * 0.7, 4.4), P(-30.5 - rk, -31 + dk, 2.6)]
    crest = tube(spine)
    body_surf = union(mound, crest)
    # The hollow under the curl, dark as a mouth.
    tipx, tipy = spine[-1][0], spine[-1][1]
    hollow = poly([(spine[3][0] + 1 * k, spine[3][1] + 4 * k), (spine[2][0] + 6 * k, spine[2][1] + 8 * k), (cx - 6 * k, g - 16 * k * h),
                   (cx - 16 * k, g - 14 * k * h), (tipx + 3 * k, tipy + 3 * k)])
    body = c.solid(body_surf, T, edge, lift=lift, seam=False)
    c.smooth(T, body)
    c.put([p_ for p_ in hollow if p_ in body], pal['deep'][0], edge)
    c.put([p_ for p_ in hollow if p_ in body and (p_[0] + 1, p_[1]) in hollow and (p_[0], p_[1] - 1) in hollow and (p_[0], p_[1] - 2) in hollow], pal['deep'][1], edge)

    # Water streaming up the back into the crest: bright dashes that climb frame by frame.
    for j, (x0, y0, x1, y1, x2, y2) in enumerate(((27, -7, 16, -17, 5, -24), (22, -3, 9, -11, -1, -15), (30, -13, 20, -23, 9, -31))):
        path = curve([(cx + x0 * k, g + y0 * k * h), (cx + x1 * k, g + y1 * k * h), (cx + x2 * k, g + y2 * k * h)], 10)
        for i, p_ in enumerate(path):
            if p_ in body and c.px.get(p_) in T[:4] and (i - int(f * 2) + j * 3) % 9 < 5:
                c.px[p_] = T[min(4, T.index(c.px[p_]) + 1)]
    # A glint along the top of the crest.
    for p_ in curve([(spine[1][0] - 3 * k, spine[1][1] - 6 * k), (spine[2][0] - 1 * k, spine[2][1] - 5 * k), (spine[3][0], spine[3][1] - 3.5 * k)], 8):
        if p_ in body and c.px.get(p_) in T[2:4]:
            c.px[p_] = T[4]

    # Face on the front of the crest.
    if live > 0.5:
        ex, ey = spine[1][0] - 7 * k, spine[1][1] - 3 * k + (1 - live) * 6
        s = 1 if k > 1.3 else 0
        shut = eyes == 'shut'
        pupil = None if eyes == 'wide' else INK
        glare(c, ex - 5 - s, ey, 5 + s, 5 + s, 2, pal['eye'], edge, shut, pupil=pupil, brow=1 + s)
        glare(c, ex + 3 + s, ey - 1, 6 + s, 6 + s, -2, pal['eye'], edge, shut, pupil=pupil, brow=1 + s)

    # Foam: along the crest, dripping from its tip, and churning round the foot.
    for i, t in enumerate((1, 2, 3, 4)):
        sx_, sy_, sr = spine[t]
        ox, oy = ((-2, -9), (-1, -8.5), (1, -6.5), (-1, -4.5))[i]
        foam(c, pal, sx_ + ox * k * 0.9, sy_ + oy * k * 0.92 + bob * (i % 2) * 0.8, (3.9 - i * 0.35) * k ** 0.8 * (0.6 + 0.4 * live))
    foam(c, pal, tipx - 0.5 * k, tipy + 1.5 * k, 3.1 * k ** 0.8)
    foam(c, pal, tipx + 1.5 * k, tipy + 5 * k + bob, 2.0 * k ** 0.8)
    drip = (f * 1.7) % 6
    droplets(c, pal, [(tipx - 1 * k, tipy + (8 + drip) * k, False), (tipx + 3 * k, tipy + (10 + (drip + 3) % 6) * k, k > 1.3)])
    churn = (f % 4) / 4
    for i, (bx, br) in enumerate(((-22, 3.6), (-14, 2.8), (33, 3.2), (26, 2.4), (-29, 2.2))):
        foam(c, pal, cx + bx * k, g - 1.6 - br * 0.3 + math.sin((f / n + i * 0.3) * math.tau) * 0.8, br * k ** 0.6 * (0.8 + 0.3 * math.sin((churn + i * 0.37) * math.tau)))
    if splash > 0:
        sx0 = tipx - 2
        for i in range(6):
            a = math.pi * (1.0 + i / 5)
            d = (6 + 12 * splash) * k ** 0.7
            foam(c, pal, sx0 + math.cos(a) * d * 1.1, g - 3 + math.sin(a) * d * 0.9, (3.4 - splash * 1.6) * k ** 0.7 * (0.8 + 0.4 * noise(i, 2, 5)))
        droplets(c, pal, [(sx0 + math.cos(math.pi * (1.1 + i * 0.2)) * (12 + 14 * splash) * k ** 0.7,
                           g - 4 + math.sin(math.pi * (1.1 + i * 0.2)) * (12 + 16 * splash) * k ** 0.7, i % 2 == 0) for i in range(5)])


def wave_frames(pal: dict, k: float, cx: float, second: bool, reach_k: float):
    def frame(state: str, f: int) -> Image.Image:
        c = Canvas()
        n = FRAMES[state]
        kw = dict(k=k, cx=cx, second=second)
        if state == 'idle':
            paint_wave(c, pal, f, n, rise=1 + wave01(f, n) * 0.035, reach=wave01(f, n, 0.3) * 1.5, dip=wave01(f, n, 0.55) * 1.5, **kw)
        elif state == 'attack':
            rise = (1.06, 1.14, 1.2, 1.02, 0.9, 0.9, 0.96, 1.0)[f]
            reach = (-3, -6, -8, 10, 15, 12, 5, 1)[f] * reach_k
            dip = (-2, -4, -5, 9, 19, 17, 6, 1)[f] * reach_k
            paint_wave(c, pal, f, n, rise=rise, reach=reach, dip=dip, eyes='wide' if 2 <= f <= 4 else 'open',
                       splash=(0, 0, 0, 0, 0.5, 1.0, 0, 0)[f], **kw)
        elif state == 'hurt':
            paint_wave(c, pal, f, n, rise=(0.84, 0.78, 0.86, 0.95)[f], reach=(-6, -8, -5, -2)[f], dip=(3, 5, 3, 1)[f], eyes='shut', **kw)
            droplets(c, pal, [(cx + (10 + i * 9) * k, GY - (34 + (i % 2) * 8 + f * 3) * k, i % 2 == 0) for i in range(3)] if f < 3 else [])
        else:  # death: it loses its shape and falls back into the water
            flat = (0.1, 0.3, 0.55, 0.78, 0.92, 1.0, 1.0, 1.0)[f]
            paint_wave(c, pal, f, n, rise=1 - flat * 0.3, reach=-4 - f, dip=f * 2.5, eyes='shut', flat=flat if f < 7 else 1.0, **kw)
            if 2 <= f <= 6:
                t = (f - 2) / 4
                droplets(c, pal, [(cx + (i - 3) * 9 * k * (0.6 + t), GY - (6 + 26 * math.sin(math.pi * min(1.0, t * 0.9 + 0.1)) * (0.6 + 0.4 * noise(i, 1, 2))) * k, i % 2 == 0) for i in range(7)])
            if f == 7:
                c.px.clear()
                c.edge.clear()
                for i in range(2):
                    c.put([(int(cx - 10 * k + i * 12 * k + q), GY - 1 - i) for q in range(int(7 * k))], pal['tones'][3])
        c.outline()
        im = c.image()
        return flash(im, 0.5) if state == 'hurt' and f == 0 else im

    return frame


# ══════════════════════════════════════════════════════════════════════════════════════════════
# The grabsack: a greedy coin pouch with grabby little hands and coin teeth
# ══════════════════════════════════════════════════════════════════════════════════════════════

SACK = ramp('5a3418', '8c5426', 'b87a3a', 'dca35a', 'f4cc84')
SACK_EDGE = hexc('26120a')
PATCH = ramp('3a4a5c', '4f6478', '6a8296', '8aa2b4')
HAND = ramp('3d1f10', '62351a', '8a5228', 'b0743c')
GOLD = ramp('7a4a0c', 'b8801a', 'e8b42c', 'ffe070', 'fffbd8')
GOLD_EDGE = hexc('4a2a06')


def coin(c: Canvas, x: float, y: float, turn: float = 0.0, r: float = 3.4) -> None:
    """An upright coin; `turn` 0..1 spins it edge-on (0 = face on)."""
    w = max(0.9, r * abs(math.cos(turn * math.pi)))
    c.solid(ball(x, y, w, r), GOLD, GOLD_EDGE, bands=(0.15, 0.4, 0.7, 0.92), seam=False)
    if w > 2.2:
        c.put([(int(x), int(y) - 1), (int(x), int(y)), (int(x), int(y) + 1)], GOLD[1])


def grab_hand(c: Canvas, hx: float, hy: float, ang: float, grip: float, wiggle: float = 0.0) -> None:
    """A small mitten hand at (hx, hy) reaching along `ang` (radians); `grip` 0 open .. 1 closed fist."""
    ln = 5.0 * (1 - grip) + 1.6
    spread = 0.55 * (1 - grip) + 0.15
    for i, d in enumerate((-1, 0, 1)):
        a = ang + d * spread + wiggle * (0.25 if i != 1 else -0.25)
        tx, ty = hx + math.cos(a) * (3 + ln), hy + math.sin(a) * (3 + ln)
        mx, my = hx + math.cos(a) * 2.5, hy + math.sin(a) * 2.5
        c.solid(tube([(mx, my, 1.7), (tx, ty, 1.3)], smooth=0), HAND, SACK_EDGE, seam=False)
    c.solid(ball(hx, hy, 3.8, 3.4), HAND, SACK_EDGE, seam=False)


def paint_grabsack(
    c: Canvas,
    dx: float = 0.0,
    bob: float = 0.0,
    squash: float = 0.0,
    deflate: float = 1.0,
    look: float = 0.0,
    eye: str = 'open',
    mouth: float = 0.0,
    reach: tuple[float, float] = (0.0, 0.0),
    grip: float = 0.0,
    wiggle: float = 0.0,
    jingle: float = 0.0,
    coins: int = 3,
    lean: float = 0.0,
    holding: bool = False,
) -> None:
    """
    `dx`/`bob` move the pouch (bob < 0 is up, off the ground), `squash` flattens it, `deflate` shrinks it (death), `look` darts the
    pupils (-1 toward the hero), `mouth` opens the grin 0..1, `reach` pushes the front hand out from
    its rest spot, `grip` closes it, `jingle` jiggles the coins at the top, `lean` tips the top,
    `holding` puts a snatched coin in the front fist.
    """
    rx = 17.0 * (1 + squash * 0.12) * (0.55 + 0.45 * deflate)
    ry = 16.0 * (1 - squash * 0.16) * deflate
    bx = 66 + dx
    by = GY - 1 - ry * 1.02 + bob  # no feet: the pouch sits on its bottom and hops
    top = by - ry * 0.92
    tx = bx + lean

    arms = deflate > 0.7
    # Back hand (the right one), held up and rubbing its fingers.
    sx, sy = bx + rx * 0.8, by + 2
    hx2, hy2 = bx + rx + 5, by - 3 + wiggle * 1.2
    if arms:
        c.solid(tube([(sx, sy, 2.8), (hx2 - 1, hy2 + 2, 2.2)], smooth=0), HAND, SACK_EDGE)
        grab_hand(c, hx2, hy2, -1.2, 0.35, wiggle)

    # Front hand (the left one), the grabby one.
    sx, sy = bx - rx * 0.8, by + 2
    hx, hy = bx - rx - 6 + reach[0], by + 4 + reach[1]
    mx, my = lerp(sx, hx, 0.5), lerp(sy, hy, 0.5) + 2
    if arms:
        c.solid(tube([(sx, sy, 2.8), (mx, my, 2.4), (hx + 1, hy, 2.2)], smooth=4), HAND, SACK_EDGE)
        ang = math.atan2(hy - my, hx - mx)
        if holding:
            coin(c, hx - 3, hy - 3, turn=0.1)
        grab_hand(c, hx, hy, ang, grip, wiggle)

    # The pouch: rounder and wider at the bottom.
    body = union(ball(bx, by, rx, ry), ball(bx, by + ry * 0.3, rx * 1.07, ry * 0.72))
    body_px = c.solid(body, SACK, SACK_EDGE)
    # A sewn-on patch with stitches.
    if deflate > 0.6:
        px0, py0 = int(bx + rx * 0.32), int(by + ry * 0.05)
        patch = [p for p in block(px0, py0, 7, 7) if p in body_px and p not in ((px0, py0), (px0 + 6, py0), (px0, py0 + 6), (px0 + 6, py0 + 6))]
        c.put(patch, PATCH[2])
        c.put([p for p in patch if p[1] == py0 + 6 or p[0] == px0 + 6], PATCH[1])
        c.put([p for p in patch if p[1] == py0 or p[0] == px0], PATCH[3])
        stitches = [(px0 - 1, py0 + k) for k in (1, 3, 5)] + [(px0 + k, py0 - 1) for k in (1, 3, 5)] + [(px0 + 7, py0 + k) for k in (1, 3, 5)] + [(px0 + k, py0 + 7) for k in (1, 3, 5)]
        c.put(stitches, SACK[0], only=body_px)

    # The gathered neck (a frilly ruff) and the gold drawstring.
    ruff = union(ball(tx, top - 2, 9.5 * (0.6 + 0.4 * deflate), 4.6), *(ball(tx + ox, top - 5.5, 2.4, 2.8) for ox in (-6.5, -2.2, 2.2, 6.5)))
    c.solid(ruff, SACK, SACK_EDGE, lift=0.08)
    # Coins heaped in the open top.
    if deflate > 0.6:
        for i, (ox, oy) in enumerate(((-5, -8), (4.5, -8.5), (-0.3, -11))[:coins]):
            j = jingle * (1.4 if i % 2 else -1.2)
            coin(c, tx + ox, top + oy + j, turn=(jingle * 0.3 + i * 0.27) % 1, r=3.8)
        c.solid(tube([(tx - 7.5, top - 5, 1.8), (tx + 7.5, top - 5, 1.8)], smooth=0), SACK, SACK_EDGE, lift=0.1)  # the lip in front
    c.solid(tube([(lerp(bx, tx, 0.6) - 8, top + 1.5, 1.7), (lerp(bx, tx, 0.6) + 8, top + 1.5, 1.7)], smooth=0), GOLD, GOLD_EDGE, seam=False)
    kx = lerp(bx, tx, 0.6) + 8
    c.solid(tube([(kx, top + 2, 1.3), (kx + 2.5, top + 6 + wiggle * 0.5, 1.2), (kx + 2, top + 10, 1.0)]), GOLD, GOLD_EDGE, seam=False)
    c.solid(ball(kx + 2, top + 10.5, 1.8), GOLD, GOLD_EDGE, seam=False)
    c.solid(ball(kx, top + 1.5, 2.2), GOLD, GOLD_EDGE, seam=False)

    if deflate < 0.6:
        # A flat, empty pouch: just a sad face line.
        ey = int(by - 1)
        for ex in (bx - 9, bx - 2):
            c.put([(int(ex), ey), (int(ex) + 1, ey + 1), (int(ex) + 2, ey)], SACK_EDGE)
        return

    # Eyes: greedy yellow, pupils darting.
    ey = by - ry * 0.42
    shut = eye == 'shut'
    pup = None
    glare(c, bx - 14, ey, 6, 5, 2, GLOW_EYE, SACK_EDGE, shut=shut, pupil=pup)
    glare(c, bx - 4, ey, 6, 5, -2, GLOW_EYE, SACK_EDGE, shut=shut, pupil=pup)
    if not shut:
        o = int(round(look * 1.5))
        for ex in (bx - 14, bx - 4):
            px_ = int(ex) + 2 + o
            c.put([(px_, int(ey) + 2), (px_ + 1, int(ey) + 2), (px_, int(ey) + 3), (px_ + 1, int(ey) + 3)], INK)

    # A wide grin full of coin teeth.
    my0 = by + ry * 0.18
    gape = 2 + mouth * 4
    left, right = bx - 16, bx + 1
    lip = [(left, my0 - 1), (lerp(left, right, 0.5), my0 + 1), (right, my0 - 2)]
    low = [(right, my0 - 1), (lerp(left, right, 0.55), my0 + gape + 1), (left, my0)]
    mouth_px = poly(lip + low)
    c.put(mouth_px, MOUTH[0], SACK_EDGE)
    c.put([p for p in mouth_px if p[1] >= my0 + gape * 0.5 + 1], MOUTH[1])
    for i, tx_ in enumerate(range(int(left) + 2, int(right) - 1, 4)):
        ty = int(my0 + (0 if i in (1, 2) else -1))
        c.put(block(tx_, ty, 3, 2), GOLD[3] if i % 2 else GOLD[2])
        c.put([(tx_ + 2, ty + 1)], GOLD[1])
    c.put(polyline(lip), SACK_EDGE)


def flying_coins(c: Canvas, k: float, n: int = 7, cx: float = 66, cy: float = GY - 30, salt: int = 0) -> None:
    """Coins bursting out and bouncing down to the ground (k = 0..1)."""
    for i in range(n):
        vx = (noise(i, 1, salt) - 0.5) * 46
        up = 14 + noise(i, 2, salt) * 16
        t = k * 1.4
        x = cx + vx * t
        y = min(GY - 3, cy - up * t + 34 * t * t)
        coin(c, x, y, turn=(k * 3 + i * 0.3) % 1, r=3.0)


def ground_dust(c: Canvas, cx: float, spread: float) -> None:
    """Two little dust puffs kicked up either side of a landing."""
    for sx in (-1, 1):
        for i, (d, r) in enumerate(((0.75, 2.6), (1.0, 1.8))):
            c.solid(ball(cx + sx * spread * d, GY - 2 - i, r), SMOKE, SMOKE_EDGE, bands=(0.2, 0.5, 0.86), seam=False)


def grabsack_frame(state: str, f: int) -> Image.Image:
    return _grabsack_frame(state, f)


def _grabsack_frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        # One hop per loop: crouch, spring up, hang, drop, land with a squash.
        bob, sq, jg, rch = (
            (0, 0.45, 0.0, (2, 3)),
            (-3, -0.25, 0.6, (0, -2)),
            (-8, -0.15, 1.0, (-1, -5)),
            (-11, 0.0, 0.5, (-1, -6)),
            (-10, 0.0, -0.3, (-1, -5)),
            (-5, -0.2, -0.8, (0, -3)),
            (0, 0.55, 1.0, (2, 4)),
            (0, 0.15, 0.3, (1, 1)),
        )[f]
        paint_grabsack(c, bob=bob, squash=sq, jingle=jg, reach=rch, look=(-1, -1, -1, 0, 1, 1, 0, -1)[f], wiggle=wave01(f * 2, n), mouth=0.15)
        if f == 6:
            ground_dust(c, 66, 24)
    elif state == 'attack':
        # Crouch and pull the hand back, lunge and snatch, then hug it close.
        dx, sq, rch, grip, mo = (
            (2, 0.3, (6, -2), 0.0, 0.3),
            (4, 0.5, (9, -4), 0.0, 0.5),
            (-4, -0.2, (-14, -6), 0.0, 0.9),
            (-9, -0.1, (-24, -8), 0.2, 1.0),
            (-10, 0.0, (-26, -8), 1.0, 1.0),
            (-6, 0.2, (-14, -4), 1.0, 0.6),
            (-2, 0.2, (-4, -1), 1.0, 0.4),
            (0, 0.0, (0, 0), 0.4, 0.2),
        )[f]
        bob = (0, 0, -6, -8, -5, 0, 0, 0)[f]
        paint_grabsack(c, dx=dx, bob=bob, squash=sq, reach=rch, grip=grip, mouth=mo, look=-1, holding=f in (4, 5, 6), jingle=(0, 1, -1, 1, -1, 1, 0, 0)[f], lean=-dx * 0.2)
        if f == 4:
            for sx, sy in ((30, GY - 22), (26, GY - 14), (34, GY - 10)):
                spark(c, sx, sy, big=True)
    elif state == 'hurt':
        paint_grabsack(c, dx=(5, 7, 4, 1)[f], bob=(-4, -3, 0, 0)[f], squash=(0.6, 0.8, 0.4, 0.1)[f], eye='shut', mouth=(0.8, 0.6, 0.3, 0.1)[f], reach=(6, -6), grip=0, jingle=(1, -1, 1, 0)[f], lean=(3, 4, 2, 1)[f])
        if f < 3:
            flying_coins(c, 0.15 + f * 0.18, n=2, salt=4)
    else:  # death
        if f < 5:
            d = (1.0, 0.85, 0.62, 0.45, 0.35)[f]
            paint_grabsack(c, dx=4, squash=0.5, deflate=d, eye='shut', mouth=0.8, reach=(4, 4), grip=0, lean=4)
        if f < 6:
            flying_coins(c, min(1.0, f / 3.5), salt=7)
        c.outline()
        if f >= 3:
            poof(c, 66, GY - 12, (f - 3) / 4.5, 1.15, salt=3)
            c.outline()
        return c.image()
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


# ══════════════════════════════════════════════════════════════════════════════════════════════
# The pecking crow (the hungry birds of the baker's dream) and the empty basket (the famine)
# Their guides in art/foe-guides/ are later redraws of these frames (see art/README.md).
# ══════════════════════════════════════════════════════════════════════════════════════════════

CROW = dict(
    body=ramp('24223a', '2f2d46', '3c3a52', '5b5874', '7a7796'),
    wing=ramp('1a1930', '24223a', '2f2d46', '3c3a52', '52506c'),
    far=ramp('121124', '1a1930', '24223a', '2f2d46', '3c3a52'),
    beak=ramp('8a5a1a', 'b87a26', 'e0a23a', 'f6cc74'),
    eye=ramp('c8b870', 'f2e6a0', 'fffbe0'),
    pupil=hexc('1a1020'),
    edge=hexc('120e1c'),
)
CROW_PIVOT = (70.0, 70.0)


def paint_crow(
    c: Canvas,
    dx: float = 0.0,
    dy: float = 0.0,
    pitch: float = 0.0,
    sx: float = 1.0,
    sy: float = 1.0,
    flap: float = -0.4,
    lag: float = 0.25,
    gape: float = 0.0,
    eye: str = 'open',
    tail: float = 0.0,
    talons: float = 0.0,
    ruffle: float = 0.0,
) -> tuple[float, float]:
    """
    A ragged crow gliding toward the hero (facing left), drawn in its own frame and then moved:
    `dx`/`dy` shift it, `pitch` tips it nose-down (negative: nose-up), `sx`/`sy` squash and stretch
    it around the body. `flap` is the near wing's angle (radians from pointing straight back:
    -1.3 up, 0.5 down) and the far wing trails it by `lag`. `gape` opens the beak (0..1), `talons`
    swings the feet forward (0 tucked, 1 grabbing), `ruffle` fluffs the feathers. Returns where
    the beak tip ends up.
    """
    px, py = CROW_PIVOT
    th = -pitch
    cs, sn = math.cos(th), math.sin(th)
    k = math.sqrt(sx * sy)

    def T(x: float, y: float) -> tuple[float, float]:
        x0, y0 = (x - px) * sx, (y - py) * sy
        return (px + dx + x0 * cs - y0 * sn, py + dy + x0 * sn + y0 * cs)

    def tb(pts):  # a tube in the crow's own frame
        out = []
        for x, y, r in pts:
            X, Y = T(x, y)
            out.append((X, Y, r * k))
        return tube(out)

    edge = CROW['edge']

    def feather(root, ang, ln, r0, r1, tones, salt):
        ln *= 0.9 + 0.2 * noise(salt, 3, 11) + ruffle * 0.15 * noise(salt, 4, 11)
        a = ang + ruffle * 0.25 * (noise(salt, 5, 11) - 0.5)
        tip = (root[0] + math.cos(a) * ln, root[1] + math.sin(a) * ln)
        mid = (root[0] + math.cos(a) * ln * 0.55, root[1] + math.sin(a) * ln * 0.55)
        c.solid(tb([(*root, r0), (*mid, (r0 + r1) / 2 + 0.3), (*tip, r1)]), tones, edge, seam=True)

    def wing(root, phi, tones, scale, salt):
        # Secondaries along the arm, then the long primaries from the wrist, then the arm itself.
        wrist = (root[0] + math.cos(phi) * 13 * scale, root[1] + math.sin(phi) * 13 * scale)
        for i, t in enumerate((0.15, 0.4, 0.65, 0.9)):
            base = (lerp(root[0], wrist[0], t), lerp(root[1], wrist[1], t))
            feather(base, phi + 1.45 - t * 0.25, (11 + 2 * t) * scale, 2.8, 0.9, tones, salt + i)
        for i, (off, ln) in enumerate(((1.05, 14), (0.78, 17), (0.5, 19), (0.24, 20), (0.0, 18))):
            feather(wrist, phi + off, ln * scale, 2.6, 0.6, tones, salt + 10 + i)
        c.solid(tb([(*root, 4.2), (*wrist, 3.0)]), tones, edge, lift=0.06, seam=True)

    # Behind the body: the far wing and the tail.
    wing((73, 61), flap + lag, CROW['far'], 0.9, 40)
    for i, ang in enumerate((0.02, 0.2, 0.38, 0.55)):
        feather((84, 74), ang + tail * 0.15, (17, 20, 19, 15)[i], 3.4, 1.1, CROW['wing'], 60 + i)

    # Feet: tucked back while gliding, swung forward to grab.
    for j, ox in enumerate((0, 5)):
        hip = (68 + ox, 79)
        foot = (lerp(76 + ox, 60 + ox, talons), lerp(85, 88, talons))
        c.solid(tb([(*hip, 1.6), (*foot, 1.2)]), CROW['beak'][:2], edge, seam=False)
        for t in (-0.5, 0.0, 0.6):
            a = (math.pi if talons > 0.5 else 0.0) + t + (0.6 if talons > 0.5 else -0.4)
            toe = (foot[0] + math.cos(a) * 3.2, foot[1] + math.sin(a) * 2.4 + 1)
            c.solid(tb([(*foot, 1.0), (*toe, 0.6)]), CROW['beak'][:2], edge, seam=False)

    # Ragged belly feathers and head tufts (behind body and head, so only their points show).
    for i, (x0, y0, x1, y1) in enumerate(((65, 78, 62, 86), (73, 80, 72, 88), (81, 78, 83, 85), (46, 66, 43, 73), (51, 68, 50, 75))):
        c.solid(tb([(x0, y0, 2.6), (x1 + ruffle * 2 * noise(i, 1, 2), y1 + ruffle * 2, 0.6)]), CROW['body'], edge, seam=False)
    for i, (x0, y0, x1, y1) in enumerate(((47, 52, 47, 46), (51, 51, 56, 46), (55, 54, 61, 50))):
        c.solid(tb([(x0, y0, 2.4), (x1 + ruffle * 2, y1 - ruffle * 2, 0.5)]), CROW['body'], edge, seam=False)

    # Body (a stretched tube, belly paler) and head.
    def belly(x: int, y: int, tone: int, s: float, u: float):
        if u > 0.38:
            return CROW['body'][min(4, tone + 1)]
        return None

    c.solid(tb([(55, 66, 9.5), (70, 70, 12.5), (86, 75, 7.5)]), CROW['body'], edge, pick=belly)
    hx, hy = T(48, 60)
    c.solid(ball(hx, hy, 10.5 * k, 10 * k), CROW['body'], edge, seam=False, lift=0.04)

    # Beak: the upper mandible tips up as it gapes, the lower drops; dark mouth between.
    hinge = (41.0, 63.5)

    def turn(pts, a):
        ca, sa = math.cos(a), math.sin(a)
        return [T(hinge[0] + (x - hinge[0]) * ca - (y - hinge[1]) * sa, hinge[1] + (x - hinge[0]) * sa + (y - hinge[1]) * ca) for x, y in pts]

    upper = turn([(42, 56.5), (31, 58.5), (19, 63.5), (31, 63.5), (42, 64)], gape * 0.28)
    lower = turn([(42, 63.5), (30, 64), (23, 64.5), (31, 67.5), (42, 69)], -gape * 0.5)
    if gape > 0.05:
        maw = poly(turn([(42, 63)], gape * 0.28) + turn([(25, 63.5)], gape * 0.28) + turn([(26, 64.5)], -gape * 0.5) + turn([(42, 66)], -gape * 0.5))
        c.put(maw, MOUTH[0], edge)
        c.put([p for p in maw if p[0] > min(q[0] for q in maw) + 6], MOUTH[1])
    for shape, tones in ((lower, (CROW['beak'][0], CROW['beak'][1])), (upper, (CROW['beak'][1], CROW['beak'][2]))):
        pix = poly(shape)
        c.put(pix, tones[1], edge)
        if pix:
            top = {}
            bot = {}
            for (x, y) in pix:
                top[x] = min(top.get(x, y), y)
                bot[x] = max(bot.get(x, y), y)
            c.put([(x, y) for (x, y) in pix if y == bot[x]], tones[0])
            if tones[1] == CROW['beak'][2]:
                c.put([(x, y) for (x, y) in pix if y == top[x] and x % 3], CROW['beak'][3])
    tip = upper[2]

    # The eye: a pale glare under a heavy brow, pupil toward the hero.
    ex, ey = T(43, 54)
    if eye == 'shut':
        glare(c, ex - 1, ey, 8, 5, -2, CROW['eye'], edge, shut=True)
    else:
        wide = eye == 'wide'
        glare(c, ex - 2, ey - (1 if wide else 0), 9 if wide else 8, 7 if wide else 6, -1 if wide else -2, CROW['eye'], edge, pupil=CROW['pupil'], brow=1 if wide else 2)

    # The near wing, over the body.
    wing((65, 63), flap, CROW['wing'], 1.0, 20)
    return tip


def loose_feathers(c: Canvas, cx: float, cy: float, k: float, n: int = 5, salt: int = 0) -> None:
    """Feathers drifting up and away, swaying (k = 0..1)."""
    for i in range(n):
        a = i / n * math.tau + salt
        d = 6 + 22 * k * (0.7 + 0.6 * noise(i, 2, salt))
        x = cx + math.cos(a) * d * 1.3 + math.sin(k * 6 + i) * 3
        y = cy + math.sin(a) * d * 0.6 - 10 * k + 12 * k * k
        ang = 0.6 * math.sin(k * 5 + i * 1.7)
        ln = 4.5
        x1, y1 = x + math.cos(ang) * ln, y + math.sin(ang) * ln
        c.solid(tube([(x, y, 1.4), (x1, y1, 0.5)], smooth=0), CROW['wing'][1:], CROW['edge'], seam=False)


def crow_frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        a = math.cos(f / n * math.tau)  # wings up at frame 0, down at frame 4
        paint_crow(c, dy=2.5 * a, flap=-0.2 - 1.25 * a, lag=0.3 + 0.15 * a, pitch=0.03 * a, tail=wave01(f, n, 0.25),
                   sx=1 + 0.03 * a, sy=1 - 0.03 * a, gape=0.25 if f in (5, 6) else 0.0)
    elif state == 'attack':
        # Rear back and up with a caw, wings high; then dive beak-first and peck; flap back.
        dx, dy, pitch, flap, gape, eye, tal, sx, sy = (
            (4, -3, -0.15, -1.05, 0.25, 'open', 0.0, 1.0, 1.0),
            (8, -7, -0.3, -1.4, 0.75, 'wide', 0.0, 0.95, 1.05),
            (9, -8, -0.36, -1.5, 1.0, 'wide', 0.0, 0.92, 1.09),
            (0, 3, 0.26, 0.2, 0.35, 'wide', 0.5, 1.1, 0.91),
            (-8, 10, 0.36, 0.32, 0.0, 'wide', 1.0, 1.13, 0.89),
            (-5, 6, 0.16, -0.95, 0.35, 'open', 0.6, 1.0, 1.0),
            (-1, 3, 0.04, -0.3, 0.1, 'open', 0.2, 1.0, 1.0),
            (0, 2, 0.02, -1.0, 0.0, 'open', 0.0, 1.0, 1.0),
        )[f]
        tip = paint_crow(c, dx=dx, dy=dy, pitch=pitch, flap=flap, gape=gape, eye=eye, talons=tal, sx=sx, sy=sy, lag=0.3,
                         tail=(-0.5, -0.8, -1, 0.8, 1, 0.4, 0, 0)[f], ruffle=0.6 if f in (2, 4) else 0.0)
        if f == 4:
            spark(c, tip[0] - 1, tip[1] + 1, big=True)
    elif state == 'hurt':
        dx, dy, pitch, flap, gape = ((6, -4, -0.35, -1.55, 0.8), (9, -5, -0.4, -1.65, 0.6), (5, -2, -0.2, -1.05, 0.3), (2, 0, -0.05, -0.6, 0.1))[f]
        paint_crow(c, dx=dx, dy=dy, pitch=pitch, flap=flap, gape=gape, eye='shut', ruffle=(1.0, 0.8, 0.4, 0.1)[f], tail=-1, sx=(0.92, 0.94, 0.98, 1)[f], sy=(1.06, 1.05, 1.02, 1)[f])
        if f < 3:
            loose_feathers(c, 80, 60, 0.2 + 0.25 * f, n=3, salt=2)
    else:  # death: knocked head over tail, it falls onto its back, then a puff of smoke and feathers
        if f < 6:
            dx, dy, pitch, flap = ((6, -4, -0.4, -1.6), (8, 6, -1.0, -1.9), (8, 18, -1.9, -1.2), (2, 31, -2.9, 0.2), (-2, 36, -3.14, 0.7), (-2, 37, -3.14, 0.8))[f]
            sq = (1, 1, 1, 1, 1.08, 1.12)[f]
            paint_crow(c, dx=dx, dy=dy, pitch=pitch, flap=flap, gape=0.6 if f < 3 else 0.2, eye='shut', ruffle=1.0, tail=-1,
                       talons=0.0 if f < 3 else 0.6, sx=sq, sy=2 - sq)
        c.outline()
        if f >= 1:
            loose_feathers(c, 76, 70 + 8 * min(f, 4), min(1.0, f / 7), n=6, salt=5)
        if f >= 5:
            poof(c, 68, GY - 14, (f - 5) / 2.6, 1.2, salt=2)
        c.outline()
        return c.image()
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


BASKET = dict(
    body=ramp('6e4a26', '8a5f30', 'b88a4e', 'cfa266', 'e4bf85'),
    rim=ramp('5a3a1c', '6e4a26', '8a5f30', 'a87a44', 'c49a5e'),
    lid=ramp('8a5f30', 'a87a44', 'c99b5c', 'dcb478', 'efd29a'),
    mouth=ramp('2a1810', '4a2a1a'),
    hollow=ramp('2c1a12', '4c2c1c'),  # inside the open top (not the face's mouth colours)
    teeth=ramp('c8bc9c', 'e6dcc0'),
    fang=ramp('b8a888', 'd6c8a6'),  # the lid's teeth, kept apart from the face colours
    eye=ramp('d8ccb0', 'f4ecd6', 'fffaf0'),
    pupil=hexc('24160c'),
    edge=hexc('24160c'),
)


def weave(tones: list, top: float, cx: float, hw: float):
    """Basket weave on a barrel: rows of 4px, over-under stakes that curve round the body."""
    def pick(x: int, y: int, tone: int, s: float, u: float):
        r = int((y - top) // 4)
        if (y - top) % 4 >= 3:
            return tones[max(0, tone - 1)]
        uu = max(-0.999, min(0.999, (x + 0.5 - cx) / hw))
        st = int((math.asin(uu) / math.pi + 0.5) * 12)
        uu2 = max(-0.999, min(0.999, (x - 0.5 - cx) / hw))
        st2 = int((math.asin(uu2) / math.pi + 0.5) * 12)
        if st != st2:
            return tones[max(0, tone - 1)]
        if (st + r) % 2:
            return tones[max(0, tone - 1)] if tone >= 2 else None
        return None
    return pick


def barrel(cx: float, top: float, bottom: float, hw_top: float, hw_bot: float, tilt: float = 0.0) -> dict:
    """A basket body: a slightly tapered cylinder seen from the side, rounded at the bottom.
    `tilt` shears it (positive leans the top toward the hero)."""
    out = {}
    hgt = max(1.0, bottom - top)
    for y in range(int(top), int(bottom) + 1):
        t = (y - top) / hgt
        hw = lerp(hw_top, hw_bot, t)
        lo = bottom - y
        if lo < 4:
            hw -= (4 - lo) ** 1.6 * 0.55
        sh = -(bottom - y) * tilt
        for x in range(int(cx - hw + sh) - 1, int(cx + hw + sh) + 2):
            u = (x + 0.5 - cx - sh) / hw
            if abs(u) > 1:
                continue
            nz = math.sqrt(1 - u * u)
            ny = -0.2 + 0.45 * t
            out[(x, y)] = (hw * nz, u * 0.95, ny, nz, 0.0, 0.0)
    return out


def basket_eye(c: Canvas, x: float, y: float, rx: float, ry: float, side: int, mode: str, look: float = -1.0) -> None:
    """A big grumpy eye. `side` -1 is the eye nearer the hero; its brow drops toward the middle."""
    e = BASKET['edge']
    if mode == 'shut':
        mid = int(y)
        pts = polyline([(x - rx, mid), (x, mid - 2), (x + rx, mid)])
        c.put(pts + [(p[0], p[1] + 1) for p in pts], e)
        bx0, bx1 = x - rx - 1, x + rx + 1
        brow = polyline([(bx0, y - 5 - (0 if side < 0 else 3)), (bx1, y - 5 - (3 if side < 0 else 0))])
        c.put(brow + [(p[0], p[1] - 1) for p in brow], e)
        return
    wide = mode == 'wide'
    if wide:
        ry += 1
        rx += 0.5
    white = disc(x, y, rx, ry)
    c.put(white, BASKET['eye'][1], e)
    c.put([(px_, py_) for (px_, py_) in white if py_ >= y + ry * 0.55], BASKET['eye'][0])
    pw = 2 if wide else 3
    ph = 3 if wide else 4
    pxl = int(round(x + look * (rx - pw - 0.5) - pw / 2 + 0.5))
    pyl = int(round(y - ph / 2 + 1))
    c.put(block(pxl, pyl, pw, ph), BASKET['pupil'])
    c.put([(pxl + pw - 1, pyl)], BASKET['eye'][2])
    # The brow: thick, dropping toward the middle of the face; lifted a little when wide.
    lift = 2 if wide else 0
    inner, outer = (y - ry + 2 - lift, y - ry - 2 - lift)
    a = (x - rx - 1, outer if side < 0 else inner)
    b = (x + rx + 1, inner if side < 0 else outer)
    brow = polyline([a, b])
    c.put(brow + [(p[0], p[1] - 1) for p in brow], e)
    # Anything of the eye above the brow line is lid: cut it back to the body.
    for (px_, py_) in white:
        t = (px_ - a[0]) / (b[0] - a[0])
        if py_ < lerp(a[1], b[1], t) - 0.5:
            c.px.pop((px_, py_), None)
            c.edge.pop((px_, py_), None)


def basket_mouth(c: Canvas, x0: float, x1: float, y: float, gape: float, wince: bool = False) -> None:
    """A wide grumpy mouth with a row of teeth top and bottom; corners turned down."""
    e = BASKET['edge']
    h = 2 + gape * 8
    mx = (x0 + x1) / 2
    top_lip = [(x0, y + 2), (lerp(x0, x1, 0.25), y - 0.5), (mx, y - 1), (lerp(x0, x1, 0.75), y - 0.5), (x1, y + 2)]
    if wince:
        top_lip = [(x0, y), (lerp(x0, x1, 0.25), y + 1.5), (mx, y - 0.5), (lerp(x0, x1, 0.75), y + 1.5), (x1, y)]
    low = [(x1, y + 2.5), (lerp(x0, x1, 0.7), y + h), (lerp(x0, x1, 0.3), y + h), (x0, y + 2.5)]
    maw = poly(top_lip + low)
    c.put(maw, BASKET['mouth'][0], e)
    c.put([p for p in maw if p[1] >= y + h * 0.6], BASKET['mouth'][1])
    # Teeth: little blocks along the top lip, and a few up from the jaw when it gapes.
    for i, tx in enumerate(range(int(x0) + 2, int(x1) - 1, 3)):
        t = (tx - x0) / (x1 - x0)
        ty = int(round(lerp(y + 1, y - 0.5, 1 - abs(t - 0.5) * 2)))
        tl = 2 if gape < 0.4 else 3
        c.put([(tx, ty + j) for j in range(tl)] + [(tx + 1, ty)], BASKET['teeth'][1], e)
        c.put([(tx + 1, ty + 1)], BASKET['teeth'][0])
        if gape > 0.3 and i % 2:
            by = int(y + h - 1)
            c.put([(tx, by), (tx, by - 1), (tx + 1, by)], BASKET['teeth'][0], e)
    c.put(polyline(top_lip), e)


def paint_lid(c: Canvas, hx: float, hy: float, ln: float, ang: float, teeth: bool) -> None:
    """The lid, hinged at (hx, hy) on the back of the rim, its front lifted by `ang` radians."""
    ax, ay = -math.cos(ang), -math.sin(ang)  # along the lid, hinge -> front
    px_, py_ = math.sin(ang), -math.cos(ang)  # the lid's "up"

    def at(d: float, h: float) -> tuple[float, float]:
        return (hx + ax * d + px_ * h, hy + ay * d + py_ * h)

    e = BASKET['edge']
    c.solid(ball(*at(ln / 2, 6.5), 2.6), BASKET['lid'], e, seam=False)
    surf = tube([(*at(1, 0), 2.8), (*at(ln * 0.3, 1.6), 4.6), (*at(ln * 0.7, 1.6), 4.6), (*at(ln - 1, 0), 2.8)])

    def stripes(x: int, y: int, tone: int, s: float, u: float):
        if int(s) % 4 == 3:
            return BASKET['lid'][max(0, tone - 1)]
        if abs(u) > 0.55 and int(s) % 2:
            return BASKET['lid'][max(0, tone - 1)]
        return None

    c.solid(surf, BASKET['lid'], e, pick=stripes, seam=True)
    if teeth:
        for d in range(5, int(ln) - 3, 5):
            a, b, tip = at(d - 2, -2.5), at(d + 2, -2.5), at(d, -7)
            c.put(poly([a, b, tip]) | {(int(tip[0]), int(tip[1]))}, BASKET['fang'][1], e)


def paint_basket(
    c: Canvas,
    dx: float = 0.0,
    bob: float = 0.0,
    squash: float = 0.0,
    tilt: float = 0.0,
    lid: float = 0.0,
    lid_at: tuple[float, float, float] | None = None,
    eye: str = 'open',
    look: float = -1.0,
    gape: float = 0.2,
    reach: tuple[float, float] = (0.0, 0.0),
    back_arm: tuple[float, float] = (0.0, 0.0),
    sag: float = 1.0,
) -> tuple[float, float]:
    """
    A woven basket come alive, facing left. `dx`/`bob` move it (bob < 0 is up), `squash` flattens
    it, `tilt` leans it toward the hero, `lid` opens the lid (radians), or `lid_at` (x, y, angle)
    throws it off somewhere else. `reach` pushes the front hand out from its rest spot and
    `back_arm` the other one; `sag` < 1 slumps it (death). Returns the front of the lid.
    """
    cx = 65 + dx
    hgt = 34 * (1 - squash * 0.16) * sag
    hw = 23 * (1 + squash * 0.12) * (1 + (1 - sag) * 0.35)
    bottom = GY - 1 + bob
    top = bottom - hgt
    sh = -hgt * tilt  # how far the top is shifted
    e = BASKET['edge']

    def S(x: float, y: float) -> tuple[float, float]:  # shear a point with the body
        return (x - (bottom - y) * tilt, y)

    def arm(sx_, sy_, hx_, hy_):
        mx, my = lerp(sx_, hx_, 0.5), lerp(sy_, hy_, 0.5) + 2
        def braid(x: int, y: int, tone: int, s: float, u: float):
            return BASKET['body'][max(0, tone - 1)] if int(s) % 3 == 2 else None
        c.solid(tube([(sx_, sy_, 2.6), (mx, my, 2.3), (hx_, hy_, 2.1)], smooth=4), BASKET['body'], e, pick=braid)
        c.solid(ball(hx_, hy_, 3.6, 3.3), BASKET['body'], e, seam=False, lift=0.05)
        c.solid(ball(hx_ - 1.5, hy_ - 2.6, 1.6), BASKET['body'], e, seam=False, lift=0.1)  # thumb

    # Back arm (behind the body).
    if sag > 0.7:
        s0 = S(cx + hw * 0.82, top + 19)
        arm(s0[0], s0[1], s0[0] + 9 + back_arm[0], s0[1] + 5 + back_arm[1])

    # The lid hinges on the back of the rim; drawn before the rim so the rim hides its lower edge.
    ln = hw * 2 - 2
    rim_l, rim_r = cx - hw - 1 + sh, cx + hw + 1 + sh
    if lid_at is None:
        paint_lid(c, rim_r - 2, top - 1.5, ln, lid, teeth=lid > 0.35)
        lip = (rim_r - 2 - math.cos(lid) * ln, top - 1.5 - math.sin(lid) * ln)
    body_px = c.solid(barrel(cx, top, bottom, hw, hw * 0.83, tilt), BASKET['body'], e, pick=weave(BASKET['body'], top, cx + sh / 2, hw))
    # Inside the open top: an empty, dark hollow.
    if lid_at is not None or lid > 0.12:
        hol = disc(cx + sh, top - 0.5, hw - 2, 3.2 + min(1.0, lid) * 1.5)
        c.put(hol, BASKET['hollow'][0])
        c.put([(x, y) for (x, y) in hol if y > top - 0.5], BASKET['hollow'][1])

    def rope(x: int, y: int, tone: int, s: float, u: float):
        return BASKET['rim'][max(0, tone - 1)] if int(s + u * 2) % 3 == 0 else None

    c.solid(tube([(rim_l, top, 3.3), (rim_r, top, 3.3)], smooth=0), BASKET['rim'], e, pick=rope)
    if lid_at is not None:
        lx, ly, la = lid_at
        paint_lid(c, lx, ly, ln * 0.95, la, teeth=False)
        lip = (lx, ly)

    # Face: big grumpy eyes and a toothy frown, on the side toward the hero.
    if sag > 0.6:
        ey = top + 10 * (1 - squash * 0.1)
        e1, e2 = S(cx - 14, ey), S(cx - 1, ey - 0.5)
        basket_eye(c, e1[0], e1[1], 4.8, 5.6, -1, eye, look)
        basket_eye(c, e2[0], e2[1], 4.8, 5.6, 1, eye, look)
        my = top + 21 * (1 - squash * 0.12) + (1 if eye == 'shut' else 0)
        m0, m1 = S(cx - 21, my), S(cx + 4, my)
        basket_mouth(c, m0[0], m1[0], my, gape, wince=eye == 'shut')
    else:
        ey = int(top + 6)
        for ex in (cx - 13 + sh, cx - 1 + sh):
            c.put(polyline([(ex - 3, ey - 1), (ex, ey + 1), (ex + 3, ey - 1)]), e)
        c.put(polyline([(cx - 12 + sh, top + 12), (cx - 6 + sh, top + 10), (cx + sh, top + 12)]), e)

    # Front arm (the left one), over the body.
    if sag > 0.7:
        s0 = S(cx - hw * 0.84, top + 25)
        arm(s0[0], s0[1], s0[0] - 9 + reach[0], s0[1] + 4 + reach[1])
    del body_px
    return lip


def straw_bits(c: Canvas, cx: float, cy: float, k: float, n: int = 7, salt: int = 0) -> None:
    """Bits of broken wicker flying out and tumbling down (k = 0..1)."""
    for i in range(n):
        vx = (noise(i, 1, salt) - 0.5) * 50
        up = 12 + noise(i, 2, salt) * 16
        t = k * 1.3
        x = cx + vx * t
        y = min(GY - 2, cy - up * t + 30 * t * t)
        a = k * 7 + i
        ln = 3 + 2 * noise(i, 3, salt)
        c.solid(tube([(x, y, 1.2), (x + math.cos(a) * ln, y + math.sin(a) * ln, 1.0)], smooth=0), BASKET['body'], BASKET['edge'], seam=False)


def basket_frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        # A grumpy hop: crouch, spring, hang (lid rattling), drop, land with a squash.
        bob, sq, lid, arm = (
            (0, 0.45, 0.0, (2, 3)),
            (-3, -0.25, 0.08, (0, -2)),
            (-8, -0.15, 0.22, (-1, -5)),
            (-11, 0.0, 0.28, (-1, -6)),
            (-10, 0.0, 0.14, (-1, -5)),
            (-5, -0.2, 0.0, (0, -3)),
            (0, 0.55, 0.1, (2, 4)),
            (0, 0.15, 0.0, (1, 1)),
        )[f]
        paint_basket(c, bob=bob, squash=sq, lid=lid, reach=arm, back_arm=(-arm[0], arm[1]), gape=(0.2, 0.2, 0.3, 0.35, 0.3, 0.2, 0.15, 0.2)[f],
                     look=(-1, -1, -1, -0.6, -0.2, -0.6, -1, -1)[f])
    elif state == 'attack':
        # Crouch, fling the lid wide and roar, lunge, SNAP the lid shut and punch; settle back.
        dx, bob, sq, tilt, lid, gape, eye, reach = (
            (3, 0, 0.4, -0.05, 0.25, 0.3, 'open', (6, -1)),
            (5, 0, 0.65, -0.1, 0.7, 0.6, 'wide', (9, -3)),
            (2, -6, -0.3, 0.05, 1.9, 1.0, 'wide', (2, -12)),
            (-8, -8, -0.2, 0.15, 1.45, 1.0, 'wide', (-10, -8)),
            (-14, -2, 0.3, 0.2, 0.0, 0.45, 'wide', (-11, -4)),
            (-10, 0, 0.5, 0.1, 0.12, 0.35, 'open', (-8, -2)),
            (-4, 0, 0.2, 0.03, 0.0, 0.25, 'open', (-4, 0)),
            (0, 0, 0.1, 0.0, 0.0, 0.2, 'open', (0, 1)),
        )[f]
        lip = paint_basket(c, dx=dx, bob=bob, squash=sq, tilt=tilt, lid=lid, gape=gape, eye=eye, reach=reach, back_arm=(4, -6) if 2 <= f <= 3 else (0, 0))
        if f == 4:
            for ox, oy in ((-2, -3), (-1, 3), (4, -6)):
                spark(c, lip[0] + ox, lip[1] + oy, big=ox == -2)
    elif state == 'hurt':
        paint_basket(c, dx=(5, 7, 4, 1)[f], bob=(-4, -3, 0, 0)[f], squash=(0.6, 0.8, 0.4, 0.1)[f], tilt=(-0.15, -0.18, -0.08, -0.02)[f],
                     lid=(0.5, 0.35, 0.15, 0.0)[f], eye='shut', gape=(0.7, 0.5, 0.3, 0.2)[f], reach=(6, -6), back_arm=(3, -5))
    else:  # death: the lid pops off, the basket slumps and comes apart into bits of wicker
        if f < 6:
            sag = (1.0, 0.95, 0.85, 0.65, 0.5, 0.42)[f]
            lid_at = (None, (84, 64, 0.9), (88, 46, 2.3), (96, 80, 0.7), (99, 102, 0.3), (99, 104, 0.25))[f]
            paint_basket(c, dx=3, squash=0.4 + 0.1 * f, sag=sag, lid=0.6 if f == 0 else 0.0, lid_at=lid_at, eye='shut', gape=0.6, tilt=-0.08)
        c.outline()
        if f >= 2:
            straw_bits(c, 66, GY - 20, min(1.0, (f - 2) / 4), salt=3)
        if f >= 4:
            poof(c, 64, GY - 12, (f - 4) / 3.5, 1.2, salt=4)
        c.outline()
        return c.image()
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


# ══════════════════════════════════════════════════════════════════════════════════════════════
# The stone golem (a hard heart: old grudges, broken promises, dread): a hunched boulder brute.
# A guide sheet: the game's sheet is an SDXL img2img redraw of its idle and attack rows.
# ══════════════════════════════════════════════════════════════════════════════════════════════

GOLEM = dict(
    stone=ramp('3b3833', '56514a', '777064', '9a9283', 'c2baa8'),
    far=ramp('2c2a26', '3b3833', '56514a', '6e685c', '8a8374'),
    moss=ramp('35502a', '4f7034', '6f9240', '93b458'),
    mouth=ramp('1c1013', '3a1c1a'),
    ember=ramp('d8661e', 'ff9a3c'),  # the glow deep in the mouth
    eye=GLOW_EYE,
    edge=hexc('1e1b18'),
)
GOLEM_HIP = (66.0, 94.0)


def rock_pick(tones: list, cx: float, cy: float, rx: float, ry: float, seeds: list, moss: float = 0.0, salt: int = 0):
    """Stone plates (cracks between Voronoi cells round `seeds`) and moss on the top of a ball."""
    def pick(x: int, y: int, tone: int, s: float, u: float):
        ds = sorted((x + 0.5 - a) ** 2 + (y + 0.5 - b) ** 2 for a, b in seeds)
        if len(ds) > 1 and math.sqrt(ds[1]) - math.sqrt(ds[0]) < 1.1:
            return tones[max(0, tone - 2)]
        lx, ly = x - cx, y - cy
        v = ly / ry
        if moss and v < -moss and noise(int(lx) // 2, int(ly) // 2, salt) > 0.3 - (-v - moss) * 1.2:
            return GOLEM['moss'][min(3, max(0, tone - 1))]
        if noise(int(lx), int(ly), salt + 9) > 0.94:
            return tones[max(0, tone - 1)]
        return None
    return pick


def paint_golem(
    c: Canvas,
    dx: float = 0.0,
    dy: float = 0.0,
    sx: float = 1.0,
    sy: float = 1.0,
    lean: float = 0.0,
    arm: tuple[float, float, float, float] = (0, 0, 0, 0),
    back: tuple[float, float] = (0, 0),
    eye: str = 'open',
    gape: float = 0.0,
    apart: dict | None = None,
) -> tuple[float, float]:
    """
    A hunched boulder golem facing left. `dx`/`dy` move it, `sx`/`sy` squash it about its feet,
    `lean` tips the upper body forward (radians, negative leans back). `arm` moves the front elbow
    and fist (ex, ey, fx, fy) from their rest spots, `back` the back fist. `eye` is open, wide,
    shut or dark (the glow gone). `gape` opens the mouth (0..1). `apart` shifts single parts
    (head, hump, torso, farm, barm, fleg, bleg) for the death. Returns the front fist.
    """
    ap = apart or {}
    k = math.sqrt(sx * sy)
    px, py = GOLEM_HIP
    cl, sl = math.cos(lean), math.sin(lean)
    e = GOLEM['edge']

    def B(x: float, y: float) -> tuple[float, float]:  # squash about the feet, then move
        return (GX + dx + (x - GX) * sx, GY + dy + (y - GY) * sy)

    def U(x: float, y: float, part: str) -> tuple[float, float]:  # upper body: lean about the hip
        X, Y = x - px, y - py
        x2, y2 = B(px + X * cl + Y * sl, py - X * sl + Y * cl)
        o = ap.get(part, (0, 0))
        return (x2 + o[0], y2 + o[1])

    def L(x: float, y: float, part: str) -> tuple[float, float]:
        x2, y2 = B(x, y)
        o = ap.get(part, (0, 0))
        return (x2 + o[0], y2 + o[1])

    def boulder(centre, rx, ry, tones, nseeds, moss=0.0, salt=0, lift=0.0):
        cx, cy = centre
        rx, ry = rx * k, ry * k
        seeds = [(cx + (noise(i, 1, salt) - 0.5) * rx * 1.6, cy + (noise(i, 2, salt) - 0.5) * ry * 1.6) for i in range(nseeds)]
        c.solid(ball(cx, cy, rx, ry), tones, e, lift=lift, pick=rock_pick(tones, cx, cy, rx, ry, seeds, moss, salt))

    def limb(pts, tones, salt):
        c.solid(tube([(x, y, r * k) for x, y, r in pts], smooth=4), tones, e,
                pick=lambda x, y, t, s, u: tones[max(0, t - 2)] if int(s + 3 * noise(salt, int(s) // 7, 3)) % 7 == 0 else None)

    # Back arm, back leg (far tones), behind everything.
    bsh = U(82, 66, 'barm')
    bel = U(93, 82, 'barm')
    bfi = (U(95, 100, 'barm')[0] + back[0], U(95, 100, 'barm')[1] + back[1])
    limb([(*bsh, 7), (*bel, 6), (*bfi, 6)], GOLEM['far'], 3)
    boulder(bfi, 8, 7.5, GOLEM['far'], 3, salt=4)
    limb([(*L(78, 94, 'bleg'), 7.5), (*L(80, 108, 'bleg'), 8), (*L(81, 113, 'bleg'), 8.5)], GOLEM['far'], 5)
    boulder(L(83, 115, 'bleg'), 10.5, 5, GOLEM['far'], 2, salt=6)

    # The hump of the back, then the torso, then the front leg.
    boulder(U(81, 60, 'hump'), 14, 13, GOLEM['stone'], 4, moss=0.35, salt=11)
    boulder(U(67, 77, 'torso'), 21, 19, GOLEM['stone'], 6, moss=0.75, salt=12)
    limb([(*L(56, 95, 'fleg'), 8), (*L(53, 108, 'fleg'), 8.5), (*L(52, 113, 'fleg'), 9)], GOLEM['stone'], 7)
    boulder(L(50, 115, 'fleg'), 11.5, 5.2, GOLEM['stone'], 2, salt=8)

    def head_part() -> None:
        # Head: a boulder sunk between the shoulders, a heavy brow, eyes and a cracked mouth.
        hx, hy = U(49, 61, 'head')
        boulder((hx, hy), 13, 11.5, GOLEM['stone'], 3, moss=0.45, salt=13, lift=0.03)
        if eye != 'dark' or not ap:
            if eye == 'shut':
                glare(c, hx - 11, hy - 4, 5, 4, 1, GOLEM['eye'], e, shut=True)
                glare(c, hx - 4, hy - 4, 6, 4, -1, GOLEM['eye'], e, shut=True)
            elif eye == 'dark':
                for x0, w in ((hx - 11, 5), (hx - 4, 6)):
                    c.put(block(x0, hy - 2, w, 2), GOLEM['mouth'][0])
            else:
                wide = eye == 'wide'
                glare(c, hx - 11, hy - 5 - wide, 5, 4 + wide, 1, GOLEM['eye'], e, brow=2)
                glare(c, hx - 4, hy - 5 - wide, 6, 5 + wide, -1, GOLEM['eye'], e, brow=2)
        # The mouth: a jagged crack that tears open into a roar, an ember glowing inside.
        my = hy + 4
        h = 1.5 + gape * 5.5
        top = [(hx - 12, my + 1), (hx - 9, my), (hx - 6, my + 1), (hx - 3, my), (hx, my + 1)]
        low = [(hx, my + 1.5), (hx - 4, my + h), (hx - 9, my + h), (hx - 12, my + 1.5)]
        maw = poly(top + low)
        c.put(maw, GOLEM['mouth'][0], e)
        if gape > 0.3:
            c.put([p for p in maw if p[1] >= my + h * 0.45], GOLEM['mouth'][1])
            c.put([p for p in maw if p[1] >= my + h * 0.7 and hx - 10 <= p[0] <= hx - 2], GOLEM['ember'][1 if gape > 0.7 else 0])
            for tx in (hx - 10, hx - 4):  # two stubby stone teeth
                c.put([(int(tx), int(my) + 1), (int(tx) + 1, int(my) + 1), (int(tx), int(my) + 2)], GOLEM['stone'][4], e)
        c.put(polyline(top), e)

    def arm_part() -> tuple[float, float]:
        # Front arm, over everything: shoulder boulder, arm, huge fist.
        fsh = U(59, 72, 'farm')
        fel = U(45, 85, 'farm')
        fel = (fel[0] + arm[0], fel[1] + arm[1])
        ffi = U(38, 101, 'farm')
        ffi = (ffi[0] + arm[2], ffi[1] + arm[3])
        limb([(*fsh, 9), (*fel, 8), (*ffi, 8.5)], GOLEM['stone'], 9)
        boulder(fsh, 10, 9.5, GOLEM['stone'], 3, moss=0.5, salt=14, lift=0.04)
        boulder(ffi, 10.5, 10, GOLEM['stone'], 3, salt=15, lift=0.05)
        return ffi

    # A fist raised high goes behind the head, so the roar shows.
    if arm[3] < -40:
        ffi = arm_part()
        head_part()
    else:
        head_part()
        ffi = arm_part()
    return ffi


def rock_chips(c: Canvas, cx: float, cy: float, k: float, n: int = 6, salt: int = 0, spread: float = 44.0) -> None:
    """Chips of stone thrown up and falling (k = 0..1)."""
    for i in range(n):
        vx = (noise(i, 1, salt) - 0.5) * spread
        up = 10 + noise(i, 2, salt) * 18
        t = k * 1.3
        x = cx + vx * t
        y = min(GY - 2, cy - up * t + 30 * t * t)
        r = 1.6 + 1.4 * noise(i, 3, salt)
        c.solid(ball(x, y, r), GOLEM['stone'][1:], GOLEM['edge'], seam=False)


def golem_frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        # Slow heavy breathing: the shoulders heave, the fists sway, a grumble at the top.
        a = math.sin(f / n * math.tau)
        paint_golem(c, sy=1 + 0.025 * a, sx=1 - 0.015 * a, lean=0.02 * a, arm=(0, -1.5 * a, 1.5 * a, -1 * a), back=(-1 * a, -1 * a),
                    gape=0.35 if f in (2, 3) else 0.0)
    elif state == 'attack':
        # Rear back and raise the fist high with a roar; bring it down and SLAM the ground; recover.
        dx, lean, arm, sx, sy, gape, eye = (
            (3, -0.08, (-6, -8, -4, -24), 0.98, 1.02, 0.4, 'open'),
            (6, -0.16, (-13, -24, 0, -60), 0.95, 1.06, 0.9, 'wide'),
            (7, -0.2, (-15, -30, 8, -72), 0.94, 1.08, 1.0, 'wide'),
            (-2, 0.1, (-10, -24, -18, -40), 1.02, 0.98, 1.0, 'wide'),
            (-8, 0.26, (-10, 4, -16, 10), 1.1, 0.9, 0.6, 'wide'),
            (-6, 0.2, (-8, 3, -13, 9), 1.06, 0.94, 0.3, 'open'),
            (-3, 0.1, (-4, 1, -6, 4), 1.02, 0.98, 0.1, 'open'),
            (-1, 0.03, (-1, 0, -2, 1), 1.0, 1.0, 0.0, 'open'),
        )[f]
        fist = paint_golem(c, dx=dx, lean=lean, arm=arm, sx=sx, sy=sy, gape=gape, eye=eye, back=(4, -6) if f in (1, 2) else (0, 0))
        if f == 4:
            for ox, oy, big in ((-9, 7, True), (4, 8, False), (-13, 1, False)):
                spark(c, fist[0] + ox, fist[1] + oy, big=big)
        if f in (4, 5, 6):
            rock_chips(c, fist[0], GY - 4, (f - 4 + 0.6) / 3, n=5, salt=3, spread=40)
    elif state == 'hurt':
        paint_golem(c, dx=(6, 8, 4, 1)[f], lean=(-0.2, -0.24, -0.1, -0.02)[f], eye='shut', gape=(0.6, 0.5, 0.3, 0.1)[f],
                    arm=(6, -6, 10, -6), back=(2, -4), sx=(0.96, 0.95, 0.98, 1)[f], sy=(1.03, 1.04, 1.01, 1)[f])
        if f < 3:
            rock_chips(c, 46, 82, 0.25 + 0.25 * f, n=3, salt=7, spread=30)
    else:  # death: the light leaves its eyes, it sags, and the boulders tumble apart into a heap
        parts = (
            None,
            dict(head=(0, 3), hump=(0, 2)),
            dict(head=(-4, 12), hump=(4, 6), farm=(-2, 8), barm=(3, 6), torso=(0, 4)),
            dict(head=(-10, 30), hump=(10, 24), farm=(-6, 12), barm=(6, 10), torso=(2, 10)),
            dict(head=(-16, 42), hump=(14, 36), farm=(-8, 14), barm=(8, 12), torso=(2, 14)),
            dict(head=(-18, 43), hump=(16, 37), farm=(-9, 14), barm=(9, 12), torso=(2, 15)),
        )
        if f < 6:
            paint_golem(c, dx=2, lean=(-0.12, -0.05, 0, 0, 0, 0)[f], eye='shut' if f == 0 else 'dark', gape=0.5 if f < 2 else 0.2,
                        apart=parts[f], arm=(0, 0, 0, 0) if f < 2 else (0, 6, 0, 4), sy=(1, 0.97, 0.95, 0.94, 0.94, 0.94)[f])
        c.outline()
        if f >= 2:
            rock_chips(c, 64, GY - 30, min(1.0, (f - 2) / 4), n=7, salt=9, spread=56)
        if f >= 4:
            poof(c, 64, GY - 12, (f - 4 + 0.8) / 4, 1.3, salt=6)
        c.outline()
        return c.image()
    c.outline()
    im = c.image()
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


# ══════════════════════════════════════════════════════════════════════════════════════════════
# The chain snarl (Joseph's unfair chains): a heap of prison chain with a padlock for a face, its
# keyhole a mouth, and one chain raised like a scorpion's tail with an open cuff to whip.
# A guide sheet: the game's sheet is a smooth redraw (/smooth-foe).
# ══════════════════════════════════════════════════════════════════════════════════════════════

SNARL = dict(
    iron=ramp('34313f', '514d5e', '77728a', 'a39fb4', 'd6d3e0'),
    rust=ramp('4a2216', '73361c', '9f5228', 'c67a40', 'e6a868'),
    brass=ramp('744312', 'a36a1a', 'd3962a', 'efc04c', 'ffe996'),
    heap=ramp('1d1a26', '2a2634'),  # the dark between the links
    mouth=ramp('1c0a10', '5c1420'),
    eye=ramp('fff6dc', 'd9c8a4', '20121c'),
    edge=hexc('1a1420'),
    brass_edge=hexc('33190a'),
)


def slab(cx: float, cy: float, hw: float, hh: float, r: float, ang: float) -> dict:
    """A thick rounded plate turned by `ang`: a flat, slightly domed front with round bevels."""
    out: dict = {}
    S = foe_engine.SCALE
    ca, sa = math.cos(ang), math.sin(ang)
    reach = math.hypot(hw, hh) + 1
    for yi in range(int((cy - reach) * S), int((cy + reach) * S) + 1):
        for xi in range(int((cx - reach) * S), int((cx + reach) * S) + 1):
            x, y = (xi, yi) if S == 1 else (xi / S, yi / S)
            ox, oy = x + 0.5 / S - cx, y + 0.5 / S - cy
            lx, ly = ox * ca + oy * sa, -ox * sa + oy * ca
            bx = math.copysign(max(0.0, abs(lx) - (hw - r)) / r, lx)
            by = math.copysign(max(0.0, abs(ly) - (hh - r)) / r, ly)
            if bx * bx + by * by > 1 or abs(lx) > hw or abs(ly) > hh:
                continue
            nx, ny = bx * 0.85 + lx / hw * 0.25, by * 0.85 + ly / hh * 0.3
            q = min(0.98, nx * nx + ny * ny)
            wx, wy = nx * ca - ny * sa, nx * sa + ny * ca
            out[(x, y)] = (r, wx, wy, math.sqrt(1 - q), lx, ly)
    return out


def chain_link(c: Canvas, x: float, y: float, ang: float, flat: bool, k: float = 1.0, rusty: bool = False, dark: int = 0) -> None:
    """One link: an open oval seen from the front (`flat`), or a bar seen edge-on."""
    tones = SNARL['rust' if rusty else 'iron']
    if dark:
        tones = [tones[max(0, i - dark)] for i in range(5)]
    ca, sa = math.cos(ang), math.sin(ang)

    def at(u: float, v: float, r: float) -> tuple[float, float, float]:
        return (x + (u * ca - v * sa) * k, y + (u * sa + v * ca) * k, r * k)

    if flat:
        ring = [at(5.2 * math.cos(t * math.tau / 12), 3.5 * math.sin(t * math.tau / 12), 1.65) for t in range(13)]
        c.solid(tube(ring, smooth=0), tones, SNARL['edge'], lift=0.06)
    else:
        c.solid(tube([at(-3.4, 0, 1.9), at(3.4, 0, 1.9)], smooth=0), tones, SNARL['edge'], lift=0.06)


def chain(c: Canvas, pts: list, k: float = 1.0, salt: int = 0, dark: int = 0) -> tuple[float, float, float]:
    """A chain of links along a smooth path. Returns where it ends and which way it points."""
    path = foe_engine.spline([(float(a), float(b)) for a, b in pts], 10)
    step = 6.2 * k
    spots, need = [], 0.0
    for (x1, y1), (x2, y2) in zip(path, path[1:]):
        seg = math.hypot(x2 - x1, y2 - y1)
        while seg > 0 and need <= seg:
            t = need / seg
            spots.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, math.atan2(y2 - y1, x2 - x1)))
            need += step
        need -= seg
    for flat in (True, False):
        for i, (x, y, a) in enumerate(spots):
            if (i % 2 == 0) == flat:
                chain_link(c, x, y, a, flat, k, rusty=noise(i, 5, salt) > 0.55, dark=dark)
    (x1, y1), (x2, y2) = path[-2], path[-1]
    return x2, y2, math.atan2(y2 - y1, x2 - x1)


def cuff(c: Canvas, x: float, y: float, ang: float, gap: float = 0.7, r: float = 8.0) -> tuple[float, float]:
    """An open wrist cuff hanging off the end of a chain. Returns its far lip."""
    cx, cy = x + math.cos(ang) * (r + 1), y + math.sin(ang) * (r + 1)
    n = 14
    pts = []
    for i in range(n + 1):
        a = ang + gap + (math.tau - 2 * gap) * i / n
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r, 2.6))
    c.solid(tube(pts, smooth=0), SNARL['iron'], SNARL['edge'], lift=0.08)
    for q in (pts[0], pts[-1]):
        c.solid(ball(q[0], q[1], 3.2), SNARL['rust'], SNARL['edge'], lift=0.08)
    return cx + math.cos(ang) * r, cy + math.sin(ang) * r


def paint_lock(c: Canvas, x: float, y: float, ang: float, k: tuple[float, float], eye: str, gape: float, look: float, pop: float) -> None:
    """The padlock face; (x, y) is the middle of its bottom edge. `pop` (0..1) springs the shackle open."""
    kx, ky = k
    ca, sa = math.cos(ang), math.sin(ang)
    hw, hh = 23.0 * kx, 19.5 * ky
    be = SNARL['brass_edge']

    def P(u: float, v: float) -> tuple[float, float]:  # u right, v up from the bottom edge
        u, v = u * kx, -v * ky
        return x + u * ca - v * sa, y + u * sa + v * ca

    # Shackle: a thick iron bow; its near leg lifts out of the lock when it pops.
    up = pop * 9
    bow = [(-13, 34 + up * 1.2), (-13.5, 47 + up), (-9, 56 + up), (0, 59.5 + up), (9, 56 + up * 0.8), (13.5, 47 + up * 0.5), (13, 34)]
    c.solid(tube([(*P(u, v), 4.1) for u, v in bow], smooth=5), SNARL['iron'], SNARL['edge'], lift=0.08)

    mid = P(0, 19.5)
    brass = SNARL['brass']

    def plate(_x, _y, tone, lx, ly):  # a raised rim round a slightly darker face
        d = min(hw - abs(lx), hh - abs(ly))
        return brass[max(0, tone - 2)] if 3.4 < d < 4.5 else None

    c.solid(slab(mid[0], mid[1], hw, hh, 7, ang), brass, be, pick=plate)
    for u in (-18.6, 18.6):  # rivets
        for v in (4.4, 34.6):
            c.solid(ball(*P(u, v), 1.6), brass[1:], be, seam=False)

    # Eyes: big and angry under heavy brows, turned toward the hero.
    for u, side in ((-12.5, 1), (3.5, -1)):
        ex, ey = P(u, 26.5)
        if eye == 'shut':
            for q in (3.2, -3.2):
                c.solid(tube([(*P(u - 4.5 * side, 26.5 + q), 1.1), (*P(u + 3.5 * side, 26.5), 1.1)], smooth=0), [be], seam=False)
            continue
        big = 1.15 if eye == 'wide' else 1.0
        rx, ry = 5.6 * big, 6.0 * big
        c.put(disc(ex, ey, rx + 1.1, ry + 1.1), be)
        white = disc(ex, ey, rx, ry)
        c.put(white, SNARL['eye'][0])
        c.put(fine(p for p in white if p[1] < ey - ry * 0.35), SNARL['eye'][1])
        pr = 2.0 if eye == 'wide' else 2.6
        c.put(disc(ex + look * 2.4, ey + 0.8, pr, pr + 0.5), SNARL['eye'][2], only=set(white))
        a, b = P(u - 7.5 * side, 35.5 if eye == 'wide' else 34), P(u + 6.5 * side, 29.5)
        c.solid(tube([(*a, 2.3), (*b, 2.0)], smooth=0), SNARL['iron'][:3], SNARL['edge'], seam=False)

    # Keyhole mouth: a round top and a flared slot, stretching into a roar with pin-tumbler teeth.
    r = 3.6 + gape * 2.6
    top_v = 14.5
    m = P(-4.5, top_v)
    foot = max(3.0, 7.0 - gape * 4.0)
    fl = 3.6 + gape * 4.6
    slot = [P(-4.5 - r * 0.6, top_v), P(-4.5 + r * 0.6, top_v), P(-4.5 + fl, foot), P(-4.5 - fl, foot)]
    grow = [P(-4.5 - r * 0.6 - 1.2, top_v), P(-4.5 + r * 0.6 + 1.2, top_v), P(-4.5 + fl + 1.6, foot - 1.2), P(-4.5 - fl - 1.6, foot - 1.2)]
    c.put(disc(*m, r + 1.2), be)
    c.put(poly(grow), be)
    hole = set(disc(*m, r)) | set(poly(slot))
    c.put(fine(hole), SNARL['mouth'][0])
    if gape > 0.35:
        c.put(disc(*P(-4.5, foot + 2.2), fl * 0.62, 2.4 * gape + 0.6), SNARL['mouth'][1], only=hole)
        for u in (-3.0, 0.6):  # upper teeth, then lower ones
            c.put(poly([P(-3.3 + u - 1.6, top_v + r * 0.62), P(-3.3 + u + 1.6, top_v + r * 0.62), P(-3.3 + u, top_v - 1.6)]), SNARL['eye'][0], only=hole)
        for u in (-0.55, 0.55):
            c.put(poly([P(-4.5 + fl * u - 1.7, foot), P(-4.5 + fl * u + 1.7, foot), P(-4.5 + fl * u, foot + 3.6)]), SNARL['eye'][0], only=hole)


# Its whip reaches far past a 128px cell, so it has its own: 192px, with the feet at (120, 184).
SNARL_CELL = (192, 56, 64)
SNARL_TAIL = [(86, 108), (103, 98), (111, 76), (104, 54)]


def snarl_heap(c: Canvas, cx: float, w: float, h: float) -> None:
    """The pile of chain under the lock, stretched `w` wide and `h` tall."""
    def Q(u: float, v: float) -> tuple[float, float]:
        return cx + u * w, GY - 6 - v * h

    c.solid(union(ball(cx, GY - 5 - 11 * h, 30 * w, 15 * h + 2), ball(cx, GY - 7, 37 * w, 7)), SNARL['heap'], SNARL['edge'], bands=(0.5,))
    # Coils of chain, back to front.
    chain(c, [Q(-24, 18), Q(-9, 22), Q(9, 22), Q(25, 18)], 1.5, salt=11, dark=1)
    chain(c, [Q(-31, 9), Q(-12, 13), Q(10, 11), Q(32, 9)], 1.6, salt=12)
    chain(c, [Q(-37, 1), Q(-18, 2), Q(4, 0), Q(22, 2), Q(38, 1)], 1.65, salt=21)


def paint_snarl(
    c: Canvas,
    dx: float = 0.0,
    rise: float = 0.0,
    squash: float = 0.0,
    tilt: float = 0.0,
    lock_dx: float = 0.0,
    tail: list | None = None,
    tail_front: bool = False,
    gap: float = 0.7,
    eye: str = 'open',
    gape: float = 0.1,
    look: float = -1.0,
    pop: float = 0.0,
    heap: float = 1.0,
    lock_at: tuple[float, float, float] | None = None,
    burst: float | None = None,
) -> tuple[float, float]:
    """
    The chain snarl facing left. `rise` lifts the padlock off the heap (chain stretches under it),
    `tilt` turns it (negative leans toward the hero), `tail` is the path of the whip chain, `heap`
    is the pile's height (it falls to nothing as it dies) and `lock_at` places a loose padlock.
    `burst` (0..1) throws loose links out behind the lock.
    Returns the far lip of the cuff.
    """
    cx = GX - 2 + dx
    lip = (0.0, 0.0)

    def whip() -> tuple[float, float]:
        ex, ey, a = chain(c, [(x + dx, y) for x, y in (tail or SNARL_TAIL)], 1.15, salt=2)
        return cuff(c, ex, ey, a, gap)

    if heap > 0.6 and not tail_front:
        lip = whip()

    h = heap * (1 - 0.12 * squash)
    w = 1 + 0.08 * squash + (1 - heap) * 0.25

    def Q(u: float, v: float) -> tuple[float, float]:  # heap space: v up from the ground
        return cx + u * w, GY - 6 - v * h

    top = Q(0, 27)
    lx, ly = cx + lock_dx, top[1] - rise
    if heap > 0.15:
        if rise > 3 and lock_at is None:  # the neck of chain under a raised lock
            for off in (-9, 9):
                chain(c, [(cx + off, top[1] + 6), (lerp(cx, lx, 0.5) + off * 0.9, (top[1] + ly) / 2), (lx + off * 0.8, ly - 3)], 0.95, salt=6 + off)
        snarl_heap(c, cx, w, h)
    if burst is not None:
        loose_links(c, 64, GY - 24, burst, salt=3)
    if lock_at is not None:
        paint_lock(c, *lock_at, (1, 1), eye, gape, look, pop)
    else:
        paint_lock(c, lx, ly + 3, tilt, (1 + 0.07 * squash, 1 - 0.09 * squash), eye, gape, look, pop)
        # One loop thrown over the lock's lower corner ties it to the heap.
        if heap > 0.6 and rise < 6:
            chain(c, [Q(17, 10), Q(24, 22), Q(31, 8)], 1.3, salt=15)
    if heap > 0.6 and tail_front:
        lip = whip()
    return lip


def loose_links(c: Canvas, cx: float, cy: float, k: float, n: int = 6, salt: int = 0) -> None:
    """Links bursting out of the heap, falling and coming to rest on the ground (k = 0..1)."""
    for i in range(n):
        vx = ((i + 0.5) / n - 0.5) * 84 + (noise(i, 1, salt) - 0.5) * 10
        up = 26 + noise(i, 2, salt) * 26
        t = k * 1.25
        y = cy - up * t + 62 * t * t
        landed = y > GY - 6
        x = max(9, min(119, cx + vx * (0.5 + 0.5 * min(t, 1.0))))
        chain_link(c, x, min(GY - 6, y), 0.2 * (i % 3 - 1) if landed else k * 6 + i, i % 3 != 2, 1.4, rusty=i % 2 == 0)


def snarl_frame(state: str, f: int) -> Image.Image:
    c = Canvas()
    n = FRAMES[state]
    if state == 'idle':
        # A slow rattling breath: the lock heaves, the raised cuff sways behind it like a tail.
        a, b = wave01(f, n), wave01(f, n, -0.2)
        tail = [(86, 108), (103 + b, 98), (111 + 1.5 * b, 77 - a), (104 + 4 * b, 55 - 2 * a)]
        paint_snarl(c, rise=1.2 + 1.2 * a, squash=-0.35 * a, tilt=0.035 * b, tail=tail, gape=0.1 + 0.12 * max(0.0, a))
    elif state == 'attack':
        # Sink and coil, rear up with a roar, cuff drawn back; whip it over the top and CRACK; recoil.
        dx, rise, sq, tilt, ldx, eye, gape, gap, front, tail = (
            (3, 0, 0.7, 0.05, 2, 'open', 0.2, 0.7, False, [(86, 108), (104, 100), (114, 82), (112, 62)]),
            (4, 4, 0.1, 0.12, 3, 'wide', 0.6, 0.8, False, [(86, 108), (106, 94), (113, 66), (107, 40)]),
            (3, 9, -0.5, 0.14, 3, 'wide', 1.0, 0.9, False, [(86, 108), (110, 88), (118, 52), (111, 14)]),
            (-3, 5, -0.2, -0.05, -3, 'wide', 1.0, 0.9, False, [(88, 108), (110, 78), (104, 30), (72, 2), (34, -10), (4, -6)]),
            (-7, 0, 0.7, -0.12, -3, 'wide', 0.85, 0.8, True, [(94, 108), (110, 78), (96, 36), (60, 16), (18, 24), (-14, 50), (-30, 80)]),
            (-6, 0, 0.5, -0.09, -2, 'open', 0.5, 0.7, True, [(94, 108), (112, 78), (100, 32), (66, 10), (26, 10), (-4, 30), (-18, 56)]),
            (-3, 1, 0.1, -0.03, -1, 'open', 0.2, 0.7, False, [(88, 108), (111, 84), (110, 40), (82, 8), (50, 0)]),
            (-1, 1, 0.0, 0.0, 0, 'open', 0.1, 0.7, False, [(86, 108), (107, 94), (114, 64), (101, 34)]),
        )[f]
        lip = paint_snarl(c, dx=dx, rise=rise, squash=sq, tilt=tilt, lock_dx=ldx, eye=eye, gape=gape, gap=gap, tail=tail, tail_front=front)
        if f == 4:
            for ox, oy, big in ((-6, 3, True), (5, 6, False), (-8, -9, False)):
                spark(c, lip[0] + ox, min(GY - 5, lip[1] + oy), big=big)
    elif state == 'hurt':
        k = (1.0, 0.8, 0.4, 0.1)[f]
        tail = [(86, 108), (102, 100), (111 - k, 84 + 4 * k), (108 - k, 62 + 10 * k)]
        paint_snarl(c, dx=5 * k, rise=1 + 3 * k, squash=0.5 * k, tilt=0.2 * k, lock_dx=4 * k, eye='shut', gape=0.6 * k, tail=tail)
    else:  # death: the lock springs open, the chains let go, and only loose links are left
        if f < 6:
            heap = (1.0, 0.95, 0.6, 0.35, 0.2, 0.14)[f]
            lock_at = (None, None, (60, 96, -0.12), (57, 110, -0.22), (56, GY - 1, -0.1), (56, GY - 1, -0.1))[f]
            paint_snarl(c, dx=2, rise=(3, 5, 0, 0, 0, 0)[f], tilt=0.1, eye='shut', gape=(0.7, 0.5, 0.3, 0.15, 0.1, 0.1)[f], pop=(0.3, 1, 1, 1, 1, 1)[f],
                        heap=heap, lock_at=lock_at, tail=[(86, 108), (104, 104), (113, 96), (112, 84 + 6 * f)],
                        burst=(f - 1) / 4 if f >= 2 else None)
        c.outline()
        if f >= 6:
            loose_links(c, 64, GY - 24, 1.0, salt=3)
        if f >= 5:
            poof(c, 60, GY - 18, (f - 5 + 0.7) / 3, 1.4, salt=8)
        c.outline()
        return c.image(*SNARL_CELL)
    c.outline()
    im = c.image(*SNARL_CELL)
    return flash(im, 0.55) if state == 'hurt' and f == 0 else im


# ══════════════════════════════════════════════════════════════════════════════════════════════

FOES = {
    'hissling': hissling_frame,
    'serpent': serpent_frame,
    'storm-cloud': storm_cloud_frame,
    'squall': squall_frame,
    'gust': gust_frame,
    'tempest': tempest_frame,
    'wave': wave_frames(SEA, 1.0, GX + 5, False, 1.0),
    'flood-surge': wave_frames(SURGE, 1.5, GX - 2, True, 0.75),
    'grabsack': grabsack_frame,
    'pecking-crow': crow_frame,
    'empty-basket': basket_frame,
    'stone-golem': golem_frame,
    'chain-snarl': snarl_frame,
}


# Foes painted in a bigger cell than 128px.
CELLS = {'chain-snarl': SNARL_CELL[0]}
# Second sheets, for foes with a heavy attack: heavy(state, f) from their own files.
HEAVIES: dict = {}
# Third sheets, of extra moves: {row: paint(f)}.
EXTRAS: dict = {}


def load_foes() -> None:
    """Adds the foes that have a file of their own: `frame(state, f)`, and `CELL` if not 128px."""
    for path in sorted((Path(__file__).resolve().parent / 'foes').glob('*.py')):
        spec = importlib.util.spec_from_file_location(f'foe_{path.stem}', path)
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        name = path.stem.replace('_', '-')
        FOES[name] = bursting(module.frame, name)
        if hasattr(module, 'CELL'):
            CELLS[name] = module.CELL
        if hasattr(module, 'heavy'):
            HEAVIES[name] = module.heavy
        if hasattr(module, 'EXTRAS'):
            EXTRAS[name] = module.EXTRAS


def bursting(paint, name: str):
    """The foe's painter with the shared death in place of any of its own."""
    dying: list = []

    def frame(state: str, f: int) -> Image.Image:
        if state != 'death':
            return paint(state, f)
        if not dying:
            dying.extend(burst_death.burst(paint('hurt', burst_death.WINCE), burst_death.KINDS[name], name, crisp=True))
        return dying[f]

    return frame


def sheet_for(name: str) -> Image.Image:
    w = h = CELLS.get(name, W) * foe_engine.SCALE
    sheet = Image.new('RGBA', (w * COLS, h * len(ROWS)), (0, 0, 0, 0))
    for r, state in enumerate(ROWS):
        for f in range(FRAMES[state]):
            sheet.paste(FOES[name](state, f), (f * w, r * h))
    return sheet


def heavy_sheet_for(name: str) -> Image.Image:
    w = (CELLS.get(name, W) + HEAVY_ROOM) * foe_engine.SCALE
    sheet = Image.new('RGBA', (w * COLS, w * len(HEAVY_ROWS)), (0, 0, 0, 0))
    for r, state in enumerate(HEAVY_ROWS):
        for f in range(COLS):
            sheet.paste(HEAVIES[name](state, f), (f * w, r * w))
    return sheet


def extra_sheet_for(name: str) -> Image.Image:
    w = CELLS.get(name, W) * foe_engine.SCALE
    sheet = Image.new('RGBA', (w * COLS, w * len(EXTRA_ROWS)), (0, 0, 0, 0))
    for state, paint in EXTRAS[name].items():
        for f in range(COLS):
            sheet.paste(paint(f), (f * w, EXTRA_ROWS.index(state) * w))
    return sheet


def main() -> None:
    load_foes()
    ap = argparse.ArgumentParser()
    ap.add_argument('names', nargs='*', help=f'which to paint (default all): {", ".join(FOES)}')
    ap.add_argument('--preview', action='store_true')
    ap.add_argument('--out', help='write the sheets into this folder instead of art/foe-guides')
    ap.add_argument('--scale', type=int, default=1, help='paint at this many fine pixels per native pixel (a finer guide; '
                    'tried on storm-cloud only)')
    args = ap.parse_args()
    if args.scale > 1 and not args.out:
        ap.error('--scale needs --out (not the 1x guide)')
    foe_engine.SCALE = args.scale
    out_dir = Path(args.out).resolve() if args.out else OUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    sheets = []
    for name in args.names or list(FOES):
        sheets.append((name, sheet_for(name)))
        if name in HEAVIES:
            sheets.append((f'{name}-heavy', heavy_sheet_for(name)))
        if name in EXTRAS:
            sheets.append((f'{name}-extra', extra_sheet_for(name)))
    for name, sheet in sheets:
        out = out_dir / f'{name}.png'
        sheet.save(out, optimize=True)
        colours = {c for c in sheet.getdata() if c[3] > 0}
        shown = out.relative_to(ROOT) if out.is_relative_to(ROOT) else out
        print(f'wrote {shown} ({sheet.width}x{sheet.height}, {len(colours)} colours)')
        if args.preview:
            bg = Image.new('RGBA', sheet.size, (126, 134, 150, 255))
            bg.alpha_composite(sheet)
            PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
            pv = PREVIEW_DIR / (f'{name}.png' if args.scale == 1 else f'{name}@{args.scale}x.png')
            zoom = max(1, 4 // args.scale)
            bg.resize((bg.width * zoom, bg.height * zoom), Image.NEAREST).save(pv)
            print(f'wrote {pv.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
