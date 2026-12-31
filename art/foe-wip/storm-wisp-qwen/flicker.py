"""Eight idle frames with the same body and flickering lightning, into final/idle-<i>.png.
Run from the repo root with ComfyUI's Python. The bolts are cut from idle-0.png and the cloud behind
them comes from nobolt/idle-0.png."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

D = "art/foe-wip/storm-wisp-qwen"
load = lambda p: np.asarray(Image.open(p).convert("RGB").resize((1024, 1024), Image.LANCZOS)).astype(float)
full, bare = load(f"{D}/idle-0.png"), load(f"{D}/nobolt/idle-0.png")
r, g, b = full[..., 0], full[..., 1], full[..., 2]
yellow = (r > 180) & (g > 130) & (r - b > 60)
yellow[380:500, 360:580] = False                        # the eyes
lab, n = ndi.label(ndi.binary_closing(yellow, iterations=3))
bolts = [ndi.binary_dilation(lab == i, iterations=9) for i in range(1, n + 1) if (lab == i).sum() > 300]
assert bolts, "no lightning found"
under = ndi.gaussian_filter(np.logical_or.reduce(bolts).astype(float), 1)[..., None]
body = full * (1 - under) + bare * under
YY, XX = np.mgrid[0:1024, 0:1024].astype(float)

# per bolt, one letter a frame: o as drawn, f flashing white, j jolted, - gone
PATTERNS = ["ofj-ofjo", "o-fjo-of", "jof-ofjo", "-ojfo-fo"]
for t in range(8):
    out = body.copy()
    for k, bolt in enumerate(bolts):
        state = PATTERNS[k % len(PATTERNS)][t]
        if state == "-":
            continue
        a = ndi.gaussian_filter(bolt.astype(float), 1)
        col = full.copy()
        if state == "f":
            col = col + (255 - col) * np.where(yellow[..., None], 0.75, 0.0)
        if state == "j":                                # kinked the other way for a moment
            dx = 11 * np.sin(YY / 14 + k) * np.ones_like(XX)
            dy = 8 * np.sin(XX / 13 + 2 * k)
            a = ndi.map_coordinates(a, [YY - dy, XX - dx], order=1)
            col = np.dstack([ndi.map_coordinates(col[..., i], [YY - dy, XX - dx], order=1) for i in range(3)])
        out = out * (1 - a[..., None]) + col * a[..., None]
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(f"{D}/final/idle-{t}.png")
print("bolts:", len(bolts))
