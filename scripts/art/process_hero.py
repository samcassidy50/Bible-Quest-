#!/usr/bin/env python3
"""
Turns the AI-drafted hero strips in art/hero-raw/ into the hero's sprite sheets.

    python3 scripts/art/process_hero.py            # writes the sheet + metadata
    python3 scripts/art/process_hero.py --preview  # also writes art/hero-preview.png
    python3 scripts/art/process_hero.py --hero girl --preview   # the girl hero (art/hero-girl-raw/)

Steps per strip: key out the magenta background, find each frame (splitting frames that
touch), shrink to the native pixel size with a box filter, cut stray specks, then reduce
every frame to one shared palette so the art snaps back to crisp, flat pixels.
All frames are packed into equal cells with the feet on one baseline, so the game can
anchor every frame at the same origin.

Needs Pillow (pip install pillow). Outputs:
  src/assets/hero/hero.png      sprite sheet (cells in a grid, row-major)
  src/core/anim/heroSheet.ts    frame names → indices, cell size and origin
For the girl (--hero girl): src/assets/hero/hero-girl.png and src/core/anim/heroGirlSheet.ts.
The game draws the smooth sheet: src/assets/hero/hero-smooth.png (girl: hero-girl-smooth.png),
the same frames shrunk only to 3× native size and never snapped to the palette (ChatGPT's own
shading, soft edges). Its cells are exactly 3× the pixel sheet's. The pixel sheet is still built:
it sets the layout (cells, origin, frame placement), the blade glow is painted on it
(paint_blade_glow.py), and `?heroArt=pixel` shows it on the dev server for comparison.
Her sheet has exactly the boy's frames in the boy's order, so every clip works for both; frames
without art yet borrow another of her frames (GIRL_FALLBACKS).
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'art' / 'hero-raw'
OUT_PNG = ROOT / 'src' / 'assets' / 'hero' / 'hero.png'
OUT_TS = ROOT / 'src' / 'core' / 'anim' / 'heroSheet.ts'
PREVIEW = ROOT / 'art' / 'hero-preview.png'

# Height of the standing hero (idle frame) in native pixels.
NATIVE_HEIGHT = 64
# Idle strip: standing hero is this tall in source pixels; everything is scaled relative to it.
IDLE_SOURCE_HEIGHT = 516
PALETTE_SIZE = 32
# Extra palette slots for the girl's olive tunic (is_olive): her orange hair and red cape fill
# the shared palette, so without them the green snaps to tan. 0 for the boy.
TUNIC_COLOURS = 0
STEEL = 'blue'  # sword palette: 'blue' (boy) or 'grey' (girl), see is_steel
MIN_SPECK = 6  # connected pieces smaller than this (native px) are dropped
# How frames shrink to native size: 'mode' (most common colour per pixel: crisp pixel art) or
# 'box' (average of the patch: smoother, but blends lines and colours together).
SHRINK = 'box'
MODE_COLOURS = 48  # colours each frame is grouped into before picking the most common per pixel
OUTLINE = False  # darken the figure's edge into a 1 px outline (see outline())
# Palette the 'mode' shrink picks from (source_palette()); None = each frame groups its own colours.
MODE_PALETTE: Image.Image | None = None
COLUMNS = 8
# Smooth sheet pixels per native pixel (the game draws the hero at 3×, so 1:1 on screen).
SMOOTH_FACTOR = 3
OUT_SMOOTH = ROOT / 'src' / 'assets' / 'hero' / 'hero-smooth.png'


@dataclass
class Strip:
    file: str
    # Frame names in order. None = present in the strip but not used by the game.
    names: list[str | None]
    # Hero size in this strip relative to the idle strip (measured from body and skin area).
    rel_scale: float
    # How frames line up sideways: 'feet' (centre of the lowest rows) or 'body' (upper body).
    # Use 'body' for cycles where the planted foot swaps each step (run), or the hero lurches.
    anchor: str = 'feet'
    # Optional lean per frame: native pixels the top of the head shifts sideways (negative =
    # back, away from the foe), easing to none at the feet. Adds sway to a strip drawn standing
    # still; the feet stay planted.
    lean: list[int] | None = None
    # Optional bob per frame: native pixels the head sits below its average height (negative =
    # higher). Frames are then placed by their head, not by where they were drawn, so a run whose
    # frames were drawn at uneven heights moves in a steady rhythm; the lowest foot is the ground.
    bob: list[int] | None = None


STRIPS = [
    # His idle was drawn standing still (only the cape moves), so it gets a gentle lean back
    # and forth, like the girl's idle has in her art.
    Strip('idle.webp', ['idle_0', 'idle_1', 'idle_2', 'idle_3'], 1.0, lean=[0, -2, -3, -1]),
    Strip(
        'run.webp',
        ['run_0', 'run_1', 'run_2', 'run_3', 'run_4', 'run_5', 'run_6', 'run_7'],
        0.48,
        anchor='body',
    ),
    Strip(
        'slash.webp',
        ['slash_0', 'slash_1', 'slash_2', 'slash_3', 'slash_4', 'slash_5'],
        0.51,
    ),
    Strip(
        'slash-powered.webp',
        ['power_0', 'power_1', 'power_2', 'power_3', 'power_4', 'power_5'],
        0.74,
    ),
    Strip('poses.webp', [None, 'walk', None, None, None], 0.82),
    Strip('thrust.webp', ['thrust'], 0.54),
    Strip('victory.webp', ['win_0', 'win_1', 'win_2', 'win_3', 'win_4'], 0.68),
    Strip('block.webp', ['block_0', 'block_1', 'block_2', 'block_3'], 0.70),
    Strip('cast.webp', ['cast_0', 'cast_1', 'cast_2', 'cast_3', 'cast_4'], 0.68),
    Strip('down.webp', ['down_0', 'down_1', 'down_2', 'down_3', 'down_4'], 0.68),
    Strip('hurt.webp', ['hurt_0', 'hurt_1', 'hurt_2'], 0.92),
    Strip('sling.webp', [f'sling_{i}' for i in range(6)], 0.73),
]


def is_bg(p: tuple[int, int, int]) -> bool:
    r, g, b = p
    return r > 170 and b > 170 and g < 110 and abs(r - b) < 60


def components(img: Image.Image) -> tuple[list[list[int]], int, int]:
    """Labels connected non-background regions on a half-resolution grid.
    Returns per-label [x0, y0, x1, y1, area] boxes (full-res units) and the label grid size."""
    w, h = img.size
    gw, gh = w // 2, h // 2
    px = img.load()
    fg = [[not is_bg(px[x * 2, y * 2]) for x in range(gw)] for y in range(gh)]
    label = [[-1] * gw for _ in range(gh)]
    boxes: list[list[int]] = []
    for sy in range(gh):
        for sx in range(gw):
            if not fg[sy][sx] or label[sy][sx] >= 0:
                continue
            n = len(boxes)
            box = [sx, sy, sx, sy, 0]
            stack = [(sx, sy)]
            label[sy][sx] = n
            while stack:
                x, y = stack.pop()
                box[0], box[1] = min(box[0], x), min(box[1], y)
                box[2], box[3] = max(box[2], x), max(box[3], y)
                box[4] += 1
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < gw and 0 <= ny < gh and fg[ny][nx] and label[ny][nx] < 0:
                        label[ny][nx] = n
                        stack.append((nx, ny))
            boxes.append(box)
    find_frames.label = label  # type: ignore[attr-defined]
    return [[b[0] * 2, b[1] * 2, b[2] * 2 + 2, b[3] * 2 + 2, b[4] * 4] for b in boxes], gw, gh


def find_frames(img: Image.Image, count: int) -> list[Image.Image]:
    """One full-size mask per frame, left to right. Large connected regions are frame bodies,
    small ones (motion lines, a sword tip drawn apart) join the nearest body. Bodies that
    really touch are split at the emptiest column near their middle."""
    boxes, gw, gh = components(img)
    label = find_frames.label  # type: ignore[attr-defined]
    biggest = max(b[4] for b in boxes)
    bodies = sorted((i for i, b in enumerate(boxes) if b[4] > biggest * 0.15), key=lambda i: boxes[i][0])
    groups: list[dict] = [{'labels': {i}, 'x0': boxes[i][0], 'x1': boxes[i][2], 'cut': None} for i in bodies]

    def split_widest() -> None:
        k = max(range(len(groups)), key=lambda j: groups[j]['x1'] - groups[j]['x0'])
        g = groups[k]
        a, b = g['x0'], g['x1']
        col = [sum(1 for y in range(gh) if label[y][x // 2] in g['labels']) for x in range(a, b, 2)]
        lo, hi = len(col) * 3 // 10, len(col) * 7 // 10
        cut = a + 2 * min(range(lo, hi), key=lambda i: col[i])
        groups[k : k + 1] = [
            {'labels': g['labels'], 'x0': a, 'x1': cut, 'cut': (None, cut)},
            {'labels': g['labels'], 'x0': cut, 'x1': b, 'cut': (cut, None)},
        ]

    while len(groups) < count:
        split_widest()
    if len(groups) != count:
        raise SystemExit(f'expected {count} frames, found {len(groups)}')

    # Attach small pieces (ignore pure noise) to the nearest body horizontally.
    for i, b in enumerate(boxes):
        if i in bodies or b[4] < 40:
            continue
        cx = (b[0] + b[2]) / 2
        g = min(groups, key=lambda g: 0 if g['x0'] <= cx <= g['x1'] else min(abs(cx - g['x0']), abs(cx - g['x1'])))
        g['labels'] = g['labels'] | {i}

    masks = []
    for g in groups:
        m = Image.new('L', (gw, gh), 0)
        mp = m.load()
        lo, hi = g['cut'] if g['cut'] else (None, None)
        for y in range(gh):
            row = label[y]
            for x in range(gw):
                if row[x] in g['labels'] and (lo is None or x * 2 >= lo) and (hi is None or x * 2 < hi):
                    mp[x, y] = 255
        masks.append(m.resize(img.size, Image.NEAREST))
    return masks


def shrink(img: Image.Image, mask: Image.Image, scale: float) -> tuple[Image.Image, Image.Image | None]:
    """Shrinks one frame to native size (SHRINK picks how), using only the frame's own pixels.
    Also the same frame at SMOOTH_FACTOR× native size (see smooth_frame)."""
    crop, mask = frame_source(img, mask)
    return shrink_frame(crop, mask, scale), smooth_frame(crop, mask, scale)


def smooth_frame(crop: Image.Image, mask: Image.Image, scale: float) -> Image.Image:
    """The frame at exactly SMOOTH_FACTOR× the native frame's size, averaged (premultiplied so
    magenta never bleeds in) with soft edges and no palette: how ChatGPT drew it, only smaller."""
    w, h = crop.size
    k = SMOOTH_FACTOR
    size = (max(1, round(w * scale)) * k, max(1, round(h * scale)) * k)
    black = Image.new('RGB', crop.size, (0, 0, 0))
    pre = Image.composite(crop, black, mask).resize(size, Image.LANCZOS)
    alpha = mask.resize(size, Image.LANCZOS)
    # Undo the premultiply: colour = average colour / coverage.
    pp, ap = pre.load(), alpha.load()
    out = Image.new('RGBA', size, (0, 0, 0, 0))
    op = out.load()
    for y in range(size[1]):
        for x in range(size[0]):
            a = ap[x, y]
            if a >= 8:
                r, g, b = pp[x, y]
                f = 255 / a
                r, g, b = min(255, round(r * f)), min(255, round(g * f)), min(255, round(b * f))
                # Faint magenta left in soft edges (too weak for despill): red and blue both
                # above green by about as much. Take that shared excess out; the heroes have no purple.
                spill = min(r, b) - g
                if spill > 0 and abs(r - b) < 90:
                    r, b = r - spill, b - spill
                op[x, y] = (r, g, b, a)
    return out


def frame_source(img: Image.Image, mask: Image.Image) -> tuple[Image.Image, Image.Image]:
    """The frame's columns of the strip and its mask, with background-coloured pixels inside the
    half-res mask edges dropped from the mask."""
    box = mask.getbbox()
    x0, x1 = box[0], box[2]
    crop = img.crop((x0, 0, x1, img.height))
    mask = mask.crop((x0, 0, x1, img.height))
    mp, cp = mask.load(), crop.load()
    w, h = crop.size
    for y in range(h):
        for x in range(w):
            if mp[x, y] and is_bg(cp[x, y]):
                mp[x, y] = 0
    return despill(crop), mask


def despill(img: Image.Image) -> Image.Image:
    """Takes the magenta background back out of edge pixels that were blended with it (the
    pink fringe round the outline): wherever red and blue both stand well above green in
    about equal measure, the shared excess is subtracted, so (80, 0, 80) turns back into
    the black outline it came from. The heroes have no purple, so nothing else changes."""
    r, g, b = img.convert('RGB').split()
    spill = ImageChops.subtract(ImageChops.darker(r, b), g)
    pink = ImageChops.multiply(
        spill.point(lambda v: 255 if v > 35 else 0),
        ImageChops.difference(r, b).point(lambda v: 255 if v < 90 else 0),
    )
    spill = ImageChops.multiply(spill, pink)
    return Image.merge('RGB', (ImageChops.subtract(r, spill), g, ImageChops.subtract(b, spill)))


def shrink_frame(crop: Image.Image, mask: Image.Image, scale: float) -> Image.Image:
    w, h = crop.size
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    mask_s = mask.resize((nw, nh), Image.BOX)
    solid = mask_s.point(lambda a: 255 if a >= 128 else 0)
    if SHRINK == 'box':
        # Each pixel is the average of its patch. Premultiply so magenta doesn't bleed into edges.
        black = Image.new('RGB', crop.size, (0, 0, 0))
        pre = Image.composite(crop, black, mask).resize((nw, nh), Image.BOX)
        out = Image.new('RGBA', (nw, nh), (0, 0, 0, 0))
        op, ps, ms = out.load(), pre.load(), mask_s.load()
        for y in range(nh):
            for x in range(nw):
                a = ms[x, y]
                if a >= 128:
                    r, g, b = ps[x, y]
                    k = 255 / a
                    op[x, y] = (min(255, round(r * k)), min(255, round(g * k)), min(255, round(b * k)), 255)
        return outline(drop_specks(out))
    # 'mode': each pixel takes the most common colour of its patch (colours grouped into
    # MODE_COLOURS first), so flat areas stay flat and lines never blend into in-between colours.
    if MODE_PALETTE is not None:
        q = crop.quantize(palette=MODE_PALETTE, dither=Image.Dither.NONE)
    else:
        q = crop.quantize(colors=MODE_COLOURS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    index = Image.frombytes('L', q.size, q.tobytes())
    best = Image.new('L', (nw, nh), 0)
    choice = Image.new('L', (nw, nh), 0)
    for _, c in index.getcolors(256) or []:
        lut = [255 if v == c else 0 for v in range(256)]
        count = ImageChops.multiply(index.point(lut), mask).resize((nw, nh), Image.BOX)
        more = ImageChops.subtract(count, best).point(lambda v: 255 if v else 0)
        choice.paste(c, mask=more)
        best = ImageChops.lighter(best, count)
    rgb = Image.frombytes('P', choice.size, choice.tobytes())
    rgb.putpalette(q.getpalette())
    out = rgb.convert('RGBA')
    out.putalpha(solid)
    return outline(drop_specks(out))


def outline(img: Image.Image) -> Image.Image:
    """Darkens the figure's edge pixels into a 1 px outline, as pixel art has (the source's thin
    lines vanish when shrunk). Light steel stays bright so the blade still reads and glows."""
    if not OUTLINE:
        return img
    alpha = img.getchannel('A')
    edge = ImageChops.subtract(alpha, alpha.filter(ImageFilter.MinFilter(3)))
    _, sat, val = img.convert('RGB').convert('HSV').split()
    steel = ImageChops.multiply(sat.point(lambda v: 255 if v < 70 else 0), val.point(lambda v: 255 if v > 150 else 0))
    edge = ImageChops.subtract(edge, steel)
    dark = img.point(lambda v: round(v * 0.33))
    dark.putalpha(alpha)
    out = img.copy()
    out.paste(dark, mask=edge)
    return out


def drop_specks(img: Image.Image) -> Image.Image:
    w, h = img.size
    px = img.load()
    seen = [[False] * w for _ in range(h)]
    for sy in range(h):
        for sx in range(w):
            if seen[sy][sx] or px[sx, sy][3] == 0:
                continue
            stack, part = [(sx, sy)], []
            seen[sy][sx] = True
            while stack:
                x, y = stack.pop()
                part.append((x, y))
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx] and px[nx, ny][3]:
                        seen[ny][nx] = True
                        stack.append((nx, ny))
            if len(part) < MIN_SPECK:
                for x, y in part:
                    px[x, y] = (0, 0, 0, 0)
    return img


def opaque_bounds(img: Image.Image) -> tuple[int, int, int, int]:
    box = img.getbbox()
    if not box:
        raise SystemExit('empty frame')
    return box


def without_blade(img: Image.Image) -> Image.Image:
    """The frame's alpha with the sword blade (steel pixels and 2 px round them, its outline)
    cleared, so a blade held low is never taken for the feet or the ground."""
    alpha = img.getchannel('A')
    steel = Image.new('L', img.size, 0)
    sp, px = steel.load(), img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            if p[3] and is_steel(p[:3]):
                sp[x, y] = 255
    body = ImageChops.subtract(alpha, steel.filter(ImageFilter.MaxFilter(5)))
    return body if body.getbbox() else alpha


def feet_bottom(img: Image.Image) -> int:
    """Lowest row of the hero's body (not the sword)."""
    return without_blade(img).getbbox()[3]


