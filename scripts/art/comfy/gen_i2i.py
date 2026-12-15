"""Use frames of the game's own serpent sheet as the starting image (img2img), so each
generated frame keeps the game's pose and silhouette but is redrawn in the new style."""
import json, sys, time, urllib.request
from PIL import Image

GAME_SHEET, INPUT_DIR, PREFIX = sys.argv[1], sys.argv[2], sys.argv[3]
ROW, COUNT, DENOISE, SEED = int(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6]), int(sys.argv[7])
PROMPT = sys.argv[8]
NEG = ("blurry, photo, realistic, 3d render, gradient, smooth shading, anti-aliasing, text, watermark, "
       "multiple characters, background scenery, human, person, ground shadow")
import os
NEG += os.environ.get("EXTRA_NEG", "")      # optional extra "avoid" terms, e.g. ", fangs, red eyes"
BG = (180, 179, 182)

sheet = Image.open(GAME_SHEET).convert("RGBA")
base = "http://127.0.0.1:8188"

def queue(name):
    wf = {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "sd_xl_base_1.0.safetensors"}},
        "8": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": "pixel-art-xl.safetensors", "strength_model": 1.0, "strength_clip": 1.0}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": PROMPT, "clip": ["8", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": NEG, "clip": ["8", 1]}},
        "9": {"class_type": "LoadImage", "inputs": {"image": name + ".png"}},
        "10": {"class_type": "VAEEncode", "inputs": {"pixels": ["9", 0], "vae": ["1", 2]}},
        "5": {"class_type": "KSampler", "inputs": {"model": ["8", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["10", 0], "seed": SEED, "steps": 30, "cfg": 7.0, "sampler_name": "euler", "scheduler": "normal", "denoise": DENOISE}},
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage", "inputs": {"images": ["6", 0], "filename_prefix": PREFIX + "_" + name}},
    }
    req = urllib.request.Request(base + "/prompt", data=json.dumps({"prompt": wf}).encode(), headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))["prompt_id"]

def wait(pid):
    while True:
        h = json.load(urllib.request.urlopen(base + "/history/" + pid))
        if pid in h:
            return h[pid]["outputs"]["7"]["images"][0]["filename"]
        time.sleep(1.5)

for i in range(COUNT):
    name = f"game_{PREFIX}_{i}"
    cell = sheet.crop((i * 128, ROW * 128, i * 128 + 128, ROW * 128 + 128))
    bg = Image.new("RGBA", (128, 128), BG + (255,))
    bg.alpha_composite(cell)
    bg.convert("RGB").resize((1024, 1024), Image.NEAREST).save(f"{INPUT_DIR}/{name}.png")
    out = wait(queue(name))
    print(i, out, flush=True)
