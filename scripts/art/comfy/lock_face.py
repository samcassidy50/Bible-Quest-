"""Give every frame of a restyled foe the same face, then build the game sheet (128px cells, one shared palette).

img2img redraws each frame on its own, so the face drifts from frame to frame. This cuts the face out of one
chosen frame (the reference) and pastes it, feathered, onto the frames named below, moved and scaled to where
the painter put the body in that frame. The painter records that position (FACE_AT in paint_foes.py), saved
as JSON: {"idle_0": [cx, cy, rx, ry], ...}.

Usage:
  lock_face.py <painted sheet> <body.json> <comfy output dir> <out.png>
               <ref image> <ref window x0,y0,size> <ref body cx,cy,rx,ry>
               <row spec>...
Row spec: prefix:row:count:x0,y0,size:lock   (lock = 1 to paste the face on that row's frames)
The raw frames are read as <comfy output>/<prefix>_<row>_<col>_out_00001_.png (what restyle_sheet.py saves).
Env: FACE=dx,dy,hw,hh  the face ellipse around the body centre, in units of the body radii
     (default -0.44,-0.12,0.62,0.52: left of centre, since the foe faces left).
"""
import json, os, sys
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SHEET, BODY, OUT_DIR, OUT, REF, REF_WIN, REF_BODY = sys.argv[1:8]
ROWS = sys.argv[8:]
CELL, COLS, K, COLORS, ACCENTS = 128, 8, 2, 36, 12
STATES = ("idle", "attack", "hurt", "death")
FDX, FDY, FHW, FHH = [float(v) for v in os.environ.get("FACE", "-0.44,-0.12,0.62,0.52").split(",")]

sheet = Image.open(SHEET).convert("RGBA")
body = json.load(open(BODY))
rx0, ry0, rw = [int(v) for v in REF_WIN.split(",")]
rcx, rcy, rrx, rry = [float(v) for v in REF_BODY.split(",")]
ref = Image.open(REF).convert("RGB")
S = ref.width  # generated images are square


def face_box(cx, cy, rx, ry):
    """The face ellipse (centre, half sizes) in 128px cell coordinates."""
    return cx + FDX * rx, cy + FDY * ry, FHW * rx, FHH * ry


# Cut the reference face (with a margin) and a feathered elliptical mask, in the reference's pixels.
fx, fy, fw, fh = face_box(rcx, rcy, rrx, rry)
k_ref = S / rw
px, py, pw, ph = (fx - rx0) * k_ref, (fy - ry0) * k_ref, fw * k_ref, fh * k_ref
pad = 0.35
box = (int(px - pw * (1 + pad)), int(py - ph * (1 + pad)), int(px + pw * (1 + pad)), int(py + ph * (1 + pad)))
patch = ref.crop(box)
mask = Image.new("L", patch.size, 0)
ImageDraw.Draw(mask).ellipse(
    (patch.width / 2 - pw, patch.height / 2 - ph, patch.width / 2 + pw, patch.height / 2 + ph), fill=255
)
mask = mask.filter(ImageFilter.GaussianBlur(pw * 0.12))


def lock(img, win, b):
    x0, y0, w = win
    k = S / w
    tx, ty, tw, th = face_box(*b)
    sx, sy = (tw * k) / pw, (th * k) / ph
    size = (max(1, round(patch.width * sx)), max(1, round(patch.height * sy)))
    p, m = patch.resize(size, Image.LANCZOS), mask.resize(size, Image.LANCZOS)
    out = img.copy()
    out.paste(p, (round((tx - x0) * k - size[0] / 2), round((ty - y0) * k - size[1] / 2)), m)
    return out


def dilate(m, r):
    out = m.copy()
    for _ in range(r):
        p = np.pad(out, 1)
        out = (p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
               | p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2])
    return out