def feet_anchor_x(img: Image.Image) -> int:
    """Horizontal centre of the lowest rows of the body (the feet), used to line frames up."""
    w, h = img.size
    body = without_blade(img)
    px = body.load()
    bottom = body.getbbox()[3]
    band = max(3, NATIVE_HEIGHT // 10)
    xs = [x for y in range(bottom - band, bottom) for x in range(w) if px[x, y]]
    return round((min(xs) + max(xs)) / 2)


def body_anchor_x(img: Image.Image) -> float:
    """Mean column of the upper body (top 60% of the frame): steadier than the feet in a run."""
    w, _ = img.size
    px = img.load()
    _, top, _, bottom = opaque_bounds(img)
    rows = range(top, top + round((bottom - top) * 0.6))
    xs = [x for y in rows for x in range(w) if px[x, y][3]]
    return sum(xs) / len(xs)


def lean(img: Image.Image, shift: int, k: int = 1) -> Image.Image:
    """Shears a frame sideways: the top row moves `shift` px, easing row by row to 0 at the feet.
    Whole-pixel row shifts keep the art crisp. Pads both sides so nothing is cut off.
    k = pixels per native pixel (the smooth frame: shift and pad are k× too)."""
    if not shift:
        return img
    shift *= k
    w, h = img.size
    _, top, _, bottom = opaque_bounds(img)
    pad = abs(shift)
    out = Image.new('RGBA', (w + 2 * pad, h), (0, 0, 0, 0))
    for y in range(h):
        t = (bottom - 1 - y) / max(1, bottom - 1 - top)
        dx = round(shift * min(1.0, max(0.0, t)))
        out.paste(img.crop((0, y, w, y + 1)), (pad + dx, y))
    return out


def strip_anchors(strip: Strip, imgs: list[Image.Image]) -> list[int]:
    """Sideways anchor per frame. 'body' strips line up on the upper body, shifted so the strip
    sits where its feet would put it on average (no jump when switching from idle)."""
    feet = [feet_anchor_x(img) for img in imgs]
    if strip.anchor == 'feet':
        return feet
    body = [body_anchor_x(img) for img in imgs]
    offset = sum(f - b for f, b in zip(feet, body)) / len(imgs)
    return [round(b + offset) for b in body]


def bob_grounds(imgs: list[Image.Image], bob: list[int]) -> list[int]:
    """Baseline row per frame so each head top sits `bob[i]` px below a shared height, with the
    lowest foot of the strip on the ground."""
    if len(bob) != len(imgs):
        raise SystemExit(f'bob has {len(bob)} entries for {len(imgs)} frames')
    tops = [opaque_bounds(img)[1] for img in imgs]
    bottoms = [opaque_bounds(img)[3] for img in imgs]
    # Head top relative to the ground: top - ground = head + bob, and no foot below the ground.
    head = -max(b - t + d for t, b, d in zip(tops, bottoms, bob))
    return [t - head - d for t, d in zip(tops, bob)]


@dataclass
class Frame:
    name: str
    img: Image.Image
    anchor_x: int
    ground_y: int  # baseline row inside img (feet of a standing frame)
    smooth: Image.Image | None = None  # the frame at SMOOTH_FACTOR× (same placement)


def load_frames() -> list[Frame]:
    base = NATIVE_HEIGHT / IDLE_SOURCE_HEIGHT
    frames: list[Frame] = []
    for strip in STRIPS:
        src = Image.open(RAW / strip.file).convert('RGB')
        scale = base / strip.rel_scale
        masks = find_frames(src, len(strip.names))
        # Ground line of the strip = lowest opaque row of any frame, so jumps keep their height.
        pairs = [shrink(src, m, scale) for m in masks]
        shrunk = [n for n, _ in pairs]
        smooth = [s for _, s in pairs]
        if strip.lean:
            shrunk = [lean(img, s) for img, s in zip(shrunk, strip.lean)]
            smooth = [lean(img, s, SMOOTH_FACTOR) if img else None for img, s in zip(smooth, strip.lean)]
        grounds = bob_grounds(shrunk, strip.bob) if strip.bob else None
        # The lowest foot of the strip is the ground (a sword held below the feet does not count).
        ground = max(feet_bottom(s) for s in shrunk)
        anchors = strip_anchors(strip, shrunk)
        for i, (name, img, anchor_x) in enumerate(zip(strip.names, shrunk, anchors)):
            if name:
                frames.append(Frame(name, img, anchor_x, grounds[i] if grounds else ground, smooth[i]))
    return frames


SWORD_COLOURS = 6  # palette slots kept for the steel-blue sword (its pixels are too few to win a slot)


def is_olive(p: tuple[int, int, int]) -> bool:
    """The girl's olive-green tunic (yellow-green, almost no blue; her hair and skin are redder)."""
    r, g, b = p
    return g >= 60 and g >= r * 0.85 and b <= g * 0.5


def is_steel(p: tuple[int, int, int]) -> bool:
    """Light blade pixels that get palette slots of their own: blue-grey for the boy; plain grey
    steel for the girl (--hero girl), so her blade never snaps to blue."""
    if STEEL == 'grey':
        return max(p) - min(p) <= 24 and sum(p) >= 420
    return p[2] >= p[0] + 15 and sum(p) >= 420


def shared_palette(frames: list[Frame]) -> Image.Image:
    """Median-cut palette over all opaque pixels of every frame, plus a few reserved for the sword."""
    pixels = [p[:3] for f in frames for p in f.img.getdata() if p[3]]
    side = int(len(pixels) ** 0.5) + 1
    sample = Image.new('RGB', (side, side))
    sample.putdata(pixels + [pixels[0]] * (side * side - len(pixels)))
    main = sample.quantize(colors=PALETTE_SIZE, method=Image.Quantize.MEDIANCUT)
    colours = main.getpalette()[: PALETTE_SIZE * 3]
    # Light, cool pixels (blue-grey steel) are the new sword; the cape is darker, skin and tunic warm.
    steel = [p for p in pixels if is_steel(p)]
    if len(steel) >= SWORD_COLOURS:
        s_side = int(len(steel) ** 0.5) + 1
        s_img = Image.new('RGB', (s_side, s_side))
        s_img.putdata(steel + [steel[0]] * (s_side * s_side - len(steel)))
        extra = s_img.quantize(colors=SWORD_COLOURS, method=Image.Quantize.MEDIANCUT)
        colours += extra.getpalette()[: SWORD_COLOURS * 3]
    olive = [p for p in pixels if is_olive(p)] if TUNIC_COLOURS else []
    if TUNIC_COLOURS and len(olive) >= TUNIC_COLOURS:
        o_side = int(len(olive) ** 0.5) + 1
        o_img = Image.new('RGB', (o_side, o_side))
        o_img.putdata(olive + [olive[0]] * (o_side * o_side - len(olive)))
        extra = o_img.quantize(colors=TUNIC_COLOURS, method=Image.Quantize.MEDIANCUT)
        colours += extra.getpalette()[: TUNIC_COLOURS * 3]
    pal = Image.new('P', (1, 1))
    pal.putpalette(colours + [0] * (768 - len(colours)))
    return pal


def source_palette(parts: list[tuple[Image.Image, Image.Image]]) -> Image.Image:
    """The shared palette (shared_palette) taken from ChatGPT's own colours rather than shrunk
    ones, so averaging never invents in-between colours. parts = (crop, mask) per frame."""

    class Sample:
        def __init__(self, img: Image.Image):
            self.img = img

    samples = []
    for crop, mask in parts:
        size = (max(1, crop.width // 4), max(1, crop.height // 4))
        img = crop.resize(size, Image.NEAREST).convert('RGBA')
        img.putalpha(mask.resize(size, Image.NEAREST))
        samples.append(Sample(img))
    return shared_palette(samples)  # type: ignore[arg-type]


def snap_to_palette(img: Image.Image, pal: Image.Image) -> Image.Image:
    alpha = img.getchannel('A')
    rgb = img.convert('RGB').quantize(palette=pal, dither=Image.Dither.NONE).convert('RGB')
    rgb.putalpha(alpha.point(lambda a: 255 if a else 0))
    return rgb


def pack(frames: list[Frame]) -> tuple[Image.Image, int, int, int, int]:
    left = max(f.anchor_x - opaque_bounds(f.img)[0] for f in frames)
    right = max(opaque_bounds(f.img)[2] - f.anchor_x for f in frames)
    up = max(f.ground_y - opaque_bounds(f.img)[1] for f in frames)
    down = max(opaque_bounds(f.img)[3] - f.ground_y for f in frames)
    half = max(left, right) + 1
    cell_w, cell_h = half * 2, up + max(0, down) + 1
    origin_x, origin_y = half, up
    rows = (len(frames) + COLUMNS - 1) // COLUMNS
    sheet = Image.new('RGBA', (cell_w * COLUMNS, cell_h * rows), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        cx, cy = (i % COLUMNS) * cell_w, (i // COLUMNS) * cell_h
        sheet.alpha_composite(f.img, (cx + origin_x - f.anchor_x, cy + origin_y - f.ground_y))
    return sheet, cell_w, cell_h, origin_x, origin_y


def pack_smooth(frames: list[Frame], cell_w: int, cell_h: int, ox: int, oy: int) -> Image.Image:
    """The smooth sheet: every cell, offset and frame exactly SMOOTH_FACTOR× the pixel sheet's."""
    k = SMOOTH_FACTOR
    rows = (len(frames) + COLUMNS - 1) // COLUMNS
    sheet = Image.new('RGBA', (cell_w * COLUMNS * k, cell_h * rows * k), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        cx, cy = (i % COLUMNS) * cell_w, (i // COLUMNS) * cell_h
        x, y = (cx + ox - f.anchor_x) * k, (cy + oy - f.ground_y) * k
        # Only the cell's own area (the frame image is the strip's full height, and soft edges
        # the pixel frame dropped as specks may reach past the cell).
        dx, dy = x - cx * k, y - cy * k
        sheet.paste(f.smooth.crop((-dx, -dy, -dx + cell_w * k, -dy + cell_h * k)), (cx * k, cy * k))
    return sheet


def write_ts(frames: list[Frame], cell_w: int, cell_h: int, ox: int, oy: int) -> None:
    names = '\n'.join(f'  {f.name}: {i},' for i, f in enumerate(frames))
    OUT_TS.write_text(
        f"""// Generated by scripts/art/process_hero.py from art/hero-raw/. Do not edit by hand.

/** Hero sprite sheet layout: equal cells, row-major, feet of every frame at (originX, originY). */
export const HERO_SHEET = {{
  frameWidth: {cell_w},
  frameHeight: {cell_h},
  originX: {ox},
  originY: {oy},
  /** Height of the standing hero in native pixels. */
  standingHeight: {NATIVE_HEIGHT},
}} as const;

export const HERO_FRAMES = {{
{names}
}} as const;

export type HeroFrame = keyof typeof HERO_FRAMES;
""",
        newline='\n',
    )


def write_preview(sheet: Image.Image, cell_w: int, cell_h: int, oy: int, n: int) -> None:
    zoom = 4
    bg = Image.new('RGBA', sheet.size, (60, 52, 90, 255))
    rows = (n + COLUMNS - 1) // COLUMNS
    line = bg.load()
    for r in range(rows):
        for x in range(sheet.width):
            line[x, r * cell_h + oy] = (120, 90, 60, 255)
    bg.alpha_composite(sheet)
    bg.resize((sheet.width * zoom, sheet.height * zoom), Image.NEAREST).save(PREVIEW)


# The girl hero (--hero girl): her strips and their size relative to her idle strip.
GIRL_IDLE_SOURCE_HEIGHT = 536
GIRL_STRIPS = [
    Strip('idle.png', ['idle_0', 'idle_1', 'idle_2', 'idle_3'], 1.0),
    # Her run frames were drawn at uneven heights (feet slid up and down while planted), so they
    # are placed by the head on the boy's rhythm: down as a foot plants (1, 5), up mid-stride (3, 7).
    Strip(
        'run.png',
        [f'run_{i}' for i in range(8)],
        0.45,
        anchor='body',
        bob=[0, 2, 0, -2, 0, 2, 0, -2],
    ),
    Strip('slash.png', [f'slash_{i}' for i in range(6)], 0.53),
    Strip('slash-powered.png', [f'power_{i}' for i in range(6)], 0.57),
    Strip('victory.png', [f'win_{i}' for i in range(5)], 0.66),
    Strip('cast.png', [f'cast_{i}' for i in range(5)], 0.60),
    Strip('block.png', [f'block_{i}' for i in range(4)], 0.74),
    Strip('hurt.png', ['hurt_0', 'hurt_1', 'hurt_2'], 0.85),
    Strip('poses.png', ['walk', 'thrust'], 1.10),
    Strip('down.png', [f'down_{i}' for i in range(5)], 0.66),
    Strip('sling.webp', [f'sling_{i}' for i in range(6)], 0.69),
]
# Frames she has no art for yet → one of her frames to show instead (placeholders). None now.
GIRL_FALLBACKS: dict[str, str] = {}


def boy_frame_order() -> list[str]:
    return [n for strip in STRIPS for n in strip.names if n]


def use_girl() -> None:
    """Points the script at the girl's strips and outputs."""
    global RAW, OUT_PNG, OUT_SMOOTH, OUT_TS, PREVIEW, IDLE_SOURCE_HEIGHT, STRIPS, STEEL, TUNIC_COLOURS
    order = boy_frame_order()
    RAW = ROOT / 'art' / 'hero-girl-raw'
    OUT_PNG = ROOT / 'src' / 'assets' / 'hero' / 'hero-girl.png'
    OUT_SMOOTH = ROOT / 'src' / 'assets' / 'hero' / 'hero-girl-smooth.png'
    OUT_TS = ROOT / 'src' / 'core' / 'anim' / 'heroGirlSheet.ts'
    PREVIEW = ROOT / 'art' / 'hero-girl-preview.png'
    IDLE_SOURCE_HEIGHT = GIRL_IDLE_SOURCE_HEIGHT
    STRIPS = GIRL_STRIPS
    STEEL = 'grey'
    TUNIC_COLOURS = 5
    use_girl.order = order  # type: ignore[attr-defined]


def in_boy_order(frames: list[Frame], order: list[str]) -> list[Frame]:
    by_name = {f.name: f for f in frames}
    out = []
    for name in order:
        src = by_name.get(name) or by_name.get(GIRL_FALLBACKS.get(name, ''))
        if src is None:
            raise SystemExit(f'girl hero: no frame or fallback for {name}')
        out.append(Frame(name, src.img, src.anchor_x, src.ground_y, src.smooth))
    return out


def write_girl_ts(n: int, cell_w: int, cell_h: int, ox: int, oy: int) -> None:
    OUT_TS.write_text(
        f"""// Generated by scripts/art/process_hero.py --hero girl from art/hero-girl-raw/. Do not edit by hand.

/**
 * Girl hero sprite sheet layout. Same frames in the same order as HERO_FRAMES (heroSheet.ts),
 * so every hero clip plays on either sheet; feet of every frame at (originX, originY).
 */
export const HERO_GIRL_SHEET = {{
  frameWidth: {cell_w},
  frameHeight: {cell_h},
  originX: {ox},
  originY: {oy},
  /** Height of the standing hero in native pixels. */
  standingHeight: {NATIVE_HEIGHT},
  frameCount: {n},
}} as const;
""",
        newline='\n',
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--preview', action='store_true')
    ap.add_argument('--hero', choices=['boy', 'girl'], default='boy')
    args = ap.parse_args()
    girl = args.hero == 'girl'
    if girl:
        use_girl()
    frames = load_frames()
    if girl:
        frames = in_boy_order(frames, use_girl.order)  # type: ignore[attr-defined]
    pal = shared_palette(frames)
    for f in frames:
        f.img = snap_to_palette(f.img, pal)
    sheet, cw, ch, ox, oy = pack(frames)
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT_PNG, optimize=True)
    if girl:
        write_girl_ts(len(frames), cw, ch, ox, oy)
    else:
        write_ts(frames, cw, ch, ox, oy)
    if args.preview:
        write_preview(sheet, cw, ch, oy, len(frames))
    pack_smooth(frames, cw, ch, ox, oy).save(OUT_SMOOTH, optimize=True)
    print(f'{len(frames)} frames, cell {cw}x{ch}, sheet {sheet.width}x{sheet.height}', file=sys.stderr)


if __name__ == '__main__':
    main()
