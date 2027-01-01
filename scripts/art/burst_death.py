#!/usr/bin/env python3
"""
The death every foe shares: it winces, shakes loose bits of what it is made of, bursts into them, and
they drift up and away. Built in code from the foe's own art, so it needs no new drawing. Needs Pillow.

    python scripts/art/burst_death.py [name…]    # rewrites the death row of src/assets/foes/<name>-smooth.png
    python scripts/art/burst_death.py --out DIR  # writes the sheets there instead

Only the death row changes. It is made from the third hurt frame (the wince, after the white flash), so running it again
gives the same result; run it after building a foe's smooth sheet. The wisps and the squall were drawn
with this death and are not in KINDS. paint_foes.py gives the guides of new foes the same death.
"""

from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
FOES = ROOT / 'src' / 'assets' / 'foes'
FRAMES = 8
WINCE = 2  # the hurt frame it starts from

# What each foe breaks into (the shapes are in `bit`).
KINDS = {
    'chain-snarl': 'ring',
    'deluge': 'drop',
    'empty-basket': 'sliver',
    'famine-cow': 'puff',
    'fire-spirit': 'flame',
    'grabsack': 'coin',
    'grain-scarab': 'drop',
    'gust': 'puff',
    'hissling': 'puff',
    'pecking-crow': 'feather',
    'rock-rhino': 'rock',
    'slime-blue': 'drop',
    'slime-lava': 'rock',
    'stone-golem': 'rock',
    'thorn-plant': 'leaf',
    'thunder-cloud': 'puff',
    'viper': 'puff',
    'wave': 'drop',
    'whirlwind': 'puff',
    # New foes, still guides (docs/john-new-monsters.md, docs/new-foes-plan.md).
    'babble-imp': 'puff',
    'boiling-pot': 'rock',
    'brick-golem': 'brick',
    'cling-octopus': 'puff',
    'creeping-dark': 'puff',
    'crowned-serpent': 'puff',
    'dazzle-trap': 'leaf',
    'dither-crab': 'rock',
    'envy-chameleon': 'puff',
    'fret-hare': 'rope',
    'frost-hedgehog': 'rock',
    'grudge-snail': 'rock',
    'hollow-pelican': 'feather',
    'lamp-moth': 'page',
    'lonely-blanket': 'page',
    'many-eyed-cloud': 'puff',
    'murk': 'puff',
    'painted-mask': 'rock',
    'puffer-toad': 'puff',
    'shiverling': 'puff',
    'slammed-door': 'sliver',
    'slump': 'puff',
    'stubborn-mule': 'puff',
    'tangled-knot': 'rope',
    'yawning-sloth': 'puff',
}
# How much longer than wide each shape is.
LONG = {'leaf': 1.9, 'feather': 2.6, 'sliver': 3.0, 'flame': 1.6, 'page': 1.3, 'rope': 2.4, 'brick': 1.7}
SS = 3  # drawn this many times bigger, then reduced


def shade(c: tuple, k: float) -> tuple:
    """Lighter (k > 0) or darker (k < 0)."""
    to = 255 if k > 0 else 0
    return tuple(round(v + (to - v) * abs(k)) for v in c[:3])


