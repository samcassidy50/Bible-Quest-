"""Turn one generated creature image into a game sheet (128px cells; rows idle 8, attack 8, hurt 4,
death 8; facing left) with every animation built in code from that single sprite."""
import math, sys
from collections import deque
import numpy as np
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
import os
CELL, COLS = int(os.environ.get("CELL", 128)), 8
K = CELL / 128
GROUND = CELL - 9      # last row of the sprite: eight pixels above the cell bottom (scaled with CELL)
COLORS = int(os.environ.get("COLORS", 28))

im = Image.open(SRC).convert("RGB").resize((CELL, CELL), Image.BOX)
from PIL import ImageEnhance
im = ImageEnhance.Color(im).enhance(float(__import__("os").environ.get("SATURATION", "1.0")))
a = np.array(im).astype(int)
if __import__("os").environ.get("EYES_YELLOW") == "1":      # blue eye glints -> game-style yellow
    blue = (a[..., 2] > a[..., 0] + 25) & (a[..., 2] > a[..., 1] - 10)
    a[blue] = (235, 205, 70)
sat = a.max(2) - a.min(2)
lum = a.mean(2)
bg_like = (sat < 28) & (lum > 60)
if __import__("os").environ.get("KEY_DIST"):    # grey creatures (stone): key by distance from the corner colour
    corner = np.median(np.concatenate([a[:6, :6].reshape(-1, 3), a[:6, -6:].reshape(-1, 3)]), axis=0)
    bg_like = np.abs(a - corner).sum(2) < float(__import__("os").environ["KEY_DIST"])
bg = np.zeros(bg_like.shape, bool); q = deque()
for i in range(CELL):
    for (y, x) in ((0, i), (127, i), (i, 0), (i, 127)):
        if bg_like[y, x] and not bg[y, x]:
            bg[y, x] = True; q.append((y, x))
while q:
    y, x = q.popleft()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ny, nx = y + dy, x + dx
        if 0 <= ny < CELL and 0 <= nx < CELL and bg_like[ny, nx] and not bg[ny, nx]:
            bg[ny, nx] = True; q.append((ny, nx))
if __import__("os").environ.get("KEY_DIST"):    # enclosed keyed gaps (between legs, arm and body) are not reachable by the flood
    bg |= np.abs(a - np.array([255, 0, 255])).sum(2) < 150
fg = ~bg
# keep the largest blob
lab = np.zeros(fg.shape, int); n = 0; sizes = {}
for y0 in range(CELL):
    for x0 in range(CELL):
        if fg[y0, x0] and not lab[y0, x0]:
            n += 1; lab[y0, x0] = n; qq = deque([(y0, x0)]); c = 0
            while qq:
                y, x = qq.popleft(); c += 1
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < CELL and 0 <= nx < CELL and fg[ny, nx] and not lab[ny, nx]:
                            lab[ny, nx] = n; qq.append((ny, nx))
            sizes[n] = c
fg = lab == max(sizes, key=sizes.get)
if __import__("os").environ.get("KEEP_BITS") == "1":   # floating extras (flames, bubbles) stay if big enough
    for k, c in sizes.items():
        if c >= 60 * K * K: fg |= lab == k

# one palette for the whole creature
rgb = a.astype(np.uint8)
q_img = Image.fromarray(np.where(fg[..., None], rgb, 0).astype(np.uint8)).quantize(
    colors=COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
out = np.zeros((CELL, CELL, 4), np.uint8)
out[..., :3] = np.array(q_img)
out[..., 3] = np.where(fg, 255, 0)
# Remove stray dark holes on the upper body (the generator sometimes leaves a vent-like crater):
# dark pixels fully inside the shape, in the top part, in blobs of 10+ pixels, filled with the
# average of the nearby body colour.
ys, xs = np.nonzero(out[..., 3])
top, hgt = ys.min(), ys.max() - ys.min() + 1
alpha = out[..., 3] > 0
pad = np.pad(alpha, 1)
inner = alpha & pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:] \
    & pad[:-2, :-2] & pad[2:, 2:] & pad[:-2, 2:] & pad[2:, :-2]
