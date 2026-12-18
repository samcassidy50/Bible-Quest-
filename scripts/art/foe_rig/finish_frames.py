"""
Finisher B, "redraw every frame": each rig frame (without its effects) is redrawn by the AI with
the same seed and prompt, kept inside that frame's silhouette and snapped to the palette of the
first idle frame. Motion can look more natural, but small details can change from frame to
frame. Effects (flash, dissolve, dust) are added after.
"""

from __future__ import annotations

import numpy as np

from finish_common import grey, guide, lock, make_palette, outline, run, shrink, snap
from rig import apply_effects


def finish_frames(spec: dict, rig, rows) -> list:
    fin = spec.get('finish', {})
    pal = None
    frames = []
    for row in ('idle', 'attack', 'hurt', 'death'):
        for i, pose in enumerate(rows[row]):
            g, label = grey(rig, pose, spec)
            mask = g[..., 3] > 0
            ai = shrink(run(guide(g), spec, f'{spec["id"]}_{row}{i}', fin.get('frameDenoise', 0.5), fin.get('control', 0.75)))
            if pal is None:
                pal = make_palette(ai, mask, fin.get('colors', 14))
            out = np.zeros_like(g)
            out[mask, :3] = snap(ai, pal)[mask]
            out[mask, 3] = 255
            out = outline(lock(out, g, label, rig), spec)
            frames.append((row, i, apply_effects(out, pose.effects), pose))
            print(f'  {spec["id"]} {row} {i}', flush=True)
    return frames
