"""Attack 4 and 5: the comet leaves the outstretched hand, then flies farther left. Run from the repo
root with ComfyUI's Python, after green_arms.py. Both canvases are 384px wider on the left."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

D = "art/foe-wip/leaf-wisp-qwen"
PAD = 384
full = np.asarray(Image.open(f"{D}/attack-3.png").convert("RGB").resize((1024, 1024), Image.LANCZOS)).astype(float)
body = Image.open(f"{D}/throw/green.png").convert("RGB").resize((1024, 1024), Image.LANCZOS)
bg = np.median(np.concatenate([full[:8].reshape(-1, 3), full[-8:].reshape(-1, 3)]), 0)

# the comet's side of the picture, stopping short of the face and the twig hand
region = Image.new("L", (1024, 1024))
ImageDraw.Draw(region).polygon([(140, 390), (408, 390), (408, 462), (372, 500), (395, 650), (140, 650)], fill=255)
dist = np.sqrt(((full - bg) ** 2).sum(2))
alpha = ndi.binary_fill_holes(dist > 24) & (np.asarray(region) > 0)
x = np.mgrid[0:1024, 0:1024][1]
alpha &= ~((x > 385) & (full[..., 0] + full[..., 2] < 200))      # scraps of the face's dark outline
lab, n = ndi.label(alpha)
alpha &= np.isin(lab, [i for i in range(1, n + 1) if (lab == i).sum() > 120])
alpha = ndi.gaussian_filter(alpha.astype(float), 0.8)
comet = Image.fromarray(np.dstack([full, alpha * 255]).astype(np.uint8), "RGBA")

# level the comet so its tail points right, at the hand, rather than up at the eye
comet = comet.crop(comet.getbbox()).rotate(-27, Image.BICUBIC, expand=True)
comet = comet.crop(comet.getbbox())
HAND = (262, 548)                       # just past the fingertips, in the body picture


def frame(flight):
    canvas = Image.new("RGBA", (1024 + PAD, 1024), tuple(int(v) for v in bg) + (255,))
    canvas.paste(body, (PAD, 0))
    canvas.alpha_composite(comet, (PAD + HAND[0] - comet.width - flight, HAND[1] - comet.height // 2))
    return canvas.convert("RGB")


four, five = frame(0), frame(300)
four.save(f"{D}/final/attack-3.png")
five.save(f"{D}/final/attack-4.png")
both = Image.new("RGB", ((1024 + PAD) * 2 + 16, 1024), (60, 60, 60))
both.paste(four, (0, 0))
both.paste(five, (1024 + PAD + 16, 0))
draw = ImageDraw.Draw(both)
draw.text((20, 20), "attack 4", fill="black", font_size=44)
draw.text((1024 + PAD + 36, 20), "attack 5", fill="black", font_size=44)
both.resize((both.width // 2, 512), Image.LANCZOS).save(f"{D}/attack-4-and-5.png")
