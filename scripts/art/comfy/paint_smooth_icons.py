"""Paint the game's smooth icons (action buttons, armor, energy bolt, foes' next moves).

    PY=C:/ComfyUI/ComfyUI_windows_portable/python_embeded/python.exe
    $PY scripts/art/comfy/paint_smooth_icons.py --paint sword shield [--seed 11]   # redraw some (or `all`)
    $PY scripts/art/comfy/paint_smooth_icons.py                                    # build the game sheets

--paint redraws an icon's old pixel art with local Qwen-Image-Edit (needs ComfyUI running, see
gen_qwen_edit.py) on a flat backdrop and saves it as art/icons-painted/<id>.webp. Every run then cuts
all of them out and writes src/assets/items/icons-smooth-<cell>.webp, one sheet per cell size so an
icon is never shrunk more than about 2x on screen, and art/icons-smooth-preview.png. Keep ORDER, COLS and
CELLS in sync with src/scenes/icons.ts. Never edit the sheets by hand."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paint_storybook import qwen  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
ITEMS = ROOT / 'src' / 'assets' / 'items'
GUIDES = ROOT / 'art' / 'icons-painted' / 'guides'
PAINTED = ROOT / 'art' / 'icons-painted'
PREVIEW = ROOT / 'art' / 'icons-smooth-preview.png'
CELLS = (32, 64, 128, 256)
COLS = 4
SIZE = 1024

GREEN, MAGENTA = (0, 200, 60), (230, 0, 230)
# id: (backdrop colour, what the picture is). The backdrop is one the icon does not contain.
ICONS = {
    'attack': (GREEN, 'a steel sword with a brown leather grip, lying on the diagonal, tip at the upper right'),
    'sword': (GREEN, 'a sword with a glowing light blue blade and a gold hilt, lying on the diagonal, tip at the upper right'),
    'shield': (GREEN, 'a wooden kite shield with a steel rim and a round steel boss in the middle'),
    'breastplate': (GREEN, 'a steel breastplate with round shoulder plates, gold trim and a red heart on the chest'),
    'sandals': (GREEN, 'one brown leather sandal seen from the side, with a small gold buckle and a white feathered wing at the heel'),
    'ultimate': (GREEN, "a polished steel knight's helmet with an open face, empty and dark inside"),
    'energy': (GREEN, 'a golden yellow lightning bolt'),
    'move-hit': (GREEN, 'three slanted ivory claw marks side by side'),
    'move-burn': (GREEN, 'a simple orange campfire flame, brighter yellow inside, with a plain teardrop-shaped middle'),
    'move-charge': (MAGENTA, 'a swirl of light blue wind winding in to a small glowing golden centre'),
    'move-strike': (GREEN, 'a red spiky star burst with a pale yellow exclamation mark in the middle'),
    'move-drain': (MAGENTA, 'a red heart with a green arrow pointing up in front of its right side'),
    'move-armor': (GREEN, 'one flat thick square steel plate with rounded bottom corners, divided into four plain panels by one upright and one level seam, with a gold rivet in each panel; not clothing, no shoulders, no neck hole'),
    'move-thorns': (MAGENTA, 'a thick upright green bramble stem with big ivory thorns on both sides'),
    'move-stunned': (GREEN, 'one big golden star with two small golden stars at its right'),
    'sling': (GREEN, "a shepherd's sling: a brown leather pouch holding a round grey stone, with its cord looped above"),
}
ORDER = list(ICONS)


def paint(icon: str, seed: int) -> None:
    colour, what = ICONS[icon]
    guide = Image.open(GUIDES / f'{icon}.png').convert('RGBA')
    k = 800 // max(guide.size)
    guide = guide.resize((guide.width * k, guide.height * k), Image.NEAREST)
    source = Image.new('RGBA', (SIZE, SIZE), (*colour, 255))
    source.alpha_composite(guide, ((SIZE - guide.width) // 2, (SIZE - guide.height) // 2))
    q = qwen()
    q['SEED'] = seed
    name = f'icon_{icon}.png'
    source.convert('RGB').save(q['COMFY'] + 'input/' + name)
    backdrop = 'bright green' if colour == GREEN else 'bright magenta'
    prompt = (f'Repaint this blocky pixel art as a smooth hand-painted game icon of {what}. Soft painterly shading, '
              'smooth curved edges, clean bold shapes, rich colour, warm light from the upper left, a thin dark brown '
              'outline. No pixels, no jagged steps. Keep the same shape, pose, size and position. One object only, on '
              f'the same perfectly flat plain {backdrop} background, with no shadow, no glow and no text.')
    img = q['run'](q['workflow'](name, None, f'icon_{icon}', prompt))
    out = Path(q['COMFY']) / 'output' / img.get('subfolder', '') / img['filename']
    Image.open(out).convert('RGB').save(PAINTED / f'{icon}.webp', quality=95)
    print(f'painted {icon}', flush=True)


def cut_out(icon: str) -> Image.Image:
    """The icon without its backdrop, cropped, its edge colours cleaned of the backdrop's."""
    a = np.asarray(Image.open(PAINTED / f'{icon}.webp').convert('RGB')).astype(float)
    back = np.median(np.concatenate([a[:12].reshape(-1, 3), a[-12:].reshape(-1, 3)]), axis=0)
    # How much of the backdrop's own hue a pixel holds, 1 on the backdrop itself.
    if ICONS[icon][0] == GREEN:
        def excess(c): return c[..., 1] - np.maximum(c[..., 0], c[..., 2])
    else:
        def excess(c): return np.minimum(c[..., 0], c[..., 2]) - c[..., 1]
    share = np.clip(excess(a) / excess(back), 0, 1)
    alpha = np.clip((1 - share - 0.08) / 0.84, 0, 1)
    # The model sometimes lights a corner of the backdrop: the same hue, only paler.
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    level = g if ICONS[icon][0] == GREEN else np.minimum(r, b)
    pale = (level > 0.85 * back.max()) & (excess(a) > 20) & (np.abs(r - b) < 60)
    alpha[pale] = 0
    # No icon reaches a corner, so whatever is left there is backdrop.
    # Found on a small copy, because Pillow's flood fill is slow.
    mask = Image.fromarray(((alpha > 0.02) * 255).astype(np.uint8))
    small = mask.resize((mask.width // 8, mask.height // 8), Image.BOX).point(lambda v: 255 if v > 60 else 0)
    before = np.asarray(small).copy()
    for corner in ((0, 0), (small.width - 1, 0), (0, small.height - 1), (small.width - 1, small.height - 1)):
        if small.getpixel(corner) == 255:
            ImageDraw.floodfill(small, corner, 0)
    gone = Image.fromarray(((before != np.asarray(small)) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    alpha = np.where(np.asarray(gone.resize(mask.size, Image.NEAREST)) > 0, 0, alpha)
    # Uneven patches the model leaves in the backdrop are faint and far from anything solid.
    near = Image.fromarray(((alpha > 0.85) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))
    for _ in range(4):
        near = near.filter(ImageFilter.MaxFilter(15))
    alpha = np.where(np.asarray(near) > 0, alpha, 0)
    solid = np.maximum(alpha, 0.05)[..., None]
    rgb = np.clip((a - (1 - solid) * back) / solid, 0, 255)
    spill = np.clip(excess(rgb), 0, None)
    if ICONS[icon][0] == GREEN:
        rgb[..., 1] -= spill
    else:
        rgb[..., 0] -= spill
        rgb[..., 2] -= spill
    im = Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), 'RGBA')
    return im.crop(im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())


def fit(im: Image.Image, cell: int) -> Image.Image:
    room = cell - 2 * max(2, cell // 32)
    k = room / max(im.size)
    # Resized with alpha multiplied in, so transparent pixels never tint the edge.
    im = im.convert('RGBa').resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS).convert('RGBA')
    out = Image.new('RGBA', (cell, cell))
    out.alpha_composite(im, ((cell - im.width) // 2, (cell - im.height) // 2))
    return out


def build() -> None:
    cut = [cut_out(i) for i in ORDER]
    rows = -(-len(ORDER) // COLS)
    for cell in CELLS:
        sheet = Image.new('RGBA', (cell * COLS, cell * rows))
        for n, im in enumerate(cut):
            sheet.paste(fit(im, cell), (n % COLS * cell, n // COLS * cell))
        path = ITEMS / f'icons-smooth-{cell}.webp'
        sheet.save(path, quality=92, method=6)
        print(f'wrote {path.relative_to(ROOT)} ({path.stat().st_size // 1024} KB)')
    under = Image.new('RGBA', sheet.size, (42, 29, 22, 255))
    under.alpha_composite(sheet)
    under.convert('RGB').save(PREVIEW, optimize=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--paint', nargs='+', choices=[*ORDER, 'all'], default=[])
    ap.add_argument('--seed', type=int, default=11)
    args = ap.parse_args()
    for icon in ORDER if 'all' in args.paint else args.paint:
        paint(icon, args.seed)
    build()


if __name__ == '__main__':
    main()
