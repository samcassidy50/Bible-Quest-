"""Extend a wisp's attack row so its energy ball leaves the wisp and flies across the cell as pixel art.
The sheet gets 12 columns (128px cells). After frame L (the last attack frame with the ball drawn on the
wisp) K new frames are added: the wisp follows through (its remaining attack frames, then its idle pose)
while a pixel-art ball (a drawn circle in the ball's colours, with a short trail) travels from where the
baked ball was to `endx` and accelerates. The last frame is the impact.
Usage: add_throw.py <sheet> <out> L dx dy r color core [K=4] [endx=-36] [attack frames in the sheet=8]
  dx, dy: ball centre in native px from the feet (64,112) on frame L; colours as r,g,b."""
import sys
import numpy as np
from PIL import Image

src, out = sys.argv[1:3]
L, dx, dy, r = int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
col = np.array([int(v) for v in sys.argv[7].split(",")]); core = np.array([int(v) for v in sys.argv[8].split(",")])
K = int(sys.argv[9]) if len(sys.argv) > 9 else 4
endx = float(sys.argv[10]) if len(sys.argv) > 10 else -36
CELL, COLS_OUT = 128, 12
rim = (col * 0.62).astype(int)
sheet = Image.open(src).convert("RGBA")
a = np.array(sheet)
n_attack = int(sys.argv[11]) if len(sys.argv) > 11 else 8
cells = [a[CELL:2 * CELL, c * CELL:(c + 1) * CELL].copy() for c in range(n_attack)]
idle0 = a[0:CELL, 0:CELL].copy()
yy, xx = np.mgrid[0:CELL, 0:CELL]


def stamp(frame, cx, cy, rad, solid=True, alpha=1.0):
    d = np.hypot(xx - cx, yy - cy)
    m = d <= rad
    if not m.any():
        return
    px = np.zeros((CELL, CELL, 3), int)
    px[...] = col
    px[d <= rad * 0.75] = col
    px[d <= rad * 0.45] = core
    px[d > rad - 1.1] = rim
    hl = np.hypot(xx - (cx - rad * 0.3), yy - (cy - rad * 0.3)) <= max(1.0, rad * 0.2)
    px[hl & m] = (core + 255) // 2
    for ch in range(3):
        frame[..., ch][m] = np.where(alpha >= 1, px[..., ch][m], (frame[..., ch][m] * (1 - alpha) + px[..., ch][m] * alpha).astype(int))
    frame[..., 3][m] = np.maximum(frame[..., 3][m], int(255 * alpha) if alpha < 1 else 255)


sx, sy = 64 + dx, 112 + dy
ex = 64 + endx
new = [c for c in cells[: L + 1]]
for t in range(1, K + 1):
    body_i = L + t
    body = cells[body_i].copy() if body_i < len(cells) and t <= 2 else idle0.copy()
    k = (t / K) ** 1.4
    cx = sx + (ex - sx) * k
    cy = sy + (112 - 40 - sy) * 0.0 + 4 * k                # a slight drop toward the hero's chest
    for j in (3, 2, 1):                                     # a short trail behind the ball
        p = max(0.0, k - j * 0.07)
        if p > 0:
            stamp(body, sx + (ex - sx) * p + j * 2, sy + 4 * p, r * (1 - j * 0.18), alpha=0.35)
    stamp(body, cx, cy, r)
    new.append(body)
rest = [cells[i] for i in range(L + 1, len(cells))][:0]
out_a = np.zeros((4 * CELL, COLS_OUT * CELL, 4), np.uint8)
for row in (0, 2, 3):
    out_a[row * CELL:(row + 1) * CELL, : a.shape[1]] = a[row * CELL:(row + 1) * CELL]
for i, f in enumerate(new):
    out_a[CELL:2 * CELL, i * CELL:(i + 1) * CELL] = f
Image.fromarray(out_a).save(out)
print("attack frames:", len(new))