def outline_of(kind: str, r: float, rng: random.Random) -> Image.Image:
    """The shape as a mask, `r` its half width, lying along x."""
    long = LONG.get(kind, 1.0)
    w, h = r * long, r
    n = math.ceil(max(w, h) * 1.5) + 2
    im = Image.new('L', (2 * n, 2 * n), 0)
    d = ImageDraw.Draw(im)

    def disc(x: float, y: float, q: float, fill: int = 255) -> None:
        d.ellipse((n + x - q, n + y - q, n + x + q, n + y + q), fill=fill)

    def shape(pts: list) -> None:
        d.polygon([(n + x, n + y) for x, y in pts], fill=255)

    if kind == 'puff':
        disc(0, 0, r * 0.7)
        lobes = rng.choice((5, 6))
        for i in range(lobes):
            a = (i + rng.uniform(-0.2, 0.2)) / lobes * math.tau
            disc(math.cos(a) * r * 0.52, math.sin(a) * r * 0.46, r * rng.uniform(0.4, 0.55))
    elif kind == 'rock':
        k = rng.choice((5, 6, 7))
        shape([(math.cos(a) * r * q, math.sin(a) * r * q * 0.9) for a, q in ((i / k * math.tau + rng.uniform(-0.2, 0.2), rng.uniform(0.78, 1.05)) for i in range(k))])
    elif kind in ('leaf', 'feather', 'flame'):
        top = [(w * math.cos(math.pi * i / 16), h * math.sin(math.pi * i / 16) ** (1.5 if kind == 'leaf' else 1)) for i in range(17)]
        if kind == 'flame':  # round at one end, pointed at the other
            top = [(x, y * (1 if x < 0 else 1 - x / w)) for x, y in top]
        shape(top + [(x, -y) for x, y in reversed(top)])
    elif kind == 'rope':
        d.line((n - w * 0.7, n, n + w * 0.7, n), fill=255, width=round(1.5 * h))
        disc(-w * 0.7, 0, h * 0.75)
        disc(w * 0.7, 0, h * 0.75)
    elif kind == 'sliver':
        shape([(-w, -h * 0.75), (w * 0.9, -h), (w, h * 0.8), (-w * 0.92, h)])
    elif kind == 'brick':
        shape([(-w, -h * 0.92), (w * 0.96, -h), (w, h * 0.94), (-w * 0.95, h)])
    elif kind == 'page':
        shape([(-w, -h * 0.9), (w * 0.55, -h), (w, -h * 0.5), (w * 0.92, h), (-w * 0.95, h * 0.85)])
    elif kind == 'ring':
        disc(0, 0, r)
        disc(0, 0, r * 0.46, 0)
    else:  # drop, coin
        disc(0, 0, r * 0.95)
    return im


def bit(kind: str, r: float, angle: float, color: tuple, line: float, crisp: bool, rng: random.Random) -> Image.Image:
    """One shaded, outlined bit, `r` its half width in sheet pixels, lit from the upper left."""
    R = r * SS
    mask = outline_of(kind, R, rng).rotate(math.degrees(angle), Image.BICUBIC)
    pad = math.ceil(line * SS) + 2
    full = Image.new('L', (mask.width + 2 * pad, mask.height + 2 * pad), 0)
    full.paste(mask, (pad, pad))
    mask = full
    # Grow the shape for its outline.
    grown = mask.filter(ImageFilter.MaxFilter(2 * max(1, round(line * SS)) + 1))

    def lit(shift: float, blur: float) -> Image.Image:
        inner = ImageChops.offset(mask, round(shift * R), round(shift * R))
        out = ImageChops.subtract(mask, inner)
        return out if crisp else ImageChops.multiply(out.filter(ImageFilter.GaussianBlur(blur * R)), mask)

    im = Image.new('RGBA', mask.size, (*shade(color, -0.68), 0))
    im.putalpha(grown)
    im.paste(shade(color, 0.04), (0, 0), mask)
    thin = 0.4 if kind == 'page' else 1  # cloth and paper are flat
    im.paste(shade(color, -0.32), (0, 0), lit(-0.34 * thin, 0.16 * thin))
    im.paste(shade(color, 0.42), (0, 0), lit(0.3 * thin, 0.12 * thin))
    if kind == 'rope':  # its twist
        c, s, m = math.cos(-angle), math.sin(-angle), im.width / 2
        twist = Image.new('L', im.size, 0)
        d = ImageDraw.Draw(twist)
        for i in range(-3, 4):
            ends = [(m + c * u - s * v, im.height / 2 + s * u + c * v) for u, v in ((i * R * 0.62 - R * 0.35, -R), (i * R * 0.62 + R * 0.35, R))]
            d.line(ends, fill=255, width=max(1, round(R * 0.16)))
        im.paste(shade(color, -0.45), (0, 0), ImageChops.multiply(twist, mask))
    elif kind in ('leaf', 'feather', 'sliver'):  # a line down its middle
        c, s = math.cos(-angle), math.sin(-angle)
        m, q = im.width / 2, R * LONG[kind] * 0.75
        ImageDraw.Draw(im).line((m - c * q, m - s * q, m + c * q, m + s * q), fill=(*shade(color, -0.4), 255), width=max(1, round(R * 0.13)))
    elif kind == 'drop':  # a wet shine
        m, q = im.width / 2 - R * 0.34, R * 0.2
        ImageDraw.Draw(im).ellipse((m - q, m - q, m + q, m + q), fill=(*shade(color, 0.85), 255))
    size = (max(1, round(im.width / SS)), max(1, round(im.height / SS)))
    if not crisp:
        # Premultiplied, so that no dark fringe creeps in.
        return im.convert('RGBa').resize(size, Image.LANCZOS).convert('RGBA')
    im = im.resize(size, Image.NEAREST)
    im.putalpha(im.getchannel('A').point(lambda v: 255 if v > 127 else 0))
    return im


