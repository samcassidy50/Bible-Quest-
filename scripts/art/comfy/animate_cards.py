"""Make a story card move for one second, with local Wan 2.2 (image to video).

    python scripts/art/comfy/animate_cards.py gen-001 gen-002 [--seed 41] [--preview]
    python scripts/art/comfy/animate_cards.py --build [--preview]   # only rebuild the game's sheets

Starts from the finished painting (art/story-cards-painted/<id>.webp) and moves it as "text" says in
art/story-cards-animated/cards.json. One second of this model hardly moves, so it paints "speed"
seconds (2 unless the card says otherwise) and only every speed-th frame is kept. Those 25 frames are kept in art/story-cards-animated/<id>.webp,
which plays in any browser, and cut into src/assets/cards/moving/<id>.webp, the sheet the game plays
on the wall (src/scenes/menus/cardArt.ts). Never edit either by hand. --seed is saved in cards.json.
A card the model cannot move well has "guide": 0.35 instead of a "speed": card_guides.py bends the
painting frame by frame, and the model repaints those 25 frames that freely (0 to 1). With "guide": 0
the model is not used at all, and ComfyUI need not be running.
--preview writes art/story-cards-animated/check.png: five moments of each card, first to last.

Needs ComfyUI running at 127.0.0.1:8188 with the ComfyUI-GGUF node, and these models:
unet/Wan2.2-TI2V-5B-Q6_K.gguf and vae/Wan2.2_VAE.safetensors (QuantStack/Wan2.2-TI2V-5B-GGUF),
text_encoders/umt5-xxl-encoder-Q5_K_M.gguf (city96/umt5-xxl-encoder-gguf), all on Hugging Face.
The workflow is workflows/animate_card.api.json. Run it with ComfyUI's Python (numpy and Pillow)."""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageSequence

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / 'scripts' / 'art')]  # ComfyUI's Python does not add the script's folder

from card_guides import guide  # noqa: E402
from story_cards import glass  # noqa: E402

PAINTED = ROOT / 'art' / 'story-cards-painted'
KEPT = ROOT / 'art' / 'story-cards-animated'
CARDS = KEPT / 'cards.json'
OUT = ROOT / 'src' / 'assets' / 'cards' / 'moving'
WORKFLOW = HERE / 'workflows' / 'animate_card.api.json'
COMFY = Path('C:/ComfyUI/ComfyUI_windows_portable/ComfyUI')
BASE = 'http://127.0.0.1:8188'

SIZE = (704, 1024)  # what the model paints: close to the card's shape, in steps of 32
COLS, FRAMES = 6, 24  # MOVE_COLS and MOVE_FRAMES in cardArt.ts
# The wall shows a window at 1.5 canvas pixels to a unit (SMALL in CardsScene.ts): more would not show.
CELL = (round(glass.GW * 1.5), round(glass.GH * 1.5))

STYLE = (" Lively, fast, clearly visible movement from the very first moment, like a scene in a hand-painted children's "
         'storybook cartoon. Fixed camera, same painting style and colours throughout.')
AVOID = ('static, still picture, motionless, frozen, slow motion, camera movement, zoom, pan, cut, scene change, '
         'new objects, new people, text, watermark, photo, 3d render, blurry, flicker, distorted face, deformed, '
         'extra limbs, extra fingers, morphing, bulging eyes, blank white eyes, wild grin, exaggerated expression, '
         'specks, splatter, confetti, floating shapes, stranger walking past')


def ask(path: str, data: dict | None = None) -> dict:
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(BASE + path, data=body, headers={'Content-Type': 'application/json'})
    try:
        return json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        sys.exit(e.read().decode())


