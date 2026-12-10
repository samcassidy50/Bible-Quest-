"""Crop a generated sprite so it fills ~62% of a 1024 canvas, then redraw it there (img2img)."""
import json, os, sys, time, urllib.request
import numpy as np
from PIL import Image

SRC, INPUT_DIR, NAME, PROMPT, DENOISE = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5])
SEEDS = [int(x) for x in sys.argv[6].split(",")]
FILL = int(os.environ.get("FILL", 640))          # target sprite height in the 1024 canvas (-> FILL/8 native pixels)
NEG = ("blurry, photo, realistic, 3d render, gradient, smooth shading, anti-aliasing, text, watermark, "
       "multiple characters, background scenery, human, person, ground shadow" + os.environ.get("EXTRA_NEG", ""))

im = Image.open(SRC).convert("RGB")
a = np.array(im).astype(int)
sat = a.max(2) - a.min(2)
lum = a.mean(2)
mask = (sat > 40) | (lum < 70)
ys, xs = np.nonzero(mask)
# percentiles, not min/max: a few stray saturated or dark pixels would inflate the box
y0, y1 = int(np.percentile(ys, 0.3)), int(np.percentile(ys, 99.7))
x0, x1 = int(np.percentile(xs, 0.3)), int(np.percentile(xs, 99.7))
h, w = y1 - y0 + 1, x1 - x0 + 1
side = int(max(h * 1024 / FILL, w * 1.3))
cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
bgc = tuple(int(v) for v in np.median(a[:20, :20].reshape(-1, 3), axis=0))
canvas = Image.new("RGB", (side, side), bgc)
canvas.paste(im, (side // 2 - cx, side // 2 - cy + int(0.06 * side)))   # a little low, so there is headroom
canvas.resize((1024, 1024), Image.NEAREST).save(f"{INPUT_DIR}/{NAME}.png")
print("sprite", w, "x", h, "-> side", side, flush=True)

base = "http://127.0.0.1:8188"
for seed in SEEDS:
    wf = {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "sd_xl_base_1.0.safetensors"}},
        "8": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": "pixel-art-xl.safetensors", "strength_model": 1.0, "strength_clip": 1.0}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": PROMPT, "clip": ["8", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": NEG, "clip": ["8", 1]}},
        "9": {"class_type": "LoadImage", "inputs": {"image": NAME + ".png"}},
        "10": {"class_type": "VAEEncode", "inputs": {"pixels": ["9", 0], "vae": ["1", 2]}},
        "5": {"class_type": "KSampler", "inputs": {"model": ["8", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["10", 0], "seed": seed, "steps": 30, "cfg": 7.0, "sampler_name": "euler", "scheduler": "normal", "denoise": DENOISE}},
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage", "inputs": {"images": ["6", 0], "filename_prefix": f"{NAME}_s{seed}"}},
    }
    req = urllib.request.Request(base + "/prompt", data=json.dumps({"prompt": wf}).encode(), headers={"Content-Type": "application/json"})
    pid = json.load(urllib.request.urlopen(req))["prompt_id"]
    while True:
        h_ = json.load(urllib.request.urlopen(base + "/history/" + pid))
        if pid in h_:
            print(seed, h_[pid]["outputs"]["7"]["images"][0]["filename"], flush=True)
            break
        time.sleep(1.5)
