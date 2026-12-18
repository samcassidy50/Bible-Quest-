#!/usr/bin/env python3
"""
Builds a foe sheet from its spec (art/foe-specs/<id>.json) with the body-plan rig.

    PY=C:/ComfyUI/ComfyUI_windows_portable/python_embeded/python.exe
    $PY scripts/art/foe_rig/build.py <id>... --rig            # grey-box rig preview only (no AI)
    $PY scripts/art/foe_rig/build.py <id>... [--finish parts|frames]  # final art (ComfyUI on :8188)
    $PY scripts/art/foe_rig/build.py <id>... --bakeoff        # both finishers side by side
    $PY scripts/art/foe_rig/build.py --registry               # only rewrite the generated registry

--rig writes art/foe-rig/<id>-rig.png (contact sheet, 4x) and <id>-rig.gif (every row, 4x).
A finish writes src/assets/foes/<id>.png (the game sheet: 128px cells, 8 columns, rows idle 8,
attack 8, hurt 4, death 8, facing left, ground line y=120), art/foe-rig/<id>-<finisher>.png/.gif,
and rewrites src/core/content/rigFoes.generated.ts so the game knows the sprite. --bakeoff also
writes the other finisher's sheet to src/assets/foes/variants/<id>@<finisher>.png for the gallery
(?scene=foes&bakeoff=1). The spec's `finisher` picks which one the game uses.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from plans import ROWS, build as build_plan  # noqa: E402
from rig import CELL, GY, apply_effects, colourize, hexrgb  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SPECS = ROOT / 'art' / 'foe-specs'
PREVIEW = ROOT / 'art' / 'foe-rig'
ASSETS = ROOT / 'src' / 'assets' / 'foes'
VARIANTS = ASSETS / 'variants'
REGISTRY = ROOT / 'src' / 'core' / 'content' / 'rigFoes.generated.ts'
COLS = 8


def load_spec(fid: str) -> dict:
    spec = json.loads((SPECS / f'{fid}.json').read_text(encoding='utf-8'))
    assert spec['id'] == fid, f'{fid}: id in the file is {spec["id"]}'
    return spec


def rig_frames(spec: dict):
    """Grey-box frames: [(row, i, rgba native, pose)]."""
    rig, rows, meta = build_plan(spec)
    out = []
    for row in ROWS:
        assert len(rows[row]) == ROWS[row], f'{row} has {len(rows[row])} frames'
        for i, pose in enumerate(rows[row]):
            label, _, RY = rig.render(pose)
            img = colourize(rig, label, RY, spec['palette'])
            out.append((row, i, apply_effects(img, pose.effects), pose))
    return rig, rows, meta, out


def sheet(frames: list[tuple[str, int, np.ndarray]]) -> Image.Image:
    im = Image.new('RGBA', (CELL * COLS, CELL * len(ROWS)), (0, 0, 0, 0))
    for r, row in enumerate(ROWS):
        for row_name, i, img, *_ in frames:
            if row_name == row:
                im.paste(Image.fromarray(img, 'RGBA'), (i * CELL, r * CELL))
    return im


def previews(name: str, frames, bg=(120, 118, 128)) -> None:
    PREVIEW.mkdir(parents=True, exist_ok=True)
    sh = sheet(frames)
    back = Image.new('RGBA', sh.size, (*bg, 255))
    for r in range(len(ROWS)):  # ground line per row
        for x in range(sh.width):
            back.putpixel((x, r * CELL + GY), (90, 88, 98, 255))
    back.alpha_composite(sh)
    back.resize((sh.width * 4, sh.height * 4), Image.NEAREST).save(PREVIEW / f'{name}.png')
    gif = []
    for row_name, i, img, *_ in frames:
        f = Image.new('RGBA', (CELL, CELL), (*bg, 255))
        f.alpha_composite(Image.fromarray(img, 'RGBA'))
        gif.append(f.convert('RGB').resize((CELL * 4, CELL * 4), Image.NEAREST))
    gif[0].save(PREVIEW / f'{name}.gif', save_all=True, append_images=gif[1:], duration=110, loop=0)


def metrics(frames, meta: dict) -> dict:
    """Numbers FoeSprite needs, measured from the frames (feet at (64, 120))."""
    rest = frames[0][2][..., 3] > 0
    ys, xs = np.nonzero(rest)
    front = 0
    for row_name, _, img, *_ in frames:
        if row_name == 'attack':
            a = img[..., 3] > 0
            if a.any():
                front = max(front, 64 - int(np.nonzero(a)[1].min()))
    return {
        'bodyHeight': int(GY - ys.min()),
        'shadow': int(round((xs.max() - xs.min()) * 0.8)),
        'front': max(0, front),
        'gait': meta['gait'],
        'impact': meta['impact'],
    }


def write_registry() -> None:
    entries = []
    for path in sorted(SPECS.glob('*.json')):
        spec = json.loads(path.read_text(encoding='utf-8'))
        if not (ASSETS / f'{spec["id"]}.png').exists() or 'game' not in spec:
            continue
        variants = sorted(p.stem.split('@')[1] for p in VARIANTS.glob(f'{spec["id"]}@*.png'))
        g = spec['game']
        entries.append(
            f"  '{spec['id']}': {{\n"
            f"    plan: '{spec['plan']}',\n"
            f"    status: '{spec['status']}',\n"
            f"    voice: '{spec.get('voice', spec['plan'])}',\n"
            f"    finisher: '{spec['finisher']}',\n"
            f"    variants: [{', '.join(repr(v) for v in variants)}],\n"
            f"    bodyHeight: {g['bodyHeight']},\n"
            f"    shadow: {g['shadow']},\n"
            f"    front: {g['front']},\n"
            f"    gait: '{g['gait']}',\n"
            f"    impact: {g['impact']},\n"
            f'  }},'
        )
    ids = ', '.join(f"'{p.split(chr(39))[1]}'" for p in entries)
    REGISTRY.write_text(
        '// Generated by scripts/art/foe_rig/build.py from art/foe-specs/*.json. Do not edit by hand.\n'
        "import type { RigFoe } from './rigFoe';\n\n"
        f'export const RIG_FOE_IDS = [{ids}] as const;\n\n'
        'export const RIG_FOES: Record<(typeof RIG_FOE_IDS)[number], RigFoe> = {\n'
        + '\n'.join(entries)
        + '\n};\n',
        encoding='utf-8',
    )
    print('wrote', REGISTRY.relative_to(ROOT))


def save_spec_game(spec: dict, m: dict) -> None:
    path = SPECS / f'{spec["id"]}.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    data['game'] = m
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    spec['game'] = m


def finish(spec: dict, finisher: str):
    rig, rows, meta, grey = rig_frames(spec)
    if finisher == 'parts':
        from finish_parts import finish_parts

        frames = finish_parts(spec, rig, rows)
    else:
        from finish_frames import finish_frames

        frames = finish_frames(spec, rig, rows)
    return meta, frames


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('ids', nargs='*')
    ap.add_argument('--rig', action='store_true')
    ap.add_argument('--finish', choices=('parts', 'frames'))
    ap.add_argument('--bakeoff', action='store_true')
    ap.add_argument('--registry', action='store_true')
    a = ap.parse_args()
    for fid in a.ids:
        spec = load_spec(fid)
        if a.rig:
            _, _, _, grey = rig_frames(spec)
            previews(f'{fid}-rig', grey)
            print(fid, 'rig preview ->', (PREVIEW / f'{fid}-rig.png').relative_to(ROOT))
            continue
        chosen = a.finish or spec['finisher']
        todo = ('parts', 'frames') if a.bakeoff else (chosen,)
        for fin in todo:
            meta, frames = finish(spec, fin)
            previews(f'{fid}-{fin}', frames)
            sh = sheet(frames)
            if fin == spec['finisher'] and (a.finish is None or a.finish == fin):
                ASSETS.mkdir(parents=True, exist_ok=True)
                sh.save(ASSETS / f'{fid}.png')
                save_spec_game(spec, metrics(frames, meta))
                print(fid, fin, '->', (ASSETS / f'{fid}.png').relative_to(ROOT), spec['game'])
            else:
                VARIANTS.mkdir(parents=True, exist_ok=True)
                sh.save(VARIANTS / f'{fid}@{fin}.png')
                print(fid, fin, '->', (VARIANTS / f'{fid}@{fin}.png').relative_to(ROOT))
    if a.registry or (a.ids and not a.rig):
        write_registry()


if __name__ == '__main__':
    main()
