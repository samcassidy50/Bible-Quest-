import json, sys, time, urllib.request

import os
prompt_text = sys.argv[1]
seed = int(sys.argv[2])
prefix = sys.argv[3]

wf = {
    "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "sd_xl_base_1.0.safetensors"}},
    "8": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": os.environ.get("LORA", "pixel-art-xl.safetensors"), "strength_model": 1.0, "strength_clip": 1.0}},
    "2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt_text, "clip": ["8", 1]}},
    "3": {"class_type": "CLIPTextEncode", "inputs": {"text": "blurry, photo, realistic, 3d render, gradient, smooth shading, anti-aliasing, text, watermark, multiple characters, background scenery, human, person" + os.environ.get("EXTRA_NEG", ""), "clip": ["8", 1]}},
    "4": {"class_type": "EmptyLatentImage", "inputs": {"width": 1024, "height": 1024, "batch_size": 4}},
    "5": {"class_type": "KSampler", "inputs": {"model": ["8", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0], "seed": seed, "steps": 28, "cfg": 7.0, "sampler_name": "euler", "scheduler": "normal", "denoise": 1.0}},
    "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
    "7": {"class_type": "SaveImage", "inputs": {"images": ["6", 0], "filename_prefix": prefix}},
}

base = "http://127.0.0.1:8188"
req = urllib.request.Request(base + "/prompt", data=json.dumps({"prompt": wf}).encode(), headers={"Content-Type": "application/json"})
pid = json.load(urllib.request.urlopen(req))["prompt_id"]
print("queued", pid, flush=True)
while True:
    h = json.load(urllib.request.urlopen(base + "/history/" + pid))
    if pid in h:
        outs = h[pid]["outputs"]["7"]["images"]
        print(json.dumps(outs))
        break
    time.sleep(2)
