#!/usr/bin/env python3
"""
Paints the story cards: a smooth stained-glass window per passage (docs/DESIGN.md §2.5).

    python3 scripts/art/paint_story_cards.py                     # every window, and the shared pieces
    python3 scripts/art/paint_story_cards.py gen-024 --preview   # one window, and a picture to check it
    python3 scripts/art/paint_story_cards.py --preview           # everything, and art/story-cards.png
    python3 scripts/art/paint_story_cards.py --list              # which passages still need a window
    python3 scripts/art/paint_story_cards.py gen-001 gen-002 --options   # a sheet of their options A, B, C

Writes src/assets/cards/<id>.webp, plus frame, frame-gold, plain (the pattern shown for a passage
with no scene yet) and wall.png, the one piece of pixel art. Never edit those by hand. Each scene is
scripts/art/story_cards/scenes/<id>.py; make new ones with the /story-card skill.
The other options for a passage are scripts/art/story_cards/options/<id>_<letter>.py; the letter with
no file there is the one in scenes/. They are only drawn on the sheets in art/story-card-options/
and never reach the game.
A passage with a picture in art/story-cards-painted/<id>.webp (storybook style, see the README there)
uses that picture in the game instead of its glass scene.
Needs Pillow and numpy.
"""

from __future__ import annotations

import argparse
import importlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts' / 'art'))

from story_cards import glass  # noqa: E402

OUT = ROOT / 'src' / 'assets' / 'cards'
SCENES = ROOT / 'scripts' / 'art' / 'story_cards' / 'scenes'
CHECK = ROOT / 'art' / 'story-cards-check.png'  # not committed
PAINTED = ROOT / 'art' / 'story-cards-painted'
OPTIONS = SCENES.parent / 'options'
OPTION_SHEETS = ROOT / 'art' / 'story-card-options'
SHEET = ROOT / 'art' / 'story-cards.png'
# Pixels to a window unit in the game's files: ART_SCALE in src/scenes/menus/cardArt.ts. An open
# card fills exactly this many canvas pixels, so more would only make the download bigger.
GAME = 3
W, H = glass.GW + 2 * glass.RING, glass.GH + 2 * glass.RING  # a framed window, in units


def painted() -> list[str]:
    return sorted(p.stem.replace('_', '-') for p in SCENES.glob('*_*.py') if p.stem != '__init__')


def built() -> dict[str, dict]:
    files = sorted((ROOT / 'content' / 'encounters').glob('*/*.json'))
    return {e['id']: e for e in (json.loads(f.read_text(encoding='utf-8')) for f in files)}


def sized(im: Image.Image, scale: float) -> Image.Image:
    """A painted piece at `scale` pixels to a unit."""
    return im.resize((round(im.width * scale / glass.PX), round(im.height * scale / glass.PX)), Image.LANCZOS)


def save(im: Image.Image, name: str, lossless: bool = False) -> None:
    sized(im, GAME).save(OUT / f'{name}.webp', quality=88, method=6, lossless=lossless, exact=True)


