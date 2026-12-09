"""txt2img with an SDXL canny ControlNet (xinsir-canny-sdxl.safetensors) so the creature follows an outline.
usage: gen_cn.py "<prompt>" <outline.png in the comfy input dir> <seed> <prefix> [strength=0.8] [count=4]"""
import json, os, sys, time, urllib.request
prompt_text, guide, seed, prefix = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
strength = float(sys.argv[5]) if len(sys.argv) > 5 else 0.8
count = int(sys.argv[6]) if len(sys.argv) > 6 else 4
wf = {
    "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "sd_xl_base_1.0.safetensors"}},
    "8": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": os.environ.get("LORA", "pixel-art-xl.safetensors"), "strength_model": 1.0, "strength_clip": 1.0}},
    "2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt_text, "clip": ["8", 1]}},
    "3": {"class_type": "CLIPTextEncode", "inputs": {"text": "blurry, photo, realistic, 3d render, gradient, smooth shading, anti-aliasing, text, watermark, multiple characters, background scenery, human, person" + os.environ.get("EXTRA_NEG", ""), "clip": ["8", 1]}},
    "9": {"class_type": "LoadImage", "inputs": {"image": guide}},
    "10": {"class_type": "ControlNetLoader", "inputs": {"control_net_name": "xinsir-canny-sdxl.safetensors"}},
    "11": {"class_type": "ControlNetApplyAdvanced", "inputs": {"positive": ["2", 0], "negative": ["3", 0], "control_net": ["10", 0], "image": ["9", 0], "strength": strength, "start_percent": 0.0, "end_percent": 0.85, "vae": ["1", 2]}},
    "4": {"class_type": "EmptyLatentImage", "inputs": {"width": 1024, "height": 1024, "batch_size": count}},
    "5": {"class_type": "KSampler", "inputs": {"model": ["8", 0], "positive": ["11", 0], "negative": ["11", 1], "latent_image": ["4", 0], "seed": seed, "steps": 28, "cfg": 7.0, "sampler_name": "euler", "scheduler": "normal", "denoise": 1.0}},
    "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
    "7": {"class_type": "SaveImage", "inputs": {"images": ["6", 0], "filename_prefix": prefix}},
}
base = "http://127.0.0.1:8188"
req = urllib.request.Request(base + "/prompt", data=json.dumps({"prompt": wf}).encode(), headers={"Content-Type": "application/json"})
try:
    pid = json.load(urllib.request.urlopen(req))["prompt_id"]
except urllib.error.HTTPError as e:
    print(e.read().decode()); sys.exit(1)
while True:
    h = json.load(urllib.request.urlopen(base + "/history/" + pid))
    if pid in h:
        print(json.dumps([i["filename"] for i in h[pid]["outputs"]["7"]["images"]]) if "outputs" in h[pid] and "7" in h[pid]["outputs"] else json.dumps(h[pid]["status"]))
        break
    time.sleep(2)
