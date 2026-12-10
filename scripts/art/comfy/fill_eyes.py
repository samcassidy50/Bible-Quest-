"""Copy a sheet's original eyes onto its 2x restyle, filled in solid. The original eyes are pale
outlines with a dark centre; they are found inside a box per frame, filled solid (holes closed) and
painted at 2x over the restyle after wiping its own bright eye pixels in that box.
Usage: fill_eyes.py <original 128px sheet> <restyled 256px sheet> <out.png> <x0,y0,x1,y1 box in original cell px>
       <row:frame,...>   (env EYE_COLOR=r,g,b)"""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, binary_fill_holes, label

ORIG, NEW, OUT, BOX, FRAMES = sys.argv[1:6]
x0, y0, x1, y1 = [int(v) for v in BOX.split(",")]
color = tuple(int(v) for v in os.environ.get("EYE_COLOR", "232,214,255").split(","))
o = np.array(Image.open(ORIG).convert("RGBA")).astype(int)
n = np.array(Image.open(NEW).convert("RGBA"))
done = 0
for rc in FRAMES.split(","):
    r, c = [int(v) for v in rc.split(":")]
    cell = o[r * 128:(r + 1) * 128, c * 128:(c + 1) * 128]
    lum = cell[..., :3].mean(2)
    m = np.zeros(lum.shape, bool)
    m[y0:y1, x0:x1] = (cell[y0:y1, x0:x1, 3] > 0) & (lum[y0:y1, x0:x1] > 120)
    lab, k = label(binary_dilation(m, iterations=1))
    if k == 0:
        continue
    sizes = [(lab == i).sum() for i in range(1, k + 1)]
    keep = np.zeros_like(m)
    for i in np.argsort(sizes)[::-1][:2]:           # the two biggest blobs are the eyes
        keep |= binary_fill_holes(lab == i + 1)
    eye = np.kron(keep, np.ones((2, 2), bool))      # to 2x
    ny, nx = r * 256, c * 256
    sub = n[ny:ny + 256, nx:nx + 256]
    bx = np.zeros(eye.shape, bool); bx[y0 * 2:y1 * 2, x0 * 2:x1 * 2] = True
    sl = sub[..., :3].astype(int).mean(2)
    dark = bx & (sub[..., 3] > 0) & (sl < 90)
    fill = np.median(sub[..., :3][dark], axis=0).astype(np.uint8) if dark.any() else np.array([30, 20, 60], np.uint8)
    wipe = bx & (sub[..., 3] > 0) & (sl > 130)      # the restyle's own pale eye pixels
    sub[..., :3][wipe] = fill
    sub[..., :3][eye & (sub[..., 3] > 0)] = color
    done += 1
Image.fromarray(n).save(OUT)
print("eyes drawn on", done, "frames")
