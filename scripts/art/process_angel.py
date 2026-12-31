#!/usr/bin/env python3
"""
Turns the AI-drafted angel strips in art/angel-raw/ into the angel's sprite sheet.

    python3 scripts/art/process_angel.py            # writes the sheet + metadata
    python3 scripts/art/process_angel.py --preview  # also writes art/angel-preview.png

Like the heroes she is drawn smooth: her own shading at SMOOTH_FACTOR times native size. The
frames are found and lined up at native size as in process_hero.py, each on its own robe hem, so
the body holds still and the game adds the gentle hover bob with a tween; the gift then stays in
the hands. Her strip is much smaller than the heroes', so its stair-stepped outline is rounded.

Needs Pillow, numpy and scipy. Outputs:
  src/assets/angel/angel-smooth.png  sprite sheet (cells side by side, row-major)
  src/scenes/angel/angelSheet.ts     cell size, origin, hands and animation frame ranges
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import process_hero as hero  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'art' / 'angel-raw'
OUT_PNG = ROOT / 'src' / 'assets' / 'angel' / 'angel-smooth.png'
OUT_TS = ROOT / 'src' / 'scenes' / 'angel' / 'angelSheet.ts'
PREVIEW = ROOT / 'art' / 'angel-preview.png'

# Halo top to robe hem of the first hover frame: source pixels → native pixels (hero is 64).
SOURCE_HEIGHT = 300
NATIVE_HEIGHT = 84
COLUMNS = 8
SMOOTH_FACTOR = hero.SMOOTH_FACTOR
# Source pixels the outline and the shading are softened over, against the strip's stair-steps.
OUTLINE_BLUR = 1.5
SHADE_BLUR = 0.6
MIN_PIECE = 150  # connected pieces smaller than this (source px) are dropped; the halo is bigger
# Where the cupped hands are in the first hover frame, in source pixels.
HANDS_SOURCE = (240, 476)


@dataclass
class Strip:
    file: str
    anim: str
    frames: int


STRIPS = [
    Strip('hover.webp', 'hover', 6),
]


@dataclass
class Frame:
    img: Image.Image  # native size, only used to line the frames up
    smooth: Image.Image
    anchor_x: int
    ground_y: int


def pinkish(crop: Image.Image) -> np.ndarray:
    """Where the drawing is pink: smudges where background met figure (behind her back, round the
    halo, under the hem). Nothing of hers is: her reds and browns have much less blue than green."""
    r, g, b = np.moveaxis(np.asarray(crop).astype(int), -1, 0)
    return ndi.binary_dilation((r - g > 40) & (b >= g - 12) & (r > 80))


def drop_pink(crop: Image.Image, mask: Image.Image) -> Image.Image:
    """The mask without the pink smudges at the figure's edge, or the specks they leave behind."""
    inside = np.asarray(mask) > 0
    keep = ndi.binary_fill_holes(inside & ~pinkish(crop)) & inside
    label, n = ndi.label(keep)
    sizes = ndi.sum_labels(keep, label, range(1, n + 1))
    return Image.fromarray(np.isin(label, 1 + np.flatnonzero(sizes >= MIN_PIECE)).astype('uint8') * 255)


def smooth_frame(crop: Image.Image, mask: Image.Image, size: tuple[int, int]) -> Image.Image:
    """The frame at `size` in her own colours, inside an outline with its stair-steps rounded off."""
    inside = np.asarray(mask) > 0
    # Pixels outside, and pink ones inside, take the figure's nearest colour, so nothing of the
    # background shows in the soft edges.
    near = ndi.distance_transform_edt(~inside | pinkish(crop), return_distances=False, return_indices=True)
    rgb = np.asarray(crop).astype(float)[tuple(near)]
    rgb = np.stack([ndi.gaussian_filter(rgb[..., c], SHADE_BLUR) for c in range(3)], -1)
    colour = Image.fromarray(rgb.clip(0, 255).astype('uint8')).resize(size, Image.LANCZOS)
    colour = colour.filter(ImageFilter.UnsharpMask(1, 70, 0))
    up = 4
    soft = Image.fromarray(ndi.gaussian_filter(inside.astype('float32'), OUTLINE_BLUR))
    soft = np.asarray(soft.resize((crop.width * up, crop.height * up), Image.BICUBIC))
    # A steep slope rather than a hard step at the half-way line keeps thin feather tips.
    alpha = ((soft - 0.42) * 6 + 0.5).clip(0, 1)
    colour.putalpha(Image.fromarray((alpha * 255).astype('uint8')).resize(size, Image.BOX))
    return Image.composite(colour, Image.new('RGBA', size), colour.getchannel('A').point(lambda v: 255 if v else 0))


