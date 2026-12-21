#!/usr/bin/env python3
"""
Builds the girl hero's sheet at several pixel levels for the Pixel lab page (dev only:
`npm run dev`, then open /pixel-lab.html).

    python scripts/art/pixel_levels.py             # the girl
    python scripts/art/pixel_levels.py --hero boy  # the boy

Each level is the same build as process_hero.py at a different standing height (in pixels), made
two ways: "smooth" (each pixel the average of its patch, what the game does now) and "pixel"
(each pixel the most common colour of its patch, plus a dark 1 px outline). "Original" is
ChatGPT's own resolution with no colour reduction. Nothing here touches the game's sheets.

Writes art/pixel-lab/<hero>/<level>.png (the original as .webp) and art/pixel-lab/<hero>/manifest.json (gitignored).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import process_hero as ph  # noqa: E402

OUT = ph.ROOT / 'art' / 'pixel-lab'
HEIGHTS = [256, 160, 128, 96, 64]


def build(sources, height: int, method: str, palette: bool) -> tuple:
    """One sheet: every strip shrunk so the standing hero is `height` px tall."""
    ph.NATIVE_HEIGHT = height
    ph.SHRINK = 'mode' if method == 'pixel' else 'box'
    ph.OUTLINE = method == 'pixel'
    ph.MIN_SPECK = max(1, round(6 * (height / 64) ** 2))
    base = height / ph.IDLE_SOURCE_HEIGHT
    k = height / 64  # leans and bobs are written in 64 px units
    frames: list[ph.Frame] = []
    for strip, parts in sources:
        strip = replace(
            strip,
            lean=[round(v * k) for v in strip.lean] if strip.lean else None,
            bob=[round(v * k) for v in strip.bob] if strip.bob else None,
        )
        scale = base / strip.rel_scale
        shrunk = [ph.shrink_frame(crop, mask, scale) for crop, mask in parts]
        if strip.lean:
            shrunk = [ph.lean(img, s) for img, s in zip(shrunk, strip.lean)]
        grounds = ph.bob_grounds(shrunk, strip.bob) if strip.bob else None
        ground = max(ph.opaque_bounds(s)[3] for s in shrunk)
        anchors = ph.strip_anchors(strip, shrunk)
        for i, (name, img, ax) in enumerate(zip(strip.names, shrunk, anchors)):
            if name:
                frames.append(ph.Frame(name, img, ax, grounds[i] if grounds else ground))
    if hasattr(ph.use_girl, 'order') and ph.STRIPS is ph.GIRL_STRIPS:
        frames = ph.in_boy_order(frames, ph.use_girl.order)  # type: ignore[attr-defined]
    if palette:
        pal = ph.shared_palette(frames)
        for f in frames:
            f.img = ph.snap_to_palette(f.img, pal)
    return ph.pack(frames), [f.name for f in frames]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--hero', choices=['boy', 'girl'], default='girl')
    args = ap.parse_args()
    if args.hero == 'girl':
        ph.use_girl()
    out = OUT / args.hero
    out.mkdir(parents=True, exist_ok=True)
    t = time.time()
    # Finding and cleaning each frame is the slow part, so it is done once for every level.
    sources = []
    for strip in ph.STRIPS:
        src = ph.Image.open(ph.RAW / strip.file).convert('RGB')
        masks = ph.find_frames(src, len(strip.names))
        sources.append((strip, [ph.frame_source(src, m) for m in masks]))
    ph.MODE_PALETTE = ph.source_palette([part for _, parts in sources for part in parts])
    print(f'frames found ({time.time() - t:.0f}s)', file=sys.stderr)

    levels = [('original', ph.IDLE_SOURCE_HEIGHT, 'smooth', False)]
    for h in HEIGHTS:
        levels += [(f'{h}-smooth', h, 'smooth', True), (f'{h}-pixel', h, 'pixel', True)]
    manifest = {'hero': args.hero, 'gameHeight': 64, 'levels': []}
    for key, h, method, palette in levels:
        (sheet, cw, ch, ox, oy), names = build(sources, h, method, palette)
        # The original is huge as PNG; lossless WebP keeps every pixel at about half the size.
        ext = 'webp' if key == 'original' else 'png'
        if ext == 'webp':
            sheet.save(out / f'{key}.webp', lossless=True, quality=100, method=4)
        else:
            sheet.save(out / f'{key}.png', optimize=True)
        manifest['levels'].append(
            {
                'key': key,
                'height': h,
                'method': 'original' if key == 'original' else method,
                'url': f'/art/pixel-lab/{args.hero}/{key}.{ext}?v={int((out / f"{key}.{ext}").stat().st_mtime)}',
                'frameWidth': cw,
                'frameHeight': ch,
                'originX': ox,
                'originY': oy,
                'columns': ph.COLUMNS,
                'frames': names,
            }
        )
        print(f'{key}: cell {cw}x{ch} ({time.time() - t:.0f}s)', file=sys.stderr)
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=1))


if __name__ == '__main__':
    main()