qlum = out[..., :3].astype(int).mean(2)
cand = inner & (qlum < 55)
cand[int(top + 0.30 * hgt):] = False
seen = np.zeros_like(cand)
for y0 in range(CELL):
    for x0 in range(CELL):
        if cand[y0, x0] and not seen[y0, x0]:
            blob = []; qq = deque([(y0, x0)]); seen[y0, x0] = True
            while qq:
                y, x = qq.popleft(); blob.append((y, x))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < CELL and 0 <= nx < CELL and cand[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True; qq.append((ny, nx))
            if len(blob) >= 10 * K * K and __import__("os").environ.get("FILL_HOLES") == "1":
                print("filling dark blob of", len(blob), "pixels")
                hole = np.zeros((CELL, CELL), bool)
                for (y, x) in blob: hole[y, x] = True
                ring = hole.copy()
                for _ in range(2):                      # take the pale rim around the hole too
                    p = np.pad(ring, 1)
                    ring = (p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & alpha
                for (y, x) in zip(*np.nonzero(ring)):
                    win = (slice(max(0, y - 8), y + 9), slice(max(0, x - 8), x + 9))
                    ok = alpha[win] & (qlum[win] >= 55) & ~ring[win]
                    if ok.any():
                        out[y, x, :3] = out[win][..., :3][ok].mean(0).astype(np.uint8)
ys, xs = np.nonzero(out[..., 3])
sprite = out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
sh, sw = sprite.shape[:2]
print("sprite", sw, "x", sh)


def stretch(arr, sx=1.0, sy=1.0):
    h, w = arr.shape[:2]
    nh, nw = max(1, round(h * sy)), max(1, round(w * sx))
    yy = (np.arange(nh) * h / nh).astype(int); xx = (np.arange(nw) * w / nw).astype(int)
    return arr[yy][:, xx]


def place(arr, dx=0, dy=0):
    """Bottom-centre anchored on the ground line; dx<0 is toward the hero (left), dy<0 is up."""
    dx, dy = round(dx * K), round(dy * K)
    h, w = arr.shape[:2]
    canvas = np.zeros((CELL, CELL, 4), np.uint8)
    x0 = (CELL - w) // 2 + dx
    x0 = min(max(x0, 1), CELL - w - 1)          # wide sprites: never clip at the cell edge
    y0 = max(GROUND - h + 1 + dy, 0)        # a tall sprite never loses its top in the jump
    for j in range(h):
        ty = y0 + j
        if not 0 <= ty < CELL: continue
        for i in range(w):
            tx = x0 + i
            if 0 <= tx < CELL and arr[j, i, 3]:
                canvas[ty, tx] = arr[j, i]
    return canvas


def tint(arr, amt):
    o = arr.copy(); m = o[..., 3] > 0
    o[..., :3][m] = (o[..., :3][m] * (1 - amt) + 255 * amt).astype(np.uint8)
    return o


def dissolve(arr, t):
    noise = np.random.default_rng(3).random(arr.shape[:2])
    o = arr.copy(); o[..., 3] = np.where(noise > t, o[..., 3], 0); return o


# idle (8): slow heavy breathing
idle = []
for i in range(8):
    t = math.sin(i / 8 * math.tau)
    idle.append(place(stretch(sprite, 1 - 0.012 * t, 1 + 0.03 * t)))

# attack (8): crouch, hop toward the hero, belly slam, recover
#         sx    sy    dx   dy
atk = [(1.06, 0.93, 0, 0), (1.10, 0.88, 0, 0), (1.12, 0.86, -1, 0),
       (0.95, 1.08, -7, -16), (0.96, 1.06, -12, -10),
       (1.14, 0.84, -14, 0), (1.08, 0.92, -8, 0), (1.0, 1.0, 0, 0)]
# A wide sprite has little room: halve how much the squash widens it.
attack = [place(stretch(sprite, 1 + (sx - 1) * 0.5, sy), dx=dx, dy=dy) for sx, sy, dx, dy in atk]

# hurt (4): flash and get knocked back (away from the hero, to the right)
hurt = [place(tint(sprite, f), dx=d) for d, f in [(8, 0.85), (6, 0.5), (3, 0.15), (1, 0.0)]]

# death (8): flash, sag and flatten, dissolve
death = []
for sx, sy, f, d in [(1.0, 1.0, 0.8, 0), (1.0, 1.0, 0.4, 0), (1.04, 0.85, 0.2, 0), (1.10, 0.62, 0, 0.12),
                     (1.18, 0.42, 0, 0.32), (1.26, 0.26, 0, 0.55), (1.30, 0.16, 0, 0.8), (1.32, 0.1, 0, 0.96)]:
    p = stretch(sprite, 1 + (sx - 1) * 0.4, sy)
    if f: p = tint(p, f)
    p = place(p)
    death.append(dissolve(p, d) if d else p)

rows = [idle, attack, hurt, death]
sheet = np.zeros((CELL * 4, CELL * COLS, 4), np.uint8)
for r, fr in enumerate(rows):
    for c, f in enumerate(fr):
        sheet[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL] = f
Image.fromarray(sheet, "RGBA").save(OUT)
prev = Image.new("RGBA", (sheet.shape[1], sheet.shape[0]), (70, 80, 95, 255))
prev.alpha_composite(Image.fromarray(sheet, "RGBA"))
prev.save(OUT.replace(".png", "_preview.png"))
print("done", OUT)
