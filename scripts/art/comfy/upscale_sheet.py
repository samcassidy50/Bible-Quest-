"""Redraw every frame of an old 64px-cell foe sheet at higher resolution, keeping its animation.
Each frame goes on a flat grey 1024px canvas (x16), is redrawn by img2img at low strength (same seed
and prompt for every frame, so they stay consistent), the grey is keyed out and the result is
reduced to OUT_CELL px cells. Usage: upscale_sheet.py <sheet> <out.png> <comfy input dir>
<comfy output dir> <rows as idle,attack,hurt,death counts> <cols> <strength> "<prompt>" """
import json, sys, time, urllib.request
import numpy as np
from PIL import Image
from scipy.ndimage import label

SRC, OUT, IN_DIR, OUT_DIR = sys.argv[1:5]
COUNTS = [int(x) for x in sys.argv[5].split(",")]
COLS = int(sys.argv[6]); STRENGTH = float(sys.argv[7]); PROMPT = sys.argv[8]
SEED = 7; CELL_IN = 64; OUT_CELL = 256
BG = (165, 165, 170)
NEG = "blurry, photo, realistic, 3d render, smooth gradient, text, watermark, multiple characters, background scenery, ground shadow"
base = "http://127.0.0.1:8188"
sheet = Image.open(SRC).convert("RGBA")
out = Image.new("RGBA", (COLS * OUT_CELL, 4 * OUT_CELL), (0, 0, 0, 0))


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


for r, n in enumerate(COUNTS):
    for c in range(n):
        cell = sheet.crop((c * CELL_IN, r * CELL_IN, (c + 1) * CELL_IN, (r + 1) * CELL_IN))
        canvas = Image.new("RGBA", (CELL_IN, CELL_IN), BG + (255,)); canvas.alpha_composite(cell)
        name = f"up{r}_{c}"
        canvas.convert("RGB").resize((1024, 1024), Image.NEAREST).save(f"{IN_DIR}/{name}.png")
        a = np.array(redraw(name).resize((OUT_CELL, OUT_CELL), Image.LANCZOS)).astype(int)
        d = np.abs(a - np.array(BG)).sum(2)
        alpha = np.clip((d - 30) * 255 / 60, 0, 255)          # soft key: grey -> clear
        rgba = np.dstack([a, alpha]).astype(np.uint8)
        out.paste(Image.fromarray(rgba, "RGBA"), (c * OUT_CELL, r * OUT_CELL))
        print(name, flush=True)
out.save(OUT)
prev = Image.new("RGBA", out.size, (70, 80, 95, 255)); prev.alpha_composite(out)
prev.convert("RGB").save(OUT.replace(".png", "_preview.png"))
