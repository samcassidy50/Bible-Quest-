"""Build a smooth (non-pixel) foe sheet from redrawn 1024px frames, e.g. gen_qwen_edit.py output.

    python build_smooth_foe.py <frames dir> <out.png>

Reads <frames dir>/idle-0..7.png and attack-0..7.png (each a 128px guide cell blown up 8x on a flat
grey background), cuts the background out with soft edges, and writes a 256px-cell sheet in the
painted foes' layout (idle 8, attack 8, hurt 4, death 8; ground line at y=240), for a Sheet with
`smooth: true, scale: 1.5` in FoeSprite.ts. Hurt (hurt-0..3.png) and death (death-0..7.png) are
used when all their frames are there; otherwise they are built in code from idle frame 0, as
build_foe.py does (HURT_FLASH=0.7 makes a redrawn hurt frame 0 a white flash of frame 1). Idle
frames other than 0 may be left out when IDLE_BODY builds them. Also writes <out>_preview.png on a
dark background.

GUIDE=<painted sheet> (environment, the 128px guide the frames were drawn from) keeps the body from
growing and shrinking, because the model redraws the outline a little differently every frame:
  - each frame's body (the rows that are mostly cloud, not rain or bolt below it) is resized to the
    guide's body box for that frame;
  - IDLE_BODY=<n> builds every idle body from idle frame n, so the idle only bobs and squashes as the
    guide does; each idle frame keeps its own extras below the body (rain, a lightning flicker).
  - ATTACK_BODY=0,1,2,6,7 builds those attack frames' bodies from the same idle frame too (the model
    tends to sprout extra puffs on them); ATTACK_FACE=2 then copies that frame's own redrawn face
    (eyes and mouth) onto it, and GLOW=0,1,2 paints an orange underglow along the body's bottom edge.
"""
import os
import sys
from collections import deque
import numpy as np
from PIL import Image, ImageFilter

SRC, OUT = sys.argv[1:3]
CELL, COLS = 256, 8
SOFT_LO, SOFT_HI = 14, 46      # colour distance from the background: below LO clear, above HI solid


def cut(path):
    """1024px frame on grey -> 256px RGBA with the background removed (soft, colour-unmixed edge)."""
    src = Image.open(path).convert("RGB")
    a = np.asarray(src).astype(float)
    # the generated grey background has a faint paper texture: judge "background" on a median-filtered
    # copy, so its specks and scratches count as background while the paint keeps its own colours
    m = np.asarray(src.filter(ImageFilter.MedianFilter(7))).astype(float)
    h, w, _ = a.shape
    border = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    bg = np.median(border, 0)
    dist = np.sqrt(((m - bg) ** 2).sum(2))
    alpha = np.clip((dist - SOFT_LO) / (SOFT_HI - SOFT_LO), 0, 1)
    # only background reachable from the border is cleared, so grey-ish paint inside the cloud stays
    near = alpha < 1
    reach = np.zeros((h, w), bool); q = deque()
    for y in range(h):
        for x in (0, w - 1):
            if near[y, x] and not reach[y, x]: reach[y, x] = True; q.append((y, x))
    for x in range(w):
        for y in (0, h - 1):
            if near[y, x] and not reach[y, x]: reach[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= ny < h and 0 <= nx < w and near[ny, nx] and not reach[ny, nx]:
                reach[ny, nx] = True; q.append((ny, nx))
    alpha = np.where(reach, alpha, 1.0)
    # unmix the grey out of semi-transparent edge pixels
    safe = np.maximum(alpha, 1e-3)[..., None]
    rgb = np.clip((a - (1 - alpha[..., None]) * bg) / safe, 0, 255)
    im = Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), "RGBA")
    # downscale premultiplied, so transparent pixels don't bleed grey into the edge
    pm = np.asarray(im).astype(float); pm[..., :3] *= pm[..., 3:4] / 255
    small = np.asarray(Image.fromarray(pm.astype(np.uint8), "RGBA").resize((CELL, CELL), Image.LANCZOS)).astype(float)
    al = small[..., 3:4]
    small[..., :3] = np.where(al > 0, np.clip(small[..., :3] * 255 / np.maximum(al, 1), 0, 255), 0)
    return small.astype(np.uint8)


def load(row, n, fallback=None):
    """A row's frames; a missing frame is taken from `fallback` (e.g. idle 0 for an idle built by IDLE_BODY)."""
    out = []
    for i in range(n):
        path = f"{SRC}/{row}-{i}.png"
        out.append(cut(path) if os.path.exists(path) else fallback)
    return out