def framed(pane: Image.Image, gold: bool = False, lit: bool = True) -> Image.Image:
    f = glass.frame(gold)
    if not lit:  # the same multiply tint as UNLIT in src/scenes/menus/CardsScene.ts
        r, g, b, a = pane.split()
        pane = Image.merge('RGBA', [c.point(lambda v, t=t: v * t // 255) for c, t in zip((r, g, b), (0x3A, 0x3E, 0x5C))] + [a])
    under = Image.new('RGBA', f.size)
    under.paste(pane, (glass.RING * glass.PX, glass.RING * glass.PX))
    return Image.alpha_composite(under, f)


def check(ims: list[Image.Image]) -> Image.Image:
    """Each window large, then at collection size, gold and unlit."""
    w, h = W, H
    im = Image.new('RGB', (len(ims) * (w * 5 + 20) + 20, h * 5 + round(h * 1.5) + 60), '#2a2833')
    for i, p in enumerate(ims):
        x = 20 + i * (w * 5 + 20)
        big = sized(framed(p), 5)
        im.paste(big, (x, 20), big)
        for j, kw in enumerate(({}, {'gold': True}, {'lit': False})):
            s = sized(framed(p, **kw), 1.5)
            im.paste(s, (x + j * (s.width + 14), h * 5 + 40), s)
    return im


def sheet(ims: list[Image.Image]) -> Image.Image:
    w, h, cols = (glass.GW + 24) * 2, (glass.GH + 24) * 2, 8
    im = Image.new('RGB', (min(cols, len(ims)) * w, -(-len(ims) // cols) * h), '#2a2833')
    for i, p in enumerate(ims):
        s = sized(framed(p), 2)
        im.paste(s, ((i % cols) * w + 12, (i // cols) * h + 12), s)
    return im


def paint(path: str) -> tuple[Image.Image, list[str]]:
    win = importlib.import_module(f'story_cards.{path}').scene()
    return win.image(), win.problems()


def storybook(path: Path) -> Image.Image:
    """A storybook picture cut to the window, with the same edge as the glass."""
    size = (glass.GW * glass.PX, glass.GH * glass.PX)
    im = Image.open(path).convert('RGB').resize(size, Image.LANCZOS)
    im.putalpha(Image.fromarray((glass.arch(-0.7) * 255).astype('uint8')))
    return im


def window(i: str) -> tuple[Image.Image, list[str]]:
    """What the game shows for a passage: its storybook picture if it has one, else its glass scene."""
    picture = PAINTED / f'{i}.webp'
    return (storybook(picture), []) if picture.exists() else paint(f'scenes.{i.replace("-", "_")}')


def options(ids: list[str], enc: dict[str, dict]) -> bool:
    """One row per passage: A, B and C large, then the three at collection size."""
    big, small = 4, 1.5
    font, name = ImageFont.load_default(size=44), ImageFont.load_default(size=34)
    row = H * big + 120
    im = Image.new('RGB', (3 * (W * big + 40) + 3 * (round(W * small) + 20) + 60, len(ids) * row), '#2a2833')
    draw, ok, paths = ImageDraw.Draw(im), True, []
    for i in ids:
        for letter in 'abc':
            variant = f'{i.replace("-", "_")}_{letter}'
            paths.append(f'options.{variant}' if (OPTIONS / f'{variant}.py').exists() else f'scenes.{variant[:-2]}')
    with ProcessPoolExecutor() as pool:
        for n, (pane, problems) in enumerate(pool.map(paint, paths)):
            i, k, y = ids[n // 3], n % 3, n // 3 * row + 90
            if k == 0:
                draw.text((40, y - 64), f'{i[4:].lstrip("0")}. {enc[i]["title"]}', '#ffffff', font=name)
            for p in problems:
                ok = False
                print(f'{i} {"ABC"[k]}: {p}')
            f = framed(pane)
            for scale, x, yy in ((big, 40 + k * (W * big + 40), y), (small, 60 + 3 * (W * big + 40) + k * (round(W * small) + 20), y + 200)):
                s = sized(f, scale)
                im.paste(s, (x, yy), s)
                draw.text((x, yy - (0 if scale == big else 54)), 'ABC'[k], '#ffd447', font=font)
    OPTION_SHEETS.mkdir(exist_ok=True)
    out = OPTION_SHEETS / (f'{ids[0]}-to-{ids[-1][4:]}.png' if len(ids) > 1 else f'{ids[0]}.png')
    im.save(out, optimize=True)
    print(f'look at {out.relative_to(ROOT)}')
    return ok


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('ids', nargs='*')
    ap.add_argument('--preview', action='store_true')
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--options', action='store_true')
    args = ap.parse_args()
    enc, have = built(), painted()
    if args.options:
        ids = args.ids or sorted({p.stem[:-2].replace('_', '-') for p in OPTIONS.glob('*_[abc].py')})
        return 0 if options(ids, enc) else 2
    if args.list:
        for i, e in enc.items():
            mark = importlib.import_module(f'story_cards.scenes.{i.replace("-", "_")}').STATUS if i in have else '-'
            print(f'{mark:9} {i}  {e["title"]}  ({e["passage"]})')
        print(f'{len(have)} of {len(enc)} painted')
        return 0
    bad = [i for i in have if i not in enc] + [i for i in args.ids if i not in have]
    if bad:
        print(f'no such passage or scene: {", ".join(bad)}')
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    ims, ok = [], True
    for i in args.ids or have:
        im, problems = window(i)
        for p in problems:
            ok = False
            print(f'{i}: {p}')
        ims.append(im)
        save(ims[-1], i)
        print(f'painted {i}')
    if not args.ids:
        save(glass.frame(False), 'frame', lossless=True)
        save(glass.frame(True), 'frame-gold', lossless=True)
        glass.wall().save(OUT / 'wall.png', optimize=True)
        ims.append(glass.plain().image())
        save(ims[-1], 'plain')
    if args.preview:
        if args.ids:
            check(ims).save(CHECK)
            print(f'look at {CHECK.relative_to(ROOT)}')
        else:
            sheet(ims).save(SHEET, optimize=True)
            print(f'look at {SHEET.relative_to(ROOT)}')
    return 0 if ok else 2


if __name__ == '__main__':
    sys.exit(main())
