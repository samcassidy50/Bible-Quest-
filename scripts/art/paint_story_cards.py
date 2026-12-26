#!/usr/bin/env python3
"""
Paints the story cards: a pixel stained-glass window per passage (docs/DESIGN.md §2.5).

    python3 scripts/art/paint_story_cards.py                     # every window, and the shared pieces
    python3 scripts/art/paint_story_cards.py gen-024 --preview   # one window, and a picture to check it
    python3 scripts/art/paint_story_cards.py --preview           # everything, and art/story-cards.png
    python3 scripts/art/paint_story_cards.py --list              # which passages still need a window
    python3 scripts/art/paint_story_cards.py gen-001 --options   # options A, B, C: art/story-card-options.png

Writes src/assets/cards/<id>.png, plus frame, frame-gold, plain (the pattern shown for a passage
with no scene yet) and wall. Never edit those PNGs by hand. Each scene is
scripts/art/story_cards/scenes/<id>.py; make new ones with the /story-card skill.
The other options for a passage are scripts/art/story_cards/options/<id>_<letter>.py; the letter with
no file there is the one in scenes/ (A until the user picks). They are only drawn on the options
sheet and never reach the game.
Needs Pillow and numpy.
"""

from __future__ import annotations

import argparse
import importlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts' / 'art'))

from story_cards import glass  # noqa: E402

OUT = ROOT / 'src' / 'assets' / 'cards'
SCENES = ROOT / 'scripts' / 'art' / 'story_cards' / 'scenes'
CHECK = ROOT / 'art' / 'story-cards-check.png'  # not committed
OPTIONS = SCENES.parent / 'options'
OPTION_SHEET = ROOT / 'art' / 'story-card-options.png'
SHEET = ROOT / 'art' / 'story-cards.png'


def painted() -> list[str]:
    return sorted(p.stem.replace('_', '-') for p in SCENES.glob('*_*.py') if p.stem != '__init__')


def built() -> dict[str, dict]:
    files = sorted((ROOT / 'content' / 'encounters').glob('*/*.json'))
    return {e['id']: e for e in (json.loads(f.read_text(encoding='utf-8')) for f in files)}


def framed(pane: Image.Image, gold: bool = False, lit: bool = True) -> Image.Image:
    f = glass.frame(gold)
    if not lit:  # the same multiply tint as UNLIT in src/scenes/menus/CardsScene.ts
        r, g, b, a = pane.split()
        pane = Image.merge('RGBA', [c.point(lambda v, t=t: v * t // 255) for c, t in zip((r, g, b), (0x3A, 0x3E, 0x5C))] + [a])
    f.alpha_composite(pane, (glass.RING, glass.RING))
    return f


def check(ims: list[Image.Image]) -> Image.Image:
    """Each window large, then at collection size, gold and unlit."""
    w, h = glass.GW + 12, glass.GH + 12
    im = Image.new('RGB', (len(ims) * (w * 5 + 20) + 20, h * 5 + round(h * 1.5) + 60), '#2a2833')
    for i, p in enumerate(ims):
        x = 20 + i * (w * 5 + 20)
        big = framed(p).resize((w * 5, h * 5), Image.NEAREST)
        im.paste(big, (x, 20), big)
        for j, kw in enumerate(({}, {'gold': True}, {'lit': False})):
            s = framed(p, **kw).resize((round(w * 1.5), round(h * 1.5)), Image.NEAREST)
            im.paste(s, (x + j * (s.width + 14), h * 5 + 40), s)
    return im


def sheet(ims: list[Image.Image]) -> Image.Image:
    w, h, cols = (glass.GW + 24) * 2, (glass.GH + 24) * 2, 8
    im = Image.new('RGB', (min(cols, len(ims)) * w, -(-len(ims) // cols) * h), '#2a2833')
    for i, p in enumerate(ims):
        s = framed(p).resize(((glass.GW + 12) * 2, (glass.GH + 12) * 2), Image.NEAREST)
        im.paste(s, ((i % cols) * w + 12, (i // cols) * h + 12), s)
    return im


def options(ids: list[str], enc: dict[str, dict]) -> bool:
    """One row per passage: A, B and C large, then the three at collection size."""
    w, h, big, small = glass.GW + 12, glass.GH + 12, 4, 1.5
    font, name = ImageFont.load_default(size=44), ImageFont.load_default(size=34)
    row = h * big + 120
    im = Image.new('RGB', (3 * (w * big + 40) + 3 * (round(w * small) + 20) + 60, len(ids) * row), '#2a2833')
    draw, ok = ImageDraw.Draw(im), True
    for r, i in enumerate(ids):
        mod, y = i.replace('-', '_'), r * row + 90
        draw.text((40, r * row + 26), f'{i[4:].lstrip("0")}. {enc[i]["title"]}', '#ffffff', font=name)
        for k, letter in enumerate('ABC'):
            variant = f'{mod}_{letter.lower()}'
            path = f'options.{variant}' if (OPTIONS / f'{variant}.py').exists() else f'scenes.{mod}'
            win = importlib.import_module(f'story_cards.{path}').scene()
            for p in win.problems():
                ok = False
                print(f'{i} {letter}: {p}')
            f = framed(win.image())
            for scale, x, yy in ((big, 40 + k * (w * big + 40), y), (small, 60 + 3 * (w * big + 40) + k * (round(w * small) + 20), y + 200)):
                s = f.resize((round(w * scale), round(h * scale)), Image.NEAREST)
                im.paste(s, (x, yy), s)
                draw.text((x, yy - (0 if scale == big else 54)), letter, '#ffd447', font=font)
    im.save(OPTION_SHEET, optimize=True)
    print(f'look at {OPTION_SHEET.relative_to(ROOT)}')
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
        win = importlib.import_module(f'story_cards.scenes.{i.replace("-", "_")}').scene()
        for p in win.problems():
            ok = False
            print(f'{i}: {p}')
        ims.append(win.image())
        ims[-1].save(OUT / f'{i}.png', optimize=True)
        print(f'painted {i}')
    if not args.ids:
        glass.frame(False).save(OUT / 'frame.png', optimize=True)
        glass.frame(True).save(OUT / 'frame-gold.png', optimize=True)
        glass.wall().save(OUT / 'wall.png', optimize=True)
        ims.append(glass.plain().image())
        ims[-1].save(OUT / 'plain.png', optimize=True)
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
