"""
Finisher A, "one pose cut into parts": the AI redraws the rig's rest pose once; every finished
pixel is given to the rig part that owns it, and each frame is drawn by moving those textured
parts exactly as the rig moves them. Every frame has the same detail, so nothing flickers.
Hidden bits of a part (a far leg behind the body) are filled from the nearest finished pixel of
that part.
"""

from __future__ import annotations

import numpy as np

from finish_common import grey, guide, lock, make_palette, outline, run, shrink, snap
from rig import CELL, Pose, apply_effects


def _fill(tex: np.ndarray, known: np.ndarray, want: np.ndarray) -> np.ndarray:
    """Grow known pixels outward until every wanted pixel has a colour."""
    tex, known = tex.copy(), known.copy()
    for _ in range(CELL):
        todo = want & ~known
        if not todo.any():
            break
        grown = known.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            src = np.roll(np.roll(known, dy, 0), dx, 1)
            take = todo & src & ~grown
            tex[take] = np.roll(np.roll(tex, dy, 0), dx, 1)[take]
            grown |= take
        if (grown == known).all():
            break
        known = grown
    return tex


def finish_parts(spec: dict, rig, rows) -> list:
    fin = spec.get('finish', {})
    rest = Pose(root_pivot=rows['idle'][0].root_pivot)
    g, label = grey(rig, rest, spec)
    mask = g[..., 3] > 0
    ai = shrink(run(guide(g), spec, f'{spec["id"]}_rest', fin.get('denoise', 0.62), fin.get('control', 0.75)))
    pal = make_palette(ai, mask, fin.get('colors', 14))
    F = snap(ai, pal)
    F = lock(np.dstack([F, np.full(F.shape[:2], 255, np.uint8)]), g, label, rig)[..., :3]

    full = rig.rest_masks()
    tex = {}
    for p in rig.parts:
        vis = label == rig.index[p.name]
        t = np.zeros((CELL, CELL, 3), np.uint8)
        t[vis] = F[vis]
        if not vis.any():  # wholly hidden at rest: use its rig colour
            gl, _ = grey(rig, rest, spec)
            t[:] = gl[..., :3].max(axis=(0, 1))
            vis = full[p.name]
        tex[p.name] = _fill(t, vis, full[p.name] | vis)

    frames = []
    for row in ('idle', 'attack', 'hurt', 'death'):
        for i, pose in enumerate(rows[row]):
            lab, RX, RY = rig.render(pose)
            out = np.zeros((CELL, CELL, 4), np.uint8)
            ix = np.clip(np.floor(RX).astype(int), 0, CELL - 1)
            iy = np.clip(np.floor(RY).astype(int), 0, CELL - 1)
            for p in rig.parts:
                m = lab == rig.index[p.name]
                if m.any():
                    out[m, :3] = tex[p.name][iy[m], ix[m]]
                    out[m, 3] = 255
            out = outline(out, spec)
            frames.append((row, i, apply_effects(out, pose.effects), pose))
    return frames
