"""Turn the green moss on the golem's raised arm into stone grey (in the keyed 1024px image)."""
import sys
import numpy as np
from PIL import Image
a = np.array(Image.open(sys.argv[1]).convert("RGB")).astype(float)
x0, x1, y0, y1 = 600, 830, 390, 680           # the raised arm
box = np.zeros(a.shape[:2], bool); box[y0:y1, x0:x1] = True
r, g, b = a[..., 0], a[..., 1], a[..., 2]
magenta = (r > 200) & (b > 200) & (g < 80)
green = box & ~magenta & (b < np.minimum(r, g) - 6)
lum = a.mean(2)
grey = np.clip(lum * 1.1 + 8, 0, 255)
for c, k in enumerate((1.0, 1.0, 1.04)):
    a[..., c] = np.where(green, np.clip(grey * k, 0, 255), a[..., c])
Image.fromarray(a.astype(np.uint8)).save(sys.argv[2])
print("recoloured", int(green.sum()), "px")