def squash(im: Image.Image, foot: tuple, sx: float, sy: float, crisp: bool) -> Image.Image:
    """Scales a cell about a point."""
    fx, fy = foot
    m = (1 / sx, 0, fx - fx / sx, 0, 1 / sy, fy - fy / sy)
    if crisp:
        return im.transform(im.size, Image.AFFINE, m, Image.NEAREST)
    return im.convert('RGBa').transform(im.size, Image.AFFINE, m, Image.BICUBIC).convert('RGBA')


def main_part(alpha: Image.Image, step: int) -> list:
    """Points `step` apart on the foe's biggest piece, leaving out raindrops and sparks."""
    left = {(x, y) for y in range(0, alpha.height, step) for x in range(0, alpha.width, step) if alpha.getpixel((x, y))}
    best: list = []
    while left:
        todo = [min(left)]
        left.discard(todo[0])
        for x, y in todo:
            for q in ((x + step, y), (x - step, y), (x, y + step), (x, y - step)):
                if q in left:
                    left.discard(q)
                    todo.append(q)
        best = max(best, todo, key=len)
    return sorted(best)


def burst(body: Image.Image, kind: str, seed: str, crisp: bool = False) -> list:
    """The eight death frames of a foe, from one cell that shows it wincing."""
    rng = random.Random(seed)
    alpha = body.getchannel('A').point(lambda v: 255 if v > 150 else 0)
    W, H = body.size
    unit = max(1.0, W / 128)
    step = max(1, round(unit))
    inside = main_part(alpha, step)
    x0, x1 = min(x for x, _ in inside), max(x for x, _ in inside) + step
    y0, y1 = min(y for _, y in inside), max(y for _, y in inside) + step
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    big = math.sqrt(len(inside) / math.pi) * step  # the radius of a disc as big as the foe
    line = 1.0 if crisp else unit * 0.8
    # Colours are taken from the foe where each bit comes loose; averaged a little, outlines left out.
    soft = body.convert('RGBa').filter(ImageFilter.GaussianBlur(0 if crisp else unit * 1.2)).convert('RGBA')

    bright = sum(sum(soft.getpixel(q)[:3]) for q in inside) / len(inside)
    bits: list = []
    for i in range(34):
        # Of a few random spots, the one farthest from the bits so far: they cover the foe evenly.
        x, y = max(rng.sample(inside, min(12, len(inside))), key=lambda q: min((math.hypot(q[0] - b['x'], q[1] - b['y']) for b in bits), default=0))
        picks = [soft.getpixel((min(W - 1, max(0, int(x + rng.uniform(-1, 1) * big * 0.2))), min(H - 1, max(0, int(y + rng.uniform(-1, 1) * big * 0.2))))) for _ in range(15)]
        picks = sorted((p for p in picks if p[3] > 200), key=lambda p: sum(p[:3])) or [soft.getpixel((x, y))]
        mid = [sorted(p[k] for p in picks)[len(picks) // 2] for k in range(3)]
        c = min(picks, key=lambda p: sum(abs(p[k] - mid[k]) for k in range(3)))[:3]
        if sum(c) < bright * 0.55:  # an outline or a dark hollow: not a black blot
            c = shade(picks[-1], 0.1)
        r = big * (rng.uniform(0.24, 0.36) if i % 2 == 0 else rng.uniform(0.1, 0.18)) / LONG.get(kind, 1) ** 0.5
        # Where it drifts to, kept inside the cell.
        a = math.atan2(y - cy, x - cx) + rng.uniform(-0.6, 0.6)
        far = big * rng.uniform(0.1, 1.2)
        dx, dy = math.cos(a) * far * 1.2, math.sin(a) * far * 0.8
        m = r * LONG.get(kind, 1) * 0.6 + 2
        fit = min(1.0, max(0.0, ((W - m if dx > 0 else m) - x) / dx) if dx else 1, max(0.0, ((H - m if dy > 0 else m) - y) / dy) if dy else 1)
        if fit < 1:
            fit *= rng.uniform(0.35, 1)
        bits.append({'x': x, 'y': y, 'dx': dx * fit, 'dy': dy * fit, 'c': c, 'r': r, 'turn': rng.uniform(0, math.tau), 'spin': rng.uniform(-0.5, 0.5),
                     'seed': rng.random(), 'edge': math.hypot((x - cx) / (x1 - x0), (y - cy) / (y1 - y0))})
    bits.sort(key=lambda b: -b['edge'])

    def draw(im: Image.Image, some: list, out: float, size: float, rise: float) -> None:
        for b in some:
            r = b['r'] * size
            if r < unit * 0.8:
                continue
            p = bit(kind, r, b['turn'] + b['spin'] * out * 3, b['c'], line, crisp, random.Random(b['seed']))
            x = b['x'] + b['dx'] * out - p.width / 2
            y = b['y'] + b['dy'] * out - rise * big - p.height / 2
            x = min(max(x, 1), W - 1 - p.width)  # nothing is cut off at the cell's edge
            y = min(max(y, 1), H - 1 - p.height)
            im.alpha_composite(p, (round(x), round(y)))

    foot = (cx, y1)
    frames = []
    for f in range(FRAMES):
        im = Image.new('RGBA', body.size, (0, 0, 0, 0))
        if f == 0:  # it winces
            draw(im, bits[:3], 0.5, 0.45, 0)
            im.alpha_composite(squash(body, foot, 1.03, 0.96, crisp))
        elif f == 1:  # the first bits come loose at its edges
            draw(im, bits[:9], 0.5, 0.6, 0.02)
            im.alpha_composite(body)
            draw(im, bits[3:7], 0.2, 0.55, 0)
        elif f == 2:  # it swells, coming apart
            draw(im, bits[:14], 0.55, 0.75, 0.04)
            im.alpha_composite(squash(body, foot, 0.97, 1.03, crisp))
            draw(im, bits[4:20], 0.16, 0.95, 0)
        elif f == 3:  # the burst: nothing but bits, still in its shape
            draw(im, sorted(bits, key=lambda b: b['r']), 0.2, 1.3, 0.02)
        else:
            k = f - 4
            some = [b for b in bits if b['seed'] > (0, 0.15, 0.35, 0.55)[k]]
            draw(im, some, (0.5, 0.75, 0.92, 1)[k], (1.1, 0.9, 0.66, 0.42)[k], (0.07, 0.17, 0.3, 0.45)[k])
        frames.append(im)
    return frames


def path_of(name: str) -> Path:
    smooth = FOES / f'{name}-smooth.png'
    return smooth if smooth.exists() else FOES / f'{name}.png'


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('names', nargs='*', help=f'which foes (default all): {", ".join(KINDS)}')
    ap.add_argument('--out', help='write the sheets into this folder instead')
    args = ap.parse_args()
    for name in args.names or [n for n in KINDS if path_of(n).exists()]:
        path = path_of(name)
        sheet = Image.open(path).convert('RGBA')
        cell = sheet.width // FRAMES
        body = sheet.crop((WINCE * cell, 2 * cell, (WINCE + 1) * cell, 3 * cell))
        for f, im in enumerate(burst(body, KINDS[name], name)):
            sheet.paste(im, (f * cell, 3 * cell))
        out = Path(args.out) / path.name if args.out else path
        out.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out, optimize=True)
        print(f'wrote {out.name}: {KINDS[name]}')


if __name__ == '__main__':
    main()