idle0 = cut(f"{SRC}/idle-0.png")
idle = load("idle", 8, idle0)
atk = load("attack", 8)
# redrawn hurt (4) and death (8) rows are used when all their frames exist; otherwise built in code
own_hurt = load("hurt", 4) if all(os.path.exists(f"{SRC}/hurt-{i}.png") for i in range(4)) else None
own_death = load("death", 8) if all(os.path.exists(f"{SRC}/death-{i}.png") for i in range(8)) else None

# ---- keep the body to the guide's size (GUIDE=, IDLE_BODY=) ----
def body_rows(alpha, frac=0.08):
    rows = np.nonzero((alpha > 128).sum(1) > alpha.shape[1] * frac)[0]
    return rows.min(), rows.max()


def body_box(alpha):
    """Top: the first solid row (the puff tips); bottom: the last row that is mostly body."""
    _, bot = body_rows(alpha)
    top = int(np.nonzero((alpha[:bot + 1] > 128).any(1))[0].min())
    xs = np.nonzero((alpha[top:bot + 1] > 128).any(0))[0]
    return top, bot, xs.min(), xs.max()


def premul_resize(arr, w, h):
    pm = arr.astype(float); pm[..., :3] *= pm[..., 3:4] / 255
    r = np.asarray(Image.fromarray(pm.astype(np.uint8), "RGBA").resize((w, h), Image.LANCZOS)).astype(float)
    al = r[..., 3:4]
    r[..., :3] = np.where(al > 0, np.clip(r[..., :3] * 255 / np.maximum(al, 1), 0, 255), 0)
    return r.astype(np.uint8)


def fit(frame, target, body_src=None):
    """Resize the frame's body (or body_src's) to the target box; keep what hangs below the body."""
    body_src = frame if body_src is None else body_src
    t, b, l, r = body_box(body_src[..., 3])
    ft, fb, _, _ = body_box(frame[..., 3])
    below = frame.copy(); below[:fb + 1] = 0                 # rain, bolt: everything under the body
    body = body_src[t:b + 1, l:r + 1].copy()
    T, B, L, R = target
    out = Image.new("RGBA", (CELL, CELL))
    out.alpha_composite(Image.fromarray(below, "RGBA"))
    out.alpha_composite(Image.fromarray(premul_resize(body, R - L + 1, B - T + 1), "RGBA"), (L, T))
    return np.asarray(out).copy()


def eyes_box(frame):
    a = frame.astype(int)
    eye = (a[..., 3] > 128) & (a[..., 0] > 170) & (a[..., 1] > 160) & (a[..., 2] < 140)
    ys, xs = np.nonzero(eye)
    return ys.min(), ys.max(), xs.min(), xs.max()


def paste_face(frame, face_src):
    """Copy face_src's eyes and mouth onto frame, lined up by the eyes, with a feathered edge."""
    fy0, fy1, fx0, fx1 = eyes_box(face_src)
    ty0, ty1, tx0, tx1 = eyes_box(frame)
    dy, dx = ty0 - fy0, (tx0 + tx1) // 2 - (fx0 + fx1) // 2
    h = fy1 - fy0
    box = (fx0 - 10, fy0 - 10, fx1 + 10, fy1 + int(h * 2.6) + 10)
    mask = Image.new("L", (CELL, CELL)); from PIL import ImageDraw
    ImageDraw.Draw(mask).ellipse(box, fill=255)
    mask = np.asarray(mask.filter(ImageFilter.GaussianBlur(5))).astype(float) / 255
    mask *= face_src[..., 3] / 255
    shifted = np.roll(np.roll(face_src, dy, 0), dx, 1).astype(float)
    m = np.roll(np.roll(mask, dy, 0), dx, 1)[..., None] * (frame[..., 3:4] / 255)
    out = frame.astype(float)
    out[..., :3] = out[..., :3] * (1 - m) + shifted[..., :3] * m
    return out.astype(np.uint8)


def underglow(frame, color=(236, 128, 44), depth=7):
    """An orange glow on the lowest few pixels of each column of the body, as if lit from below."""
    out = frame.astype(float)
    t, b, l, r = body_box(frame[..., 3])
    solid = frame[..., 3] > 128
    for x in range(l, r + 1):
        ys = np.nonzero(solid[t:b + 4, x])[0]
        if not len(ys): continue
        y1 = t + ys.max()
        for k in range(depth):
            y = y1 - k
            w = 0.9 * (1 - k / depth) ** 1.5
            out[y, x, :3] = out[y, x, :3] * (1 - w) + np.array(color) * w
    return out.astype(np.uint8)


