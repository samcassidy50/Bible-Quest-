"""Paint a passage's storybook card from its glass scene with local Qwen-Image-Edit, or change one.

    python scripts/art/comfy/paint_storybook.py gen-024 [--seed 41]
    python scripts/art/comfy/paint_storybook.py gen-024 --edit "Change only ..."

Needs ComfyUI running (see gen_qwen_edit.py) and a Python with numpy and Pillow (ComfyUI's own has
both). Each card's own description is read from art/story-cards-painted/cards.json. The picture is
written to art/story-cards-painted/<id>.webp; run paint_story_cards.py afterwards to put it in the
game. --out <png> writes there instead, to try something without replacing the card."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAINTED = ROOT / 'art' / 'story-cards-painted'
CARDS = PAINTED / 'cards.json'
SIZE = (832, 1200)

SHARED = ("Repaint this picture as a beautiful hand-painted children's storybook illustration: soft painterly "
          "brushwork, warm glowing light, rich detail, depth and atmosphere. The whole background becomes a real "
          "painted scene with smooth continuous sky, land and water. No black outlines, no stained glass, no lead "
          "lines, no window panes. Keep the same composition with everything in the same place. People have warm "
          "brown skin, natural proportions, gentle expressive faces and well drawn hands. No text, no halos, "
          "nothing added. ")
KEEP = ' Keep everything else exactly the same, including the painting style.'


def qwen() -> dict:
    """The workflow() and run() of gen_qwen_edit.py, which is a script and so cannot be imported."""
    src = (HERE / 'gen_qwen_edit.py').read_text(encoding='utf-8').split('os.makedirs(OUT')[0]
    argv, sys.argv = sys.argv, ['x', 'x', 'x', '0', '0', '97', 'x']
    space: dict = {}
    exec(compile(src, 'gen_qwen_edit', 'exec'), space)
    sys.argv = argv
    return space


def glass_scene(card: str) -> Image.Image:
    sys.path.insert(0, str(ROOT / 'scripts' / 'art'))
    from paint_story_cards import paint

    pane, _ = paint(f'scenes.{card.replace("-", "_")}')
    under = Image.new('RGBA', SIZE, (24, 20, 36, 255))
    under.alpha_composite(pane.convert('RGBA').resize(SIZE, Image.LANCZOS))
    return under.convert('RGB')


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('id')
    ap.add_argument('--seed', type=int, default=97)
    ap.add_argument('--edit', help='change the finished picture as this says, keeping the rest')
    ap.add_argument('--out', type=Path)
    args = ap.parse_args()

    cards = json.loads(CARDS.read_text(encoding='utf-8'))
    card = cards.setdefault(args.id, {'text': '', 'edits': []})
    picture = PAINTED / f'{args.id}.webp'
    if args.edit:
        if not picture.exists():
            sys.exit(f'{args.id} has no picture to change yet')
        source, prompt = Image.open(picture).convert('RGB'), args.edit + KEEP
    else:
        if not card['text']:
            sys.exit(f'describe {args.id} first: add "{args.id}": {{"text": "...", "edits": []}} to {CARDS.name}')
        source, prompt = glass_scene(args.id), SHARED + card['text']

    q = qwen()
    q['SEED'] = args.seed
    name = f'storybook_{args.id}.png'
    source.save(q['COMFY'] + 'input/' + name)
    start = time.time()
    made = q['run'](q['workflow'](name, None, f'storybook_{args.id}', prompt))
    result = Path(q['COMFY']) / 'output' / made.get('subfolder', '') / made['filename']

    if args.out:
        shutil.copy(result, args.out)
    else:
        Image.open(result).convert('RGB').save(picture, quality=95, method=6)
        if args.edit:
            card['edits'].append({'seed': args.seed, 'text': args.edit})
            CARDS.write_text(json.dumps(cards, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    print(f'{args.out or picture}  {time.time() - start:.0f}s')


if __name__ == '__main__':
    main()
