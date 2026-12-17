"""Restyle a 128px-cell third-party foe sheet at twice the resolution, keeping its layout and animation.
Every frame's sprite window (one square window per sheet, covering the sprite in every frame) goes on a
flat grey canvas, is redrawn by img2img (same seed and prompt for each frame), keyed, reduced to 2x
native pixels and snapped to one shared palette. The out sheet has 256px cells (the original's geometry x2).
Usage: restyle_sheet.py <sheet> <out.png> <comfy input dir> <comfy output dir> <prefix> <rows as idle,attack,hurt,death counts>
       <cols> <strength> "<prompt>"      (env: SEED, COLORS, EXTRA_NEG, WIN=x0,y0,size to override the window)"""
import json, os, sys, time, urllib.request
from collections import deque
import numpy as np
from PIL import Image

SRC, OUT, IN_DIR, OUT_DIR, PREFIX = sys.argv[1:6]
COUNTS = [int(x) for x in sys.argv[6].split(",")]
COLS = int(sys.argv[7]); STRENGTH = float(sys.argv[8]); PROMPT = sys.argv[9]
SEED = int(os.environ.get("SEED", 7)); COLORS = int(os.environ.get("COLORS", 32))
BG = (180, 179, 182); CELL = 128; K = 2
NEG = ("blurry, photo, realistic, 3d render, gradient, smooth shading, anti-aliasing, text, watermark, "
       "multiple characters, background scenery, human, person, ground shadow" + os.environ.get("EXTRA_NEG", ""))
base = "http://127.0.0.1:8188"
sheet = Image.open(SRC).convert("RGBA")
sa = np.array(sheet)

# one square window covering every sprite pixel of every frame
ys, xs = [], []
for r, n in enumerate(COUNTS):
    for c in range(n):
        al = sa[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL, 3] > 0
        if al.any():
            y, x = np.nonzero(al); ys += [y.min(), y.max()]; xs += [x.min(), x.max()]
if os.environ.get("WIN"):
    X0, Y0, W = [int(v) for v in os.environ["WIN"].split(",")]
else:
    side = max(max(xs) - min(xs), max(ys) - min(ys)) + 8
    W = min(CELL, (side + 3) // 4 * 4)
    X0 = min(max(0, (min(xs) + max(xs)) // 2 - W // 2), CELL - W)
    Y0 = min(max(0, max(ys) + 4 - W), CELL - W)
print("window", X0, Y0, W, flush=True)


def redraw(name):
    wf = {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "sd_xl_base_1.0.safetensors"}},
        "8": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": "pixel-art-xl.safetensors", "strength_model": 1.0, "strength_clip": 1.0}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": PROMPT, "clip": ["8", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": NEG, "clip": ["8", 1]}},
        "9": {"class_type": "LoadImage", "inputs": {"image": name + ".png"}},
        "10": {"class_type": "VAEEncode", "inputs": {"pixels": ["9", 0], "vae": ["1", 2]}},
        "5": {"class_type": "KSampler", "inputs": {"model": ["8", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["10", 0], "seed": SEED, "steps": 30, "cfg": 7.0, "sampler_name": "euler", "scheduler": "normal", "denoise": STRENGTH}},
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage", "inputs": {"images": ["6", 0], "filename_prefix": name + "_out"}},
    }
    req = urllib.request.Request(base + "/prompt", data=json.dumps({"prompt": wf}).encode(), headers={"Content-Type": "application/json"})
    pid = json.load(urllib.request.urlopen(req))["prompt_id"]
    while True:
        h = json.load(urllib.request.urlopen(base + "/history/" + pid))
        if pid in h:
            return Image.open(f"{OUT_DIR}/{h[pid]['outputs']['7']['images'][0]['filename']}").convert("RGB")
        time.sleep(1.5)


def dilate(m, r):
    out = m.copy()
    for _ in range(r):
        p = np.pad(out, 1)
        out = (p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
               | p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2])
    return out


def key(a, guide):
    """True where the pixel is sprite: not grey background reachable from the border, and inside the guide zone."""
    n = a.shape[0]
    sat = a.max(2) - a.min(2); lum = a.mean(2)
    bg_like = (sat < 30) & (lum > 110) | ~guide
    bg = np.zeros(bg_like.shape, bool); q = deque()
    for i in range(n):
        for (y, x) in ((0, i), (n - 1, i), (i, 0), (i, n - 1)):
            if bg_like[y, x] and not bg[y, x]: bg[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < n and 0 <= nx < n and bg_like[ny, nx] and not bg[ny, nx]:
                bg[ny, nx] = True; q.append((ny, nx))
    return ~bg


frames = {}
for r, n in enumerate(COUNTS):
    for c in range(n):
        cell = sheet.crop((c * CELL + X0, r * CELL + Y0, c * CELL + X0 + W, r * CELL + Y0 + W))
        canvas = Image.new("RGBA", (W, W), BG + (255,)); canvas.alpha_composite(cell)
        name = f"{PREFIX}_{r}_{c}"
        canvas.convert("RGB").resize((1024, 1024), Image.NEAREST).save(f"{IN_DIR}/{name}.png")
        a = np.array(redraw(name).resize((W * K, W * K), Image.BOX)).astype(int)
        guide = np.array(cell.split()[3].resize((W * K, W * K), Image.NEAREST)) > 0
        fg = key(a, dilate(guide, 3 * K))
        frames[(r, c)] = (a, fg)
        print(name, flush=True)

# one palette for the whole sheet
allpx = np.concatenate([a[fg] for a, fg in frames.values()]).astype(np.uint8)
pal_img = Image.fromarray(allpx.reshape(-1, 1, 3)).quantize(COLORS, method=Image.MEDIANCUT)
pal = np.array(pal_img.getpalette()[:COLORS * 3]).reshape(-1, 3)
out = np.zeros((4 * CELL * K, COLS * CELL * K, 4), np.uint8)
for (r, c), (a, fg) in frames.items():
    d = ((a[:, :, None, :] - pal[None, None]) ** 2).sum(3)
    snapped = pal[d.argmin(2)].astype(np.uint8)
    rgba = np.dstack([snapped, np.where(fg, 255, 0).astype(np.uint8)])
    y, x = r * CELL * K + Y0 * K, c * CELL * K + X0 * K
    out[y:y + W * K, x:x + W * K] = rgba
Image.fromarray(out, "RGBA").save(OUT)
prev = Image.new("RGBA", (out.shape[1], out.shape[0]), (70, 80, 95, 255)); prev.alpha_composite(Image.fromarray(out, "RGBA"))
prev.convert("RGB").save(OUT.replace(".png", "_preview.png"))
print("done", OUT, flush=True)
