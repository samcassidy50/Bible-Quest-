"""Turn the leaf wisp's brown twigs green in every chosen frame, into final/. Run from the repo root
with ComfyUI's Python, after fly_comet.py. death-0 and death-1 repeat hurt-2 and hurt-3."""
import numpy as np
from PIL import Image

D = "art/foe-wip/leaf-wisp-qwen"
FRAMES = {"idle-0": "idle-0", **{f"attack-{i}": f"attack-{i}" for i in range(4)},
          **{f"hurt-{i}": f"hurt-{i}" for i in range(4)},
          "death-0": "hurt-2", "death-1": "hurt-3", **{f"death-{i}": f"death-{i}" for i in range(2, 6)}}

FRAMES["../throw/green"] = "throw/idle-0"           # the empty-handed body fly_comet.py uses

for out, src in FRAMES.items():
    hsv = np.asarray(Image.open(f"{D}/{src}.png").convert("RGB").convert("HSV")).astype(float)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    # browns, tans and olives sit below hue 56 degrees (40 of 255); the leaf greens sit well above
    w = np.clip((48 - h) / 8, 0, 1) * np.clip((s - 50) / 30, 0, 1)
    new = np.dstack([h + (70 - h) * w, s, np.clip(v * (1 + 0.08 * w), 0, 255)])
    Image.fromarray(new.round().astype(np.uint8), "HSV").convert("RGB").save(f"{D}/final/{out}.png")
