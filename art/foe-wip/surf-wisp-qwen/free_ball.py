"""Attack 6: the ball has left the wisp. The body is attack 7's (no ball), the ball is cut from
free/idle-0.png, and the frame is wider than the others so there is clear space between them.
Run from the repo root with ComfyUI's Python; writes attack-5.png."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

D = "art/foe-wip/surf-wisp-qwen"
def load(p):
    return np.asarray(Image.open(p).convert("RGB").resize((1024, 1024), Image.LANCZOS)).astype(float)
def mask(a):
    """Everything that is not the flat grey behind it, holes (the ball's white middle) filled."""
    grey = np.median(a[:40, :40].reshape(-1, 3), axis=0)
    m = np.abs(ndi.median_filter(a, size=(3, 3, 1)) - grey).max(axis=2) > 22
    return ndi.binary_fill_holes(ndi.binary_opening(m)), grey

body, free = load(f"{D}/attack-6.png"), load(f"{D}/free/idle-0.png")
bm, grey = mask(body)
fm, fgrey = mask(free)
fm[:, 460:] = False                                     # the ball and its tail only
ys, xs = np.nonzero(fm)
y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
orb = free[y0:y1, x0:x1]
alpha = ndi.gaussian_filter(fm[y0:y1, x0:x1].astype(float), 0.8)[..., None]

PAD, GAP = 320, 90
out = np.empty((1024, 1024 + PAD, 3))
out[:] = grey
out[:, PAD:][bm] = body[bm]
by, bx = np.nonzero(bm)
left = max(8, PAD + bx.min() - GAP - (x1 - x0))
top = 590 - (y1 - y0) // 2                              # level with the ball of the frame before
region = out[top:top + (y1 - y0), left:left + (x1 - x0)]
out[top:top + (y1 - y0), left:left + (x1 - x0)] = region * (1 - alpha) + orb * alpha
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(f"{D}/attack-5.png")
print("ball", x1 - x0, "x", y1 - y0, "at", left, top, "body starts", PAD + bx.min())