def load() -> tuple[list[Frame], dict[str, tuple[int, int]], tuple[int, int]]:
    scale = NATIVE_HEIGHT / SOURCE_HEIGHT
    frames: list[Frame] = []
    anims: dict[str, tuple[int, int]] = {}
    hands = (0, 0)
    for strip in STRIPS:
        src = Image.open(RAW / strip.file).convert('RGB')
        masks = hero.find_frames(src, strip.frames)
        start = len(frames)
        for i, m in enumerate(masks):
            crop, mask = hero.frame_source(src, m)
            mask = drop_pink(crop, mask)
            img = hero.shrink_frame(crop, mask, scale)
            smooth = smooth_frame(crop, mask, (img.width * SMOOTH_FACTOR, img.height * SMOOTH_FACTOR))
            f = Frame(img, smooth, hero.feet_anchor_x(img), hero.opaque_bounds(img)[3])
            if not frames:
                # Map the hands from source pixels into this frame, relative to its hem.
                x0 = m.getbbox()[0]
                hands = (
                    round((HANDS_SOURCE[0] - x0) * scale) - f.anchor_x,
                    round(HANDS_SOURCE[1] * scale) - f.ground_y,
                )
            frames.append(f)
        anims[strip.anim] = (start, len(frames) - 1)
    return frames, anims, hands


def pack(frames: list[Frame]) -> tuple[Image.Image, int, int, int, int]:
    b = [hero.opaque_bounds(f.img) for f in frames]
    half = max(max(f.anchor_x - bb[0], bb[2] - f.anchor_x) for f, bb in zip(frames, b)) + 1
    up = max(f.ground_y - bb[1] for f, bb in zip(frames, b))
    cell_w, cell_h = half * 2, up + 2
    rows = (len(frames) + COLUMNS - 1) // COLUMNS
    cols = min(COLUMNS, len(frames))
    k = SMOOTH_FACTOR
    sheet = Image.new('RGBA', (cell_w * cols * k, cell_h * rows * k), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        cx, cy = (i % COLUMNS) * cell_w, (i // COLUMNS) * cell_h
        # Only the cell's own area: the frame image is the strip's full height.
        x, y = (half - f.anchor_x) * k, (up - f.ground_y) * k
        sheet.paste(f.smooth.crop((-x, -y, cell_w * k - x, cell_h * k - y)), (cx * k, cy * k))
    return sheet, cell_w, cell_h, half, up


def write_ts(cw: int, ch: int, ox: int, oy: int, hands: tuple[int, int], anims: dict[str, tuple[int, int]]) -> None:
    rows = '\n'.join(f'    {k}: {{ start: {a}, end: {b} }},' for k, (a, b) in anims.items())
    OUT_TS.write_text(
        f"""// Generated by scripts/art/process_angel.py from art/angel-raw/. Do not edit by hand.

/**
 * Angel sprite sheet layout: equal cells, row-major, robe hem of every frame at (originX, originY).
 * All in native pixels; the sheet itself has `density` pixels to each.
 */
export const ANGEL_SHEET = {{
  density: {SMOOTH_FACTOR},
  frameWidth: {cw},
  frameHeight: {ch},
  originX: {ox},
  originY: {oy},
  /** Cupped hands, in native pixels from the robe hem. */
  handsX: {hands[0]},
  handsY: {hands[1]},
  anims: {{
{rows}
  }},
}} as const;
"""
    )


def write_preview(sheet: Image.Image, oy: int, ox: int, cw: int, hands: tuple[int, int]) -> None:
    k = SMOOTH_FACTOR
    cw *= k
    out = Image.new('RGBA', (sheet.width, sheet.height * 2), (60, 52, 90, 255))
    out.paste((236, 226, 196, 255), (0, sheet.height, sheet.width, sheet.height * 2))
    for row in (0, sheet.height):
        out.alpha_composite(sheet, (0, row))
        for i in range(sheet.width // cw):
            hx, hy = i * cw + (ox + hands[0]) * k, row + (oy + hands[1]) * k
            out.paste((255, 0, 0, 255), (hx, hy, hx + k, hy + k))
    out.save(PREVIEW)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--preview', action='store_true')
    args = ap.parse_args()
    frames, anims, hands = load()
    sheet, cw, ch, ox, oy = pack(frames)
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT_PNG, optimize=True)
    write_ts(cw, ch, ox, oy, hands, anims)
    if args.preview:
        write_preview(sheet, oy, ox, cw, hands)
    print(f'{len(frames)} frames, cell {cw}x{ch}, hands {hands}', file=sys.stderr)


if __name__ == '__main__':
    main()