if os.environ.get("GUIDE"):
    guide = np.asarray(Image.open(os.environ["GUIDE"]).convert("RGBA"))
    scale = CELL // 128

    def guide_box(row, i):
        a = guide[row * 128:(row + 1) * 128, i * 128:(i + 1) * 128, 3].astype(int) * 255
        t, b, l, r = body_box(a)
        return t * scale, b * scale + scale - 1, l * scale, r * scale + scale - 1

    src_i = os.environ.get("IDLE_BODY")
    src = idle[int(src_i)] if src_i else None
    idle = [fit(f, guide_box(0, i), src) for i, f in enumerate(idle)]
    atk_own = [fit(f, guide_box(1, i)) for i, f in enumerate(atk)]
    ids = lambda name: {int(v) for v in os.environ.get(name, "").split(",") if v.strip()}
    atk = [fit(f, guide_box(1, i), src) if i in ids("ATTACK_BODY") and src is not None else atk_own[i]
           for i, f in enumerate(atk)]
    for i in ids("ATTACK_FACE"):
        atk[i] = paste_face(atk[i], atk_own[i])
    for i in ids("GLOW"):
        atk[i] = underglow(atk[i])

    def fit_if_body(f, box):
        try:
            return fit(f, box)
        except ValueError:          # only dust or pebbles left: nothing to fit
            return f
    if own_hurt:
        own_hurt = [fit_if_body(f, guide_box(2, i)) for i, f in enumerate(own_hurt)]
    if own_death:
        own_death = [fit_if_body(f, guide_box(3, i)) for i, f in enumerate(own_death)]

# ---- hurt + death from idle frame 0 (same recipe as build_foe.py, at this resolution) ----
base = idle[0]
ys, xs = np.nonzero(base[..., 3] > 8)
y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
crop = base[y0:y1 + 1, x0:x1 + 1]
ground = y1


def paste(arr, dx=0, sy=1.0, sx=1.0):
    h, w = arr.shape[:2]
    nh, nw = max(1, round(h * sy)), max(1, round(w * sx))
    r = np.asarray(Image.fromarray(arr, "RGBA").resize((nw, nh), Image.LANCZOS))
    canvas = Image.new("RGBA", (CELL, CELL))
    canvas.alpha_composite(Image.fromarray(r, "RGBA"), (x0 + (w - nw) // 2 + dx, ground - nh + 1))
    return np.asarray(canvas).copy()


def tint(arr, amt):
    out = arr.copy().astype(float)
    out[..., :3] = out[..., :3] * (1 - amt) + 255 * amt
    return out.astype(np.uint8)


def dissolve(arr, t):
    noise = np.asarray(Image.fromarray((np.random.default_rng(3).random((CELL // 4, CELL // 4)) * 255).astype(np.uint8)).resize((CELL, CELL), Image.NEAREST)) / 255
    out = arr.copy(); out[..., 3] = np.where(noise > t, out[..., 3], 0); return out


hurt = [paste(tint(crop, f), dx=d) for d, f in [(16, 0.85), (12, 0.5), (6, 0.15), (2, 0.0)]]
death = []
for sx, sy, f, d in [(1.0, 1.0, 0.8, 0), (1.0, 1.0, 0.4, 0), (1.02, 0.85, 0.2, 0), (1.06, 0.65, 0, 0.15),
                     (1.12, 0.45, 0, 0.35), (1.18, 0.28, 0, 0.55), (1.22, 0.18, 0, 0.78), (1.25, 0.12, 0, 0.95)]:
    p = paste(tint(crop, f) if f else crop, sx=sx, sy=sy)
    death.append(dissolve(p, d) if d else p)
if own_hurt:
    hurt = own_hurt
    if os.environ.get("HURT_FLASH"):   # HURT_FLASH=0.7: frame 0 is frame 1 flashed white
        hurt[0] = tint(hurt[1], float(os.environ["HURT_FLASH"]))
if own_death:
    death = own_death

sheet = np.zeros((CELL * 4, CELL * COLS, 4), np.uint8)
for r, frames in enumerate([idle, atk, hurt, death]):
    for c, f in enumerate(frames):
        sheet[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL] = f
Image.fromarray(sheet, "RGBA").save(OUT, optimize=True)
prev = Image.new("RGBA", (sheet.shape[1], sheet.shape[0]), (70, 80, 95, 255))
prev.alpha_composite(Image.fromarray(sheet, "RGBA"))
prev.save(OUT.replace(".png", "_preview.png"))
print("done", OUT)
