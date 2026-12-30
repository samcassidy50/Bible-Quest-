"""Make the Forge's fire burn in a ten second loop, with local Wan 2.2 (image to video).

    PY=C:/ComfyUI/ComfyUI_windows_portable/python_embeded/python.exe
    $PY scripts/art/comfy/animate_forge.py [--seed 41] [--preview]     # animate and build (long)
    $PY scripts/art/comfy/animate_forge.py --swap 98 101 [--preview]   # one clip again, with another seed
    $PY scripts/art/comfy/animate_forge.py --build [--preview]         # only rebuild the videos

Starts from the Forge's painting (art/screens-painted/forge.webp, see paint_screens.py). Only the
part of the picture around the fire (REGION) is animated, in three clips that each start from the
painting (going on from a clip's end would let the picture drift), and each melts into the next, the
last into the first, so the loop has no jump. Only the flames are taken from the clips: the bricks
and stones stay the painting's own, lit by the clips' flickering firelight.
Writes src/assets/screens/forge-fire.mp4 (H.264, for phones) and forge-fire.webm (VP9, for browsers
without H.264). The clips' frames stay in ComfyUI's output folder, for --build.
It prints how much of the time each clip moves: swap one well under the others, its flames freeze.
--preview writes art/screens-painted/check.png: moments of the loop, then the frames at its seam.

Needs ComfyUI running with the models named in animate_cards.py, and ComfyUI's own Python (av)."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import av
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from animate_cards import AVOID, COMFY, WORKFLOW, ask  # noqa: E402

ROOT = HERE.parents[2]
PAINTED = ROOT / 'art' / 'screens-painted'
GAME = ROOT / 'src' / 'assets' / 'screens'
SCREENS = PAINTED / 'screens.json'

REGION = (320, 64, 1344, 704)  # left, top, right, bottom in the painting
SIZE = (864, 544)  # what the model paints, in steps of 32
EDGE = 72  # the moving part fades into the still painting over this many pixels
CLIPS, CLIP = 3, 101  # clips, and frames in each (4n + 1)
SKIP = 9  # frames dropped from each start, where the flames still stand as painted
MELT = 12  # frames over which a clip becomes the next
FPS = 24
FRAMES = CLIPS * (CLIP - SKIP - MELT)  # 240: ten seconds
# Words like "steady", "never move" or "fixed" freeze the flames too.
TEXT = ('A roaring bonfire. Huge flames whip, leap and surge upwards, tearing apart and flying up, new flames bursting '
        'from the glowing coals every moment. Flickering firelight dances over the bricks. Lively, fast, clearly '
        'visible movement from the very first moment, like a scene in a hand-painted cartoon.')


def moves(frames: np.ndarray) -> float:
    """The share of a clip's quarter seconds in which the flames change."""
    small = frames[SKIP:, ::8, ::8].astype(int).mean(3)
    change = np.abs(np.diff(small, axis=0)).mean((1, 2))
    return float(np.mean([change[i:i + 6].max() > 2 for i in range(0, len(change) - 5, 6)]))


def clip(start: Image.Image, seed: int) -> list[Path]:
    picture = 'forge_fire.png'
    start.resize(SIZE, Image.LANCZOS).save(COMFY / 'input' / picture)
    wf = json.loads(WORKFLOW.read_text(encoding='utf-8'))
    wf['10']['inputs']['image'] = picture
    wf['20']['inputs']['text'] = TEXT
    wf['21']['inputs']['text'] = AVOID + ', fire going out, white flames, pink flames, smoke, explosion'
    wf['30']['inputs'].update(width=SIZE[0], height=SIZE[1], length=CLIP)
    wf['40']['inputs']['seed'] = seed
    wf['42'] = {'class_type': 'SaveImage', 'inputs': {'images': ['41', 0], 'filename_prefix': f'forge_fire_{seed}'}}
    began = time.time()
    job = ask('/prompt', {'prompt': wf})['prompt_id']
    while job not in (done := ask('/history/' + job)):
        time.sleep(2)
    if done[job]['status']['status_str'] == 'error':
        sys.exit(json.dumps(done[job]['status']['messages'], indent=1)[-3000:])
    print(f'clip {seed}  {time.time() - began:.0f}s', flush=True)
    return [COMFY / 'output' / i['subfolder'] / i['filename'] for i in done[job]['outputs']['42']['images']]


def read(paths: list[Path]) -> np.ndarray:
    w, h = REGION[2] - REGION[0], REGION[3] - REGION[1]
    return np.stack([np.asarray(Image.open(p).convert('RGB').resize((w, h), Image.LANCZOS)) for p in paths])


def loop(clips: list[np.ndarray]) -> np.ndarray:
    """The clips one after another, each one's last MELT frames melting into the start of the next."""
    step = CLIP - SKIP - MELT
    parts = [c[SKIP:] for c in clips]
    out = np.concatenate([c[:step] for c in parts])
    for n in range(CLIPS):
        for i in range(MELT):
            t = (i + 1) / (MELT + 1)
            out[n * step + i] = np.rint(parts[n - 1][step + i] * (1 - t) + parts[n][i] * t).astype(np.uint8)
    return out


def blur(a: np.ndarray, radius: float) -> np.ndarray:
    return ndimage.gaussian_filter(a, radius)


