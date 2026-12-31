"""Paint the smooth full-screen pictures behind menu screens with local Qwen-Image-Edit.

    PY=C:/ComfyUI/ComfyUI_windows_portable/python_embeded/python.exe
    $PY scripts/art/comfy/paint_screens.py forge [--seed 41] [--out try.png]
    $PY scripts/art/comfy/paint_screens.py forge --edit "Remove the ..." [--out try.png]
    $PY scripts/art/comfy/paint_screens.py --build        # only write the game's files

Each screen starts from a rough guide (GUIDES below) and is repainted as "text" says in
art/screens-painted/screens.json. The painting is kept as art/screens-painted/<name>.webp and written
to src/assets/screens/<name>.webp for the game; never edit either by hand. --out only writes a trial.
Needs ComfyUI running (see gen_qwen_edit.py). The Forge's moving fire is made from its painting by
animate_forge.py: run that again after repainting it."""

from __future__ import annotations

import argparse
import json
import math
import random
import shutil
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from paint_storybook import qwen  # noqa: E402

ROOT = HERE.parents[2]
PAINTED = ROOT / 'art' / 'screens-painted'
SCREENS = PAINTED / 'screens.json'
GAME = ROOT / 'src' / 'assets' / 'screens'
SIZE = (1344, 768)  # about a megapixel, in steps of 32

SHARED = ("Repaint this rough picture as a beautiful hand-painted children's storybook background: soft painterly "
          'brushwork, smooth surfaces, warm light, rich depth and atmosphere. No pixels, no jagged steps, no black '
          'outlines. Keep the same composition. No people, no figures, no faces, no text, no border. ')
KEEP = ' Keep everything else exactly the same, including the painting style.'


def forge_guide() -> Image.Image:
    """The old pixel hearth, its cracked-looking heap replaced by lumps of coal and soft flames."""
    im = Image.open(ROOT / 'src' / 'assets' / 'backdrops' / 'forge-hearth.png').convert('RGB')
    im = im.resize(SIZE, Image.LANCZOS)
    rng = random.Random(4)
    cx, base, half = 806, 696, 440
    heap = [(cx - half, base), *((cx + dx, base - 150 * (1 - (dx / half) ** 2) ** 0.7)
                                 for dx in range(-half, half + 1, 20)), (cx + half, base)]
    fire = Image.new('RGBA', SIZE)
    d = ImageDraw.Draw(fire)
    for size, colour in ((1.0, (214, 70, 20, 255)), (0.72, (250, 150, 40, 255)), (0.42, (255, 232, 140, 255))):
        for dx, tall in ((-250, 90), (-170, 150), (-90, 200), (0, 270), (95, 190), (180, 140), (255, 80)):
            w, h = 80 * size, tall * size + 60
            foot = base - 60 - 80 * (1 - (dx / half) ** 2)
            d.polygon([(cx + dx - w, foot), (cx + dx - w * 0.5, foot - h * 0.5), (cx + dx + 12, foot - h),
                       (cx + dx + w * 0.5, foot - h * 0.45), (cx + dx + w, foot)], fill=colour)
    fire = fire.filter(ImageFilter.GaussianBlur(9))
    im.paste(fire, (0, 0), fire)
    d = ImageDraw.Draw(im)
    d.polygon(heap, fill=(240, 120, 30))
    for y in range(base - 140, base + 1, 24):
        for x in range(cx - half, cx + half, 46):
            x1, y1 = x + rng.randint(-14, 14), y + rng.randint(-8, 8)
            if y1 < base - 145 * max(0, 1 - ((x1 - cx) / half) ** 2) ** 0.7 or y1 > base - 6:
                continue
            r = rng.randint(17, 30)
            hot = max(0.0, 1 - abs(x1 - cx) / half) * rng.random()
            dark = (round(48 + 190 * hot), round(26 + 80 * hot), round(20 + 14 * hot))
            shape = [(x1 + r * rng.uniform(0.8, 1.15) * math.cos(t), y1 + r * 0.72 * rng.uniform(0.8, 1.15) * math.sin(t))
                     for t in (k * math.tau / 7 for k in range(7))]
            d.polygon(shape, fill=dark)
    d.rectangle([0, base, SIZE[0], SIZE[1]], fill=(58, 40, 28))
    return im.filter(ImageFilter.GaussianBlur(2))


def blocks(d: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, colour: tuple[int, int, int]) -> None:
    """Courses of big stones, joints only, a shade darker than the wall."""
    joint = tuple(round(c * 0.86) for c in colour)
    for row, y in enumerate(range(y0, y1, 74)):
        d.line([(x0, y), (x1, y)], fill=joint, width=4)
        for x in range(x0 + (row % 2) * 80, x1, 160):
            d.line([(x, y), (x, min(y1, y + 74))], fill=joint, width=4)


