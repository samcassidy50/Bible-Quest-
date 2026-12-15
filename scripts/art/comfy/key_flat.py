"""Replace the flat background (and flat ground shadow) of a generated 1024px sprite with magenta, for
creatures whose body is the same grey as the background. The background is perfectly flat while the
sprite is speckled, so local flatness separates them. Then build_from_scratch.py with KEY_DIST=60."""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import maximum_filter, minimum_filter, binary_opening, label
SRC, OUT = sys.argv[1], sys.argv[2]
a = np.array(Image.open(SRC).convert("RGB")).astype(int)
g = a.mean(2)
bgc0 = np.median(np.concatenate([a[:8, :8].reshape(-1, 3), a[:8, -8:].reshape(-1, 3)]), axis=0)
flat = ((maximum_filter(g, 9) - minimum_filter(g, 9)) < 10) & (
    (np.abs(a - bgc0).sum(2) < 30) | ((np.abs(a - bgc0 * 0.62).sum(2) < 40) & (np.arange(1024)[:, None] > int(os.environ.get('SHADOW_Y', 0)))))   # background or its ground shadow
lab, n = label(flat)
big = np.zeros_like(flat)
for i in range(1, n + 1):          # only big flat areas: the background, the shadow, the gaps
    m = lab == i
    if m.sum() > int(os.environ.get('MIN_AREA', 3000)): big |= m
a[big] = (255, 0, 255)
# thin anti-aliased halo: grey-ish pixels within 6px of the keyed area
from scipy.ndimage import binary_dilation
near = binary_dilation(big, iterations=6)
bgc = bgc0
halo = binary_dilation(big, iterations=14) & ~big & ((np.abs(a - bgc).sum(2) < 60) | ((np.abs(a - bgc0 * 0.62).sum(2) < 50) & (np.arange(1024)[:, None] > int(os.environ.get('SHADOW_Y', 0)))))
a[halo] = (255, 0, 255)
Image.fromarray(a.astype(np.uint8)).save(OUT)