def fire(a: np.ndarray) -> np.ndarray:
    """Where a picture has flames or hot coals (0 to 1), a little beyond their edge."""
    hot = np.clip((a[..., 0] - 190) / 40, 0, 1) * np.clip((a[..., 1] - 70) / 40, 0, 1)
    return np.clip(blur(ndimage.grey_dilation(hot, 9), 4) * 1.4, 0, 1)


def compose(frame: np.ndarray, under: np.ndarray, still_fire: np.ndarray, edge: np.ndarray) -> np.ndarray:
    """The painting with this frame's flames, and its firelight on everything else."""
    f = frame.astype(np.float32)
    f[..., 2] = np.minimum(f[..., 2], f[..., 1] * 0.78 + 6)  # the model tips some flames white or pink
    keep = np.maximum(fire(f), still_fire)[..., None]
    glow = (blur(f.mean(2), 28) + 12) / (blur(under.mean(2), 28) + 12)
    lit = under * np.clip(glow, 0.8, 1.25)[..., None]
    return under * (1 - edge) + (f * keep + lit * (1 - keep)) * edge


def edge_mask(w: int, h: int, painting: tuple[int, int]) -> np.ndarray:
    """1 inside, falling to 0 at each side of the region that is not the picture's own edge."""
    x, y = np.arange(w), np.arange(h)
    left, top, right, bottom = REGION
    fx, fy = np.ones(w), np.ones(h)
    if left > 0:
        fx = np.minimum(fx, x / EDGE)
    if right < painting[0]:
        fx = np.minimum(fx, (w - 1 - x) / EDGE)
    if top > 0:
        fy = np.minimum(fy, y / EDGE)
    if bottom < painting[1]:
        fy = np.minimum(fy, (h - 1 - y) / EDGE)
    m = np.clip(fx, 0, 1)[None, :] * np.clip(fy, 0, 1)[:, None]
    return (m * m * (3 - 2 * m))[..., None]


def encode(path: Path, frames: list[np.ndarray], codec: str, options: dict[str, str]) -> None:
    with av.open(str(path), 'w', options={'movflags': 'faststart'} if path.suffix == '.mp4' else {}) as box:
        stream = box.add_stream(codec, rate=FPS, options=options)
        stream.height, stream.width = frames[0].shape[:2]
        stream.pix_fmt = 'yuv420p'
        for f in frames:
            box.mux(stream.encode(av.VideoFrame.from_ndarray(f, format='rgb24')))
        box.mux(stream.encode())
    print(f'{path.relative_to(ROOT)}  {path.stat().st_size / 1e6:.1f} MB')


def build(preview: bool) -> None:
    seeds = json.loads(SCREENS.read_text(encoding='utf-8'))['forge'].get('clips')
    if not seeds:
        sys.exit('nothing animated yet: run without --build')
    clips = [read(sorted((COMFY / 'output').glob(f'forge_fire_{seed}_*.png'))[-CLIP:]) for seed in seeds]
    print('moving: ' + ', '.join(f'clip {seed} {moves(c):.0%}' for seed, c in zip(seeds, clips)))
    painting = np.asarray(Image.open(PAINTED / 'forge.webp').convert('RGB')).astype(np.float32)
    left, top, right, bottom = REGION
    edge = edge_mask(right - left, bottom - top, (painting.shape[1], painting.shape[0]))
    under = painting[top:bottom, left:right].copy()
    still = fire(under)
    whole = []
    for f in loop(clips):
        full = painting.copy()
        full[top:bottom, left:right] = compose(f, under, still, edge)
        whole.append(np.clip(np.rint(full), 0, 255).astype(np.uint8))
    GAME.mkdir(parents=True, exist_ok=True)
    encode(GAME / 'forge-fire.mp4', whole, 'libx264', {'crf': '23', 'preset': 'slow', 'profile': 'high'})
    encode(GAME / 'forge-fire.webm', whole, 'libvpx-vp9', {'crf': '34', 'b': '0', 'cpu-used': '3', 'row-mt': '1'})
    if preview:
        shown = [0, 25, 50, 75, 100, 125, 150, 175, 200, 236, 0, 4]
        w, h = 448, 256
        sheet = Image.new('RGB', (4 * w, 3 * h))
        for i, n in enumerate(shown):
            sheet.paste(Image.fromarray(whole[n]).resize((w, h), Image.LANCZOS), (i % 4 * w, i // 4 * h))
        sheet.save(PAINTED / 'check.png')
    step = [float(np.abs(whole[i].astype(int) - whole[i - 1]).mean()) for i in range(FRAMES)]
    print(f'{len(whole)} frames; change per frame: usually {np.median(step):.2f}, most {max(step):.2f}, at the seam {step[0]:.2f}')


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--seed', type=int, default=97)
    ap.add_argument('--swap', type=int, nargs=2, metavar=('OLD', 'NEW'), help='replace the clip of one seed')
    ap.add_argument('--build', action='store_true', help='do not animate, only rebuild the videos')
    ap.add_argument('--preview', action='store_true')
    args = ap.parse_args()
    if not args.build:
        start = Image.open(PAINTED / 'forge.webp').convert('RGB').crop(REGION)
        screens = json.loads(SCREENS.read_text(encoding='utf-8'))
        if args.swap:
            old, new = args.swap
            clip(start, new)
            seeds = [new if seed == old else seed for seed in screens['forge']['clips']]
        else:
            seeds = [args.seed + i for i in range(CLIPS)]
            for seed in seeds:
                clip(start, seed)
        screens['forge']['clips'] = seeds
        SCREENS.write_text(json.dumps(screens, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    build(args.preview)


if __name__ == '__main__':
    main()
