"""
Shared by both finishers: a ComfyUI client (img2img + canny ControlNet, SDXL with the
pixel-art-xl LoRA, local server on :8188) and the clean-up that turns a 1024px result back into
native 128px art: shrink, keep only the rig's silhouette, snap to one palette, put back the
"locked" parts (eyes, pupils: drawn by the rig, never by the AI) and a 1px outline.
"""

from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from rig import CELL, Pose, Rig, add_outline, colourize, hexrgb

BASE = os.environ.get('COMFY_URL', 'http://127.0.0.1:8188')
COMFY_INPUT = Path(os.environ.get('COMFY_INPUT', 'C:/ComfyUI/ComfyUI_windows_portable/ComfyUI/input'))
BG = (180, 179, 182)
K = 8  # 1024 / 128
LOCKED_ROLES = ('eye', 'pupil', 'outline')
NEG = (
    'blurry, photo, realistic, 3d render, gradient, smooth shading, anti-aliasing, text, watermark, '
    'multiple characters, background scenery, human, person, ground shadow'
)


def guide(img: np.ndarray) -> Image.Image:
    """Native RGBA frame on the flat grey the AI expects, blown up 8x with hard pixels."""
    back = Image.new('RGB', (CELL, CELL), BG)
    back.paste(Image.fromarray(img, 'RGBA'), (0, 0), Image.fromarray(img, 'RGBA'))
    return back.resize((CELL * K, CELL * K), Image.NEAREST)


def run(img: Image.Image, spec: dict, name: str, denoise: float, control: float) -> Image.Image:
    COMFY_INPUT.mkdir(parents=True, exist_ok=True)
    fname = f'rigfoe_{name}.png'
    img.save(COMFY_INPUT / fname)
    neg = NEG + spec.get('negative', '')
    wf = {
        '1': {'class_type': 'CheckpointLoaderSimple', 'inputs': {'ckpt_name': 'sd_xl_base_1.0.safetensors'}},
        '8': {'class_type': 'LoraLoader', 'inputs': {'model': ['1', 0], 'clip': ['1', 1], 'lora_name': 'pixel-art-xl.safetensors', 'strength_model': 1.0, 'strength_clip': 1.0}},
        '2': {'class_type': 'CLIPTextEncode', 'inputs': {'text': spec['prompt'], 'clip': ['8', 1]}},
        '3': {'class_type': 'CLIPTextEncode', 'inputs': {'text': neg, 'clip': ['8', 1]}},
        '9': {'class_type': 'LoadImage', 'inputs': {'image': fname}},
        '12': {'class_type': 'Canny', 'inputs': {'image': ['9', 0], 'low_threshold': 0.2, 'high_threshold': 0.5}},
        '10': {'class_type': 'ControlNetLoader', 'inputs': {'control_net_name': 'xinsir-canny-sdxl.safetensors'}},
        '11': {'class_type': 'ControlNetApplyAdvanced', 'inputs': {'positive': ['2', 0], 'negative': ['3', 0], 'control_net': ['10', 0], 'image': ['12', 0], 'strength': control, 'start_percent': 0.0, 'end_percent': 0.8, 'vae': ['1', 2]}},
        '13': {'class_type': 'VAEEncode', 'inputs': {'pixels': ['9', 0], 'vae': ['1', 2]}},
        '5': {'class_type': 'KSampler', 'inputs': {'model': ['8', 0], 'positive': ['11', 0], 'negative': ['11', 1], 'latent_image': ['13', 0], 'seed': spec.get('seed', 7), 'steps': 28, 'cfg': 7.0, 'sampler_name': 'euler', 'scheduler': 'normal', 'denoise': denoise}},
        '6': {'class_type': 'VAEDecode', 'inputs': {'samples': ['5', 0], 'vae': ['1', 2]}},
        '7': {'class_type': 'SaveImage', 'inputs': {'images': ['6', 0], 'filename_prefix': f'rigfoe_{name}'}},
    }
    req = urllib.request.Request(BASE + '/prompt', data=json.dumps({'prompt': wf}).encode(), headers={'Content-Type': 'application/json'})
    try:
        pid = json.load(urllib.request.urlopen(req))['prompt_id']
    except urllib.error.HTTPError as e:  # type: ignore[attr-defined]
        raise SystemExit(e.read().decode())
    while True:
        h = json.load(urllib.request.urlopen(f'{BASE}/history/{pid}'))
        if pid in h:
            outs = h[pid].get('outputs', {}).get('7')
            if not outs:
                raise SystemExit(json.dumps(h[pid].get('status')))
            o = outs['images'][0]
            q = urllib.parse.urlencode({'filename': o['filename'], 'subfolder': o['subfolder'], 'type': o['type']})
            return Image.open(BytesIO(urllib.request.urlopen(f'{BASE}/view?{q}').read())).convert('RGB')
        time.sleep(1.0)


def shrink(img: Image.Image) -> np.ndarray:
    """1024 -> 128: each 8x8 block becomes its most common colour (keeps hard pixel edges)."""
    a = np.asarray(img.resize((CELL * K, CELL * K)), np.int32)
    blocks = a.reshape(CELL, K, CELL, K, 3).transpose(0, 2, 1, 3, 4).reshape(CELL, CELL, K * K, 3)
    # cheap mode: the pixel closest to the block median
    med = np.median(blocks, axis=2)
    d = np.abs(blocks - med[:, :, None, :]).sum(-1)
    pick = d.argmin(-1)
    return np.take_along_axis(blocks, pick[:, :, None, None], 2)[:, :, 0, :].astype(np.uint8)


def make_palette(rgb: np.ndarray, mask: np.ndarray, n: int) -> Image.Image:
    px = rgb[mask].reshape(-1, 1, 3)
    return Image.fromarray(px, 'RGB').quantize(colors=n, method=Image.Quantize.MEDIANCUT)


def snap(rgb: np.ndarray, pal: Image.Image) -> np.ndarray:
    return np.asarray(Image.fromarray(rgb, 'RGB').quantize(palette=pal, dither=Image.Dither.NONE).convert('RGB'))


def grey(rig: Rig, pose: Pose, spec: dict):
    """The rig frame without effects: (rgba, label)."""
    label, _, RY = rig.render(pose)
    return colourize(rig, label, RY, spec['palette']), label


def lock(out: np.ndarray, grey_img: np.ndarray, label: np.ndarray, rig: Rig) -> np.ndarray:
    for p in rig.parts:
        if p.role in LOCKED_ROLES:
            m = label == rig.index[p.name]
            out[m] = grey_img[m]
    return out


def outline(img: np.ndarray, spec: dict) -> np.ndarray:
    return add_outline(img, hexrgb(spec['palette'].get('outline', '#1a1424')))
