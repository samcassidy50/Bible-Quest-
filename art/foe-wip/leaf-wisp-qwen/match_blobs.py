"""Erase the pieces of a redrawn frame that the guide does not have: python match_blobs.py
<guide sheet> <row> <col> <frame.png> <out.png>. Keeps, for each guide blob, the nearest drawn blob."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

guide, row, col, src, out = sys.argv[1:6]
row, col = int(row), int(col)
g = Image.open(guide).convert("RGBA").crop((col * 512, row * 512, (col + 1) * 512, (row + 1) * 512))
ga = np.asarray(g.resize((1024, 1024), Image.BICUBIC))[..., 3] > 100
a = np.asarray(Image.open(src).convert("RGB").resize((1024, 1024), Image.LANCZOS)).copy()
bg = np.median(np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3)]), 0)
m = np.stack([ndi.median_filter(a[..., i], 5) for i in range(3)], -1).astype(float)
fg = np.sqrt(((m - bg) ** 2).sum(2)) > 30
lab, n = ndi.label(ndi.binary_dilation(fg, iterations=3))
blobs = np.array(ndi.center_of_mass(fg, lab, range(1, n + 1)))
glab, gn = ndi.label(ga)
keep, free = [], set(range(n))
for c in ndi.center_of_mass(ga, glab, range(1, gn + 1)):
    best = min(free, key=lambda i: np.hypot(*(blobs[i] - c)))
    free.remove(best)
    keep.append(best + 1)
a[(lab > 0) & ~np.isin(lab, keep)] = bg
Image.fromarray(a).save(out)
print("kept", len(keep), "of", n)