def hall_guide() -> Image.Image:
    w, h = SIZE
    im = Image.new('RGB', SIZE, (196, 158, 108))
    d = ImageDraw.Draw(im)
    blocks(d, 0, 0, w, 700, (196, 158, 108))
    d.rectangle([0, 700, w, h], fill=(120, 88, 60))
    for x in (0, w - 90):
        d.rectangle([x, 0, x + 90, 700], fill=(168, 128, 84))
        d.rectangle([x + 40, 520, x + 50, 700], fill=(50, 40, 36))
        for i in (20, 45, 70):
            d.rectangle([x + i - 6, 480, x + i + 6, 520], fill=(240, 226, 190))
            d.ellipse([x + i - 7, 455, x + i + 7, 482], fill=(255, 200, 80))
    return im.filter(ImageFilter.GaussianBlur(2))


def armory_guide() -> Image.Image:
    w, h = SIZE
    floor = 600
    im = Image.new('RGB', SIZE, (112, 80, 56))
    d = ImageDraw.Draw(im)
    blocks(d, 0, 0, w, floor, (112, 80, 56))
    d.rectangle([0, 40, w, 76], fill=(78, 48, 28))
    # The arch, its sky and hills, behind where the hero stands.
    d.pieslice([90, 90, 570, 570], 180, 360, fill=(158, 122, 84))
    d.rectangle([90, 330, 570, floor], fill=(158, 122, 84))
    d.pieslice([130, 130, 530, 530], 180, 360, fill=(255, 206, 120))
    d.rectangle([130, 330, 530, floor], fill=(255, 206, 120))
    d.ellipse([270, 330, 390, 450], fill=(255, 244, 200))
    d.pieslice([60, 430, 420, 760], 200, 340, fill=(120, 160, 84))
    d.ellipse([110, 470, 550, 700], fill=(96, 140, 74))
    for x0, x1 in ((0, 130), (530, w)):
        d.rectangle([x0, 480, x1, floor], fill=(112, 80, 56) if x0 else (120, 86, 60))
    d.rectangle([0, floor, w, h], fill=(150, 116, 82))
    d.ellipse([150, 610, 510, 710], fill=(190, 152, 108))
    d.ellipse([150, 596, 510, 690], fill=(216, 180, 130))
    d.rectangle([600, 130, 680, 400], fill=(44, 74, 140))
    d.line([(1000, 76), (1000, 150)], fill=(50, 40, 36), width=5)
    d.ellipse([975, 145, 1025, 190], fill=(255, 200, 90))
    return im.filter(ImageFilter.GaussianBlur(2))


GUIDES = {'forge': forge_guide, 'cards': hall_guide, 'character': armory_guide}


def build(name: str) -> None:
    GAME.mkdir(parents=True, exist_ok=True)
    Image.open(PAINTED / f'{name}.webp').convert('RGB').save(GAME / f'{name}.webp', quality=88, method=6)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('name', nargs='?', choices=sorted(GUIDES))
    ap.add_argument('--seed', type=int)
    ap.add_argument('--edit', help='change the finished picture as this says, keeping the rest')
    ap.add_argument('--out', type=Path, help='write a trial here and change nothing else')
    ap.add_argument('--build', action='store_true')
    args = ap.parse_args()
    if args.build:
        for name in GUIDES:
            build(name)
        return
    if not args.name:
        ap.error('name the screen to paint, or use --build')

    screens = json.loads(SCREENS.read_text(encoding='utf-8'))
    screen = screens[args.name]
    seed = args.seed if args.seed is not None else screen['seed']
    kept = PAINTED / f'{args.name}.webp'
    source = Image.open(kept).convert('RGB') if args.edit else GUIDES[args.name]()
    prompt = args.edit + KEEP if args.edit else SHARED + screen['text']
    q = qwen()
    q['SEED'] = seed
    name = f'screen_{args.name}.png'
    source.save(q['COMFY'] + 'input/' + name)
    start = time.time()
    made = q['run'](q['workflow'](name, None, f'screen_{args.name}', prompt))
    result = Path(q['COMFY']) / 'output' / made.get('subfolder', '') / made['filename']
    if args.out:
        shutil.copy(result, args.out)
    else:
        Image.open(result).convert('RGB').save(kept, quality=95, method=6)
        if args.edit:
            screen.setdefault('edits', []).append({'seed': seed, 'text': args.edit})
        else:
            screen.update(seed=seed)
            screen.pop('edits', None)
        SCREENS.write_text(json.dumps(screens, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
        build(args.name)
    print(f'{args.out or kept}  {time.time() - start:.0f}s')


if __name__ == '__main__':
    main()
