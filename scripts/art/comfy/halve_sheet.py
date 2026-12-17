"""Reduce a 2x restyle sheet (256px cells) to the game's 128px cells: premultiplied box filter, then
snap every pixel to one shared 32-colour palette. Usage: halve_sheet.py <in.png> <out.png>"""
import sys
import numpy as np
from PIL import Image

a = np.array(Image.open(sys.argv[1]).convert("RGBA")).astype(float)
al = a[..., 3:4] / 255
rgb = a[..., :3] * al
box = lambda x: x.reshape(x.shape[0] // 2, 2, x.shape[1] // 2, 2, x.shape[2]).mean((1, 3))
A = box(al); R = box(rgb) / np.maximum(A, 1e-6)
fg = A[..., 0] > 0.5
pal_img = Image.fromarray(R[fg].astype(np.uint8).reshape(-1, 1, 3)).quantize(32, method=Image.MEDIANCUT)
pal = np.array(pal_img.getpalette()[:96]).reshape(-1, 3)
snap = pal[((R[..., None, :] - pal[None, None]) ** 2).sum(3).argmin(2)].astype(np.uint8)
out = np.dstack([snap, (fg * 255).astype(np.uint8)]); out[~fg] = 0
Image.fromarray(out).save(sys.argv[2])
