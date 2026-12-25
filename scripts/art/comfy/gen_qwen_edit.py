"""Redraw frames of a painted guide sheet with Qwen-Image-Edit-2511 (an instruction-following image
editor) instead of SDXL img2img, so the pose and silhouette stay while the style changes.

    python gen_qwen_edit.py <guide sheet> <out dir> <row> <count> <seed> "<instruction>"

Each cell is put on a grey background, blown up to 1024px and sent as image1 with the instruction.
REF=<png> (environment) also sends that picture as image2, e.g. a frame you liked, so every frame
copies its look ("draw it in the style of image 2"). CELL=512 reads a guide painted with --scale 4
(default 128); START=<n> begins at frame n; BG=r,g,b puts the cells on another colour. NOTES=<json>
adds a per-frame sentence to the instruction: {"idle": {"2": "Keep the small lightning flicker."}}, since
the model follows the words more than the picture and the guide frames differ. Frames are written to <out dir>/<row name>-<i>.png.

Needs the author's local ComfyUI at 127.0.0.1:8188 with the ComfyUI-GGUF node and these models:
unet/qwen-image-edit-2511-Q3_K_M.gguf, text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors,
vae/qwen_image_vae.safetensors, loras/Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors.
UNET=<file> picks another quantization; STEPS / LIGHTNING=0 run without the 4-step LoRA (slower)."""
import json, os, shutil, sys, time, urllib.request
from PIL import Image

SHEET, OUT, ROW, COUNT, SEED, PROMPT = (sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]),
                                        int(sys.argv[5]), sys.argv[6])
CELL = int(os.environ.get("CELL", "128"))
REF = os.environ.get("REF")
UNET = os.environ.get("UNET", "qwen-image-edit-2511-Q3_K_M.gguf")
LIGHTNING = os.environ.get("LIGHTNING", "1") != "0"
STEPS = int(os.environ.get("STEPS", "4" if LIGHTNING else "30"))
CFG = 1.0 if LIGHTNING else 4.0
ROW_NAMES = ["idle", "attack", "hurt", "death"]
BG = tuple(int(v) for v in os.environ.get("BG", "180,179,182").split(","))
COMFY = "C:/ComfyUI/ComfyUI_windows_portable/ComfyUI/"
BASE = "http://127.0.0.1:8188"


def encode(node_id, text, has_ref):
    inputs = {"clip": ["2", 0], "prompt": text, "vae": ["3", 0], "image1": ["10", 0]}
    if has_ref:
        inputs["image2"] = ["11", 0]
    return {node_id: {"class_type": "TextEncodeQwenImageEditPlus", "inputs": inputs}}


def workflow(image, ref, prefix, prompt):
    model = ["1", 0]
    wf = {
        "1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": UNET}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_2.5_vl_7b_fp8_scaled.safetensors", "type": "qwen_image"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
        "10": {"class_type": "LoadImage", "inputs": {"image": image}},
        "20": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
    }
    if ref:
        wf["11"] = {"class_type": "LoadImage", "inputs": {"image": ref}}
    if LIGHTNING:
        wf["4"] = {"class_type": "LoraLoaderModelOnly", "inputs": {"model": model, "lora_name": "Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors", "strength_model": 1.0}}
        model = ["4", 0]
    wf["5"] = {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": model, "shift": 3.1}}
    wf["6"] = {"class_type": "CFGNorm", "inputs": {"model": ["5", 0], "strength": 1.0}}
    wf.update(encode("30", prompt, bool(ref)))
    wf.update(encode("31", "", bool(ref)))
    wf["32"] = {"class_type": "FluxKontextMultiReferenceLatentMethod", "inputs": {"conditioning": ["30", 0], "reference_latents_method": "index_timestep_zero"}}
    wf["33"] = {"class_type": "FluxKontextMultiReferenceLatentMethod", "inputs": {"conditioning": ["31", 0], "reference_latents_method": "index_timestep_zero"}}
    wf["40"] = {"class_type": "KSampler", "inputs": {"model": ["6", 0], "positive": ["32", 0], "negative": ["33", 0], "latent_image": ["20", 0], "seed": SEED, "steps": STEPS, "cfg": CFG, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}}
    wf["41"] = {"class_type": "VAEDecode", "inputs": {"samples": ["40", 0], "vae": ["3", 0]}}
    wf["42"] = {"class_type": "SaveImage", "inputs": {"images": ["41", 0], "filename_prefix": prefix}}
    return wf


def run(wf):
    req = urllib.request.Request(BASE + "/prompt", data=json.dumps({"prompt": wf}).encode(), headers={"Content-Type": "application/json"})
    try:
        pid = json.load(urllib.request.urlopen(req))["prompt_id"]
    except urllib.error.HTTPError as e:
        sys.exit(e.read().decode())
    while True:
        h = json.load(urllib.request.urlopen(BASE + "/history/" + pid))
        if pid in h:
            status = h[pid].get("status", {})
            if status.get("status_str") == "error":
                sys.exit(json.dumps(status.get("messages"), indent=1)[-3000:])
            return h[pid]["outputs"]["42"]["images"][0]
        time.sleep(2)


os.makedirs(OUT, exist_ok=True)
sheet = Image.open(SHEET).convert("RGBA")
ref_name = None
if REF:
    ref_name = "qwen_ref_" + os.path.basename(REF)
    Image.open(REF).convert("RGB").save(COMFY + "input/" + ref_name)
row = ROW_NAMES[ROW]
START = int(os.environ.get("START", "0"))
NOTES = json.load(open(os.environ["NOTES"], encoding="utf-8")) if os.environ.get("NOTES") else {}
for i in range(START, START + COUNT):
    name = f"qwen_{row}_{i}.png"
    cell = sheet.crop((i * CELL, ROW * CELL, (i + 1) * CELL, (ROW + 1) * CELL))
    bg = Image.new("RGBA", (CELL, CELL), BG + (255,))
    bg.alpha_composite(cell)
    bg.convert("RGB").resize((1024, 1024), Image.NEAREST).save(COMFY + "input/" + name)
    t = time.time()
    prompt = (PROMPT + " " + NOTES.get(row, {}).get(str(i), "")).strip()
    img = run(workflow(name, ref_name, "qwen_" + row, prompt))
    dest = f"{OUT}/{row}-{i}.png"
    shutil.copy(COMFY + "output/" + img.get("subfolder", "") + "/" + img["filename"], dest)
    print(f"{dest}  {time.time() - t:.0f}s", flush=True)