def animate(card: str, how: dict) -> None:
    speed = 1 if 'guide' in how else how.get('speed', 2)
    picture = Image.open(PAINTED / f'{card}.webp').convert('RGB').resize(SIZE, Image.LANCZOS)
    if how.get('guide') == 0:
        keep(card, [Image.fromarray(f) for f in guide(card, np.array(picture), FRAMES + 1)])
        return
    wf = json.loads(WORKFLOW.read_text(encoding='utf-8'))
    if 'guide' in how:
        name = f'card_move_{card}.webp'
        frames = [Image.fromarray(f) for f in guide(card, np.array(picture), FRAMES + 1)]
        frames[0].save(COMFY / 'input' / name, save_all=True, append_images=frames[1:], duration=42, lossless=True)
        wf['30'] = {'class_type': 'VAEEncode', 'inputs': {'pixels': ['10', 0], 'vae': ['3', 0]}}
        wf['31']['inputs']['shift'] = 1.0  # at the workflow's 8, even a low number redesigns the card
        wf['40']['inputs'].update(denoise=how['guide'], steps=12)
    else:
        name = f'card_move_{card}.png'
        picture.save(COMFY / 'input' / name)
        wf['30']['inputs']['length'] = FRAMES * speed + 1
    wf['10']['inputs']['image'] = name
    wf['20']['inputs']['text'] = how['text'] + STYLE
    wf['21']['inputs']['text'] = AVOID
    wf['40']['inputs']['seed'] = how['seed']
    wf['42']['inputs']['fps'] = 24.0 * speed  # so it plays in one second in ComfyUI too
    wf['42']['inputs']['filename_prefix'] = f'card_move_{card}'
    job = ask('/prompt', {'prompt': wf})['prompt_id']
    while job not in (done := ask('/history/' + job)):
        time.sleep(2)
    if done[job]['status']['status_str'] == 'error':
        sys.exit(json.dumps(done[job]['status']['messages'], indent=1)[-3000:])
    made = done[job]['outputs']['42']['images'][0]
    keep(card, read(COMFY / 'output' / made['subfolder'] / made['filename'])[::speed])


def keep(card: str, frames: list[Image.Image]) -> None:
    frames[0].save(KEPT / f'{card}.webp', save_all=True, append_images=frames[1:], duration=1000 // 24, loop=0,
                   quality=90, method=6)


def read(path: Path) -> list[Image.Image]:
    return [f.convert('RGB') for f in ImageSequence.Iterator(Image.open(path))]


def build(card: str) -> None:
    """The game's sheet: every frame after the first (which is the still card), cut to the window's arch."""
    size = (glass.GW * glass.PX, glass.GH * glass.PX)
    arch = Image.fromarray((glass.arch(-0.7) * 255).astype('uint8')).resize(CELL, Image.LANCZOS)
    frames = read(KEPT / f'{card}.webp')[1:]
    if len(frames) != FRAMES:
        sys.exit(f'{card} has {len(frames) + 1} frames, not {FRAMES + 1}')
    sheet = Image.new('RGBA', (COLS * CELL[0], -(-FRAMES // COLS) * CELL[1]))
    for i, f in enumerate(frames):
        cell = f.resize(size, Image.LANCZOS).resize(CELL, Image.LANCZOS)
        cell.putalpha(arch)
        sheet.paste(cell, (i % COLS * CELL[0], i // COLS * CELL[1]))
    OUT.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT / f'{card}.webp', quality=85, method=6)


def check(cards: list[str]) -> None:
    w, h = 352, 512
    im = Image.new('RGB', (5 * w, len(cards) * h))
    for row, card in enumerate(cards):
        frames = read(KEPT / f'{card}.webp')
        for i in range(5):
            im.paste(frames[i * (len(frames) - 1) // 4].resize((w, h), Image.LANCZOS), (i * w, row * h))
    im.save(KEPT / 'check.png')
    print(f'look at {(KEPT / "check.png").relative_to(ROOT)}')


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('ids', nargs='*')
    ap.add_argument('--seed', type=int)
    ap.add_argument('--build', action='store_true', help='do not animate, only rebuild the sheets')
    ap.add_argument('--preview', action='store_true')
    args = ap.parse_args()
    cards = json.loads(CARDS.read_text(encoding='utf-8'))
    if not args.ids and not args.build:
        ap.error('name the cards to animate, or use --build')
    ids = args.ids or [i for i in cards if (KEPT / f'{i}.webp').exists()]
    for i in ids:
        if i not in cards:
            sys.exit(f'say what moves in {i} first: add "{i}": {{"seed": 97, "text": "..."}} to {CARDS.name}')
        if not args.build:
            start = time.time()
            if args.seed is not None:
                cards[i]['seed'] = args.seed
                CARDS.write_text(json.dumps(cards, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
            animate(i, cards[i])
            print(f'animated {i}  {time.time() - start:.0f}s', flush=True)
        build(i)
    if args.preview:
        check(ids)


if __name__ == '__main__':
    main()