def key(a, guide):
    """Sprite = not grey background reachable from the border, and inside the guide zone (as restyle_sheet.py)."""
    n = a.shape[0]
    sat = a.max(2) - a.min(2); lum = a.mean(2)
    bg_like = (sat < 30) & (lum > 110) | ~guide
    bg = np.zeros(bg_like.shape, bool); q = deque()
    for i in range(n):
        for (y, x) in ((0, i), (n - 1, i), (i, 0), (i, n - 1)):
            if bg_like[y, x] and not bg[y, x]: bg[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < n and 0 <= nx < n and bg_like[ny, nx] and not bg[ny, nx]:
                bg[ny, nx] = True; q.append((ny, nx))
    return ~bg


big = np.zeros((4 * CELL * K, COLS * CELL * K, 4), np.uint8)
for spec in ROWS:
    prefix, row, count, win, do_lock = spec.split(":")
    row, count, do_lock = int(row), int(count), do_lock == "1"
    x0, y0, w = [int(v) for v in win.split(",")]
    for c in range(count):
        img = Image.open(f"{OUT_DIR}/{prefix}_{row}_{c}_out_00001_.png").convert("RGB")
        if do_lock:
            img = lock(img, (x0, y0, w), body[f"{STATES[row]}_{c}"])
        a = np.array(img.resize((w * K, w * K), Image.BOX)).astype(int)
        cell = sheet.crop((c * CELL + x0, row * CELL + y0, c * CELL + x0 + w, row * CELL + y0 + w))
        guide = np.array(cell.split()[3].resize((w * K, w * K), Image.NEAREST)) > 0
        fg = key(a, dilate(guide, 3 * K))
        y, x = row * CELL * K + y0 * K, c * CELL * K + x0 * K
        big[y:y + w * K, x:x + w * K][fg] = np.dstack([a, np.full(a.shape[:2], 255)])[fg]
    print(prefix, row, count, "locked" if do_lock else "", flush=True)

# Down to the game's 128px cells (premultiplied box filter), on one shared palette (as halve_sheet.py).
f = big.astype(float)
al = f[..., 3:4] / 255
box2 = lambda x: x.reshape(x.shape[0] // 2, 2, x.shape[1] // 2, 2, x.shape[2]).mean((1, 3))
A = box2(al); R = box2(f[..., :3] * al) / np.maximum(A, 1e-6)
fg = A[..., 0] > 0.5
# Bright accents (yellow eyes, gold coins, the teal patch) get a palette of their own: one shared median cut
# would merge them into the many burlap browns and wash them out.
sat = R.max(2) - R.min(2)
gold = ((R[..., 0] + R[..., 1]) / 2 - R[..., 2] > 115) & (R[..., 1] > 140)
teal = (R[..., 2] > R[..., 0] + 15) & (sat > 30)
accent = fg & (gold | teal)


def palette(px, k):
    return np.array(Image.fromarray(px.astype(np.uint8).reshape(-1, 1, 3)).quantize(k, method=Image.MEDIANCUT)
                    .getpalette()[:k * 3]).reshape(-1, 3)


snap = np.zeros(R.shape, np.uint8)
for part, k in ((fg & ~accent, COLORS - ACCENTS), (accent, ACCENTS)):
    if part.any():
        pal = palette(R[part], k)
        snap[part] = pal[((R[part][:, None, :] - pal[None]) ** 2).sum(2).argmin(1)]
out = np.dstack([snap, (fg * 255).astype(np.uint8)]); out[~fg] = 0

painted = np.array(sheet)
# KEEP_EYES=1: on the locked rows, copy the painter's own eye pixels (yellow and pupils) over the shrunk frame.
# They line up because the face was placed on the painter's body position. Eyes this small don't survive the
# shrink on their own.
if os.environ.get("KEEP_EYES") == "1":
    eye_cols = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in os.environ.get("EYE_COLS", "f08a1c,ffe14a,fffbd0,141222").split(",")]
    for spec in ROWS:
        prefix, row, count, win, do_lock = spec.split(":")
        if do_lock != "1":
            continue
        row = int(row)
        for c in range(int(count)):
            cy, cx, rx, ry = body[f"{STATES[row]}_{c}"][1], body[f"{STATES[row]}_{c}"][0], body[f"{STATES[row]}_{c}"][2], body[f"{STATES[row]}_{c}"][3]
            ys, ye_, xs, xe = int(cy - ry), int(cy + 2), int(cx - rx), int(cx + 4)  # the face's part of the body
            sub = painted[row * CELL + ys:row * CELL + ye_, c * CELL + xs:c * CELL + xe]
            m = np.zeros(sub.shape[:2], bool)
            for col in eye_cols:
                m |= (sub[..., 3] > 0) & np.all(sub[..., :3] == col, axis=2)
            o = out[row * CELL + ys:row * CELL + ye_, c * CELL + xs:c * CELL + xe]
            o[m] = sub[m]
# PAINTED=row:from_col: those frames come straight from the painted sheet (e.g. a death row's smoke puff,
# which the grey keying would cut away).
if os.environ.get("PAINTED"):
    pr, pc = [int(v) for v in os.environ["PAINTED"].split(":")]
    out[pr * CELL:(pr + 1) * CELL, pc * CELL:] = painted[pr * CELL:(pr + 1) * CELL, pc * CELL:]
Image.fromarray(out).save(OUT)
print("wrote", OUT)
