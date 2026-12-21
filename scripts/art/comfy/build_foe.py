"""Clean the img2img frames into a game-layout sheet (idle 8, attack 8, hurt 4, death 8; 128px cells).
Idle and attack are generated from the game's own frames, so they stay aligned with its cells.
Hurt and death are built in code from the cleaned idle frame (or, with PAINTED_ROWS, copied from the
painted guide sheet).

Options (environment):
  KEEP_EYES=1      copy the guide's eyes onto every frame (yellow eyes; or FACE_COLORS)
  FACE_COLORS=hex,…  the guide's face colours (eyes, pupils' glints, mouth, teeth): with KEEP_EYES=1,
                   every guide pixel of these colours, plus the dark pixels (brows, pupils) in their
                   box, is copied exactly onto each idle and attack frame, so the face never drifts
  FACE_DARK=80     how dark (mean RGB) a guide pixel must be to count as a brow or pupil
  ACCENT=hex,…     colours (beak, eyes) that get their own small palette instead of the built-in
                   red/yellow test; ACCENT=none: one palette for everything
  NO_SHADOW=1      don't remove a light ground shadow (guides painted without one)
  PAINTED_ROWS=hurt,death  take these rows from the guide as painted, instead of building them
  PAINTED_KEEP=hex,…  with PAINTED_ROWS: snap the painted rows to this sheet's palette too, except
                   these colours (smoke, sparks), so they match the redrawn rows
"""
import os
import sys
from collections import deque
import numpy as np
from PIL import Image

OUT, GAME, IDLE_PREFIX, ATK_PREFIX = sys.argv[1:5]   # e.g. out.png game-sheet.png s3idle s3atk
OUTDIR = "C:/ComfyUI/ComfyUI_windows_portable/ComfyUI/output/"
CELL, COLS = 128, 8
BODY_COLORS, RED_COLORS = 24, 8

game = np.array(Image.open(GAME).convert("RGBA"))

def dilate(m, r):
    out = m.copy()
    for _ in range(r):
        p = np.pad(out, 1)
        out = (p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
               | p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2])
    return out

def load_frames(prefix, row):
    frames = []
    for i in range(8):
        im = Image.open(f"{OUTDIR}{prefix}_game_{prefix}_{i}_00001_.png").convert("RGB").resize((128, 128), Image.BOX)
        a = np.array(im).astype(int)
        guide = game[row * 128:(row + 1) * 128, i * 128:(i + 1) * 128, 3] > 0
        zone = dilate(guide, 5)                      # the new art may bulge a little past the guide
        sat = a.max(2) - a.min(2); lum = a.mean(2)
        bg_like = (sat < 30) & (lum > 120)
        # flood the background from the border through bg-like pixels, plus anything outside the zone
        bg = np.zeros(bg_like.shape, bool); q = deque()
        for x in range(128):
            for y in (0, 127):
                if bg_like[y, x] and not bg[y, x]: bg[y, x] = True; q.append((y, x))
        for y in range(128):
            for x in (0, 127):
                if bg_like[y, x] and not bg[y, x]: bg[y, x] = True; q.append((y, x))
        while q:
            y, x = q.popleft()
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < 128 and 0 <= nx < 128 and bg_like[ny, nx] and not bg[ny, nx]:
                    bg[ny, nx] = True; q.append((ny, nx))
        fg = ~bg & zone
        # the soft tan ground shadow: low-saturation light/brown pixels under the coil
        shadow = fg & (lum > 110) & (sat < 70) & (a[..., 0] > a[..., 1]) & (a[..., 1] > a[..., 2])
        if os.environ.get("NO_SHADOW") != "1":
            fg &= ~shadow
        # keep the largest blob
        lab = np.zeros(fg.shape, int); n = 0; sizes = {}
        for y0 in range(128):
            for x0 in range(128):
                if fg[y0, x0] and not lab[y0, x0]:
                    n += 1; lab[y0, x0] = n; qq = deque([(y0, x0)]); c = 0
                    while qq:
                        y, x = qq.popleft(); c += 1
                        for dy in (-1, 0, 1):
                            for dx in (-1, 0, 1):
                                ny, nx = y + dy, x + dx
                                if 0 <= ny < 128 and 0 <= nx < 128 and fg[ny, nx] and not lab[ny, nx]:
                                    lab[ny, nx] = n; qq.append((ny, nx))
                    sizes[n] = c
        fg = lab == max(sizes, key=sizes.get)
        frames.append((a, fg))
    return frames

idle = load_frames(IDLE_PREFIX, 0)
atk = load_frames(ATK_PREFIX, 1)
allf = idle + atk

# ---- one shared palette across every frame (this is what calms the flicker) ----
ACCENT = os.environ.get("ACCENT", "")
ACCENT_RGB = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in ACCENT.split(",") if len(h) == 6]) if ACCENT not in ("", "none") else None

def is_red(a):
    """Rare, saturated accent colours (red eyes, yellow lightning) get their own small palette,
    because plain median cut would merge them into the body colours."""
    if ACCENT == "none":
        return np.zeros(a.shape[:2], bool)
    if ACCENT_RGB is not None:
        d = ((a[..., None, :].astype(int) - ACCENT_RGB[None, None]) ** 2).sum(-1).min(-1)
        return d < 45 ** 2
    red = (a[..., 0] > a[..., 1] + 35) & (a[..., 0] > 110)
    yellow = (a[..., 0] > 150) & (a[..., 1] > 110) & (a[..., 2] < 90)
    return red | yellow
body_px = np.concatenate([a[fg & ~is_red(a)] for a, fg in allf]).astype(np.uint8)
red_px = np.concatenate([a[fg & is_red(a)] for a, fg in allf]).astype(np.uint8)

def palette_from(px, k):
    side = int(np.ceil(np.sqrt(len(px))))
    pad = np.zeros((side * side, 3), np.uint8); pad[:len(px)] = px
    q = Image.fromarray(pad.reshape(side, side, 3)).quantize(colors=k, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = np.array(q.getpalette()[:k * 3]).reshape(-1, 3)
    return pal

body_pal = palette_from(body_px, BODY_COLORS)
red_pal = palette_from(red_px, RED_COLORS) if len(red_px) else body_pal[:1]

def snap(rgb, pal):
    d = ((rgb[:, None, :].astype(int) - pal[None, :, :]) ** 2).sum(2)
    return pal[d.argmin(1)].astype(np.uint8)

def finish(a, fg):
    out = np.zeros((128, 128, 4), np.uint8)
    red = fg & is_red(a); body = fg & ~red
    if body.any(): out[..., :3][body] = snap(a[body], body_pal)
    if red.any(): out[..., :3][red] = snap(a[red], red_pal)
    out[..., 3] = np.where(fg, 255, 0)
    return out

idle_f = [finish(a, fg) for a, fg in idle]
atk_f = [finish(a, fg) for a, fg in atk]

# ---- optional: keep the original's eyes (set KEEP_EYES=1) ----
# The generated eyes drift or turn round and cute; the poses line up with the game's frames, so copy
# the original's yellow eye pixels (plus the dark brow pixels touching them) over the new frame and
# first wipe any generated eye in the neighbourhood.
FACE = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in os.environ.get("FACE_COLORS", "").split(",") if len(h) == 6]

def keep_face(frame, game_cell):
    """Copy the guide's face exactly: its face colours, plus dark pixels (brows, pupils) in their box."""
    out = frame.copy()
    g = game_cell.astype(int)
    mask = np.zeros(g.shape[:2], bool)
    for col in FACE:
        mask |= (g[..., 3] > 0) & (g[..., 0] == col[0]) & (g[..., 1] == col[1]) & (g[..., 2] == col[2])
    if not mask.any():
        return out
    ys, xs = np.nonzero(mask)
    box = np.zeros_like(mask); box[max(0, ys.min() - 1):ys.max() + 2, max(0, xs.min() - 1):xs.max() + 2] = True
    take = box & (g[..., 3] > 0) & (mask | (g[..., :3].mean(2) < int(os.environ.get("FACE_DARK", "80"))))
    out[..., :3][take] = g[..., :3][take].astype(np.uint8)
    out[..., 3][take] = 255
    return out

def keep_eyes(frame, game_cell):
    if FACE:
        return keep_face(frame, game_cell)
    out = frame.copy()
    g = game_cell.astype(int)
    if os.environ.get("EYE_BOX"):   # eyes that are white/dark in the original: redraw them yellow inside this box (x0,y0,x1,y1)
        bx0, by0, bx1, by1 = [int(v) for v in os.environ["EYE_BOX"].split(",")]
        sub = g[by0:by1, bx0:bx1]
        glum = sub[..., :3].mean(2)
        white = (sub[..., 3] > 0) & ((glum > 215) | ((sub[..., 2] > 200) & (sub[..., 0] < 170) & (sub[..., 2] - sub[..., 0] > 60)))   # white or blue glints
        if os.environ.get("EYE_BLUE"): white &= ~(glum > 215)   # light body: only the blue glints count as eyes
        dark = (sub[..., 3] > 0) & (glum < 70)
        if os.environ.get("EYE_GROW") and white.any():   # tiny glints: make each a 2x2 glow
            gr = white.copy(); gr[:, 1:] |= white[:, :-1]; gr[1:, :] |= white[:-1, :]; gr[1:, 1:] |= white[:-1, :-1]
            white = gr & (sub[..., 3] > 0)
        if white.any():
            o = out[by0:by1, bx0:bx1]
            o[..., :3][dark] = (22, 28, 48); o[..., 3][dark] = 255
            o[..., :3][white] = tuple(int(v) for v in os.environ.get("EYE_COLOR", "240,210,70").split(",")); o[..., 3][white] = 255
        return out
    yellow = (g[..., 3] > 0) & (g[..., 0] > 200) & (g[..., 1] > 170) & (g[..., 2] < 175)
    if yellow.sum() < 2:
        return out
    ys, xs = np.nonzero(yellow)
    y0, y1, x0, x1 = ys.min() - 1, ys.max() + 1, xs.min() - 1, xs.max() + 1
    # wipe generated eyes: yellow-ish, or isolated near-white specks surrounded by dark, within 6px
    Y0, Y1, X0, X1 = max(0, y0 - 6), min(128, y1 + 7), max(0, x0 - 6), min(128, x1 + 7)
    reg = out[Y0:Y1, X0:X1].astype(int)
    lum = reg[..., :3].mean(2)
    dark = (reg[..., 3] > 0) & (lum < 80)
    if dark.any():
        cavity = np.median(reg[..., :3][dark], axis=0).astype(np.uint8)
        pad = np.pad(dark, 2)
        near_dark = sum(pad[2 + dy:2 + dy + dark.shape[0], 2 + dx:2 + dx + dark.shape[1]]
                        for dy in (-2, -1, 0, 1, 2) for dx in (-2, -1, 0, 1, 2) if (dy or dx)) >= 14
        ye = (reg[..., 3] > 0) & (reg[..., 0] > 150) & (reg[..., 1] > 110) & (reg[..., 2] < 140)
        wh = (reg[..., 3] > 0) & (lum > 170) & near_dark
        wipe = ye | wh
        sub = out[Y0:Y1, X0:X1]
        sub[..., :3][wipe] = cavity
    # paste the original eye (yellow + dark brow pixels inside the box), snapped to this sheet's palette
    box = np.zeros_like(yellow); box[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = True
    glum = g[..., :3].mean(2)
    take = box & (g[..., 3] > 0) & (yellow | (glum < 80))
    if take.any():
        px = g[..., :3][take].astype(np.uint8)
        snapped = np.where(((px[:, 0] > 200) & (px[:, 1] > 170))[:, None], snap(px, red_pal), snap(px, body_pal))
        out[..., :3][take] = snapped
        out[..., 3][take] = 255
    return out

if os.environ.get("KEEP_EYES") == "1":
    idle_f = [keep_eyes(f, game[0:128, i * 128:(i + 1) * 128]) for i, f in enumerate(idle_f)]
    atk_f = [keep_eyes(f, game[128:256, i * 128:(i + 1) * 128]) for i, f in enumerate(atk_f)]

# ---- hurt + death, built from idle frame 0 (still facing left, as in the game) ----
base = idle_f[0]
ys, xs = np.nonzero(base[..., 3])
y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
crop = base[y0:y1 + 1, x0:x1 + 1]
ground = y1                                       # bottom row of the sprite

def paste(arr, dx=0, sy=1.0, sx=1.0):
    h, w = arr.shape[:2]
    nh, nw = max(1, round(h * sy)), max(1, round(w * sx))
    yy = (np.arange(nh) * h / nh).astype(int); xx = (np.arange(nw) * w / nw).astype(int)
    r = arr[yy][:, xx]
    canvas = np.zeros((128, 128, 4), np.uint8)
    ty0 = ground - nh + 1; tx0 = x0 + (w - nw) // 2 + dx
    for j in range(nh):
        ty = ty0 + j
        if not 0 <= ty < 128: continue
        for i in range(nw):
            tx = tx0 + i
            if 0 <= tx < 128 and r[j, i, 3]: canvas[ty, tx] = r[j, i]
    return canvas

def tint(arr, amt):
    out = arr.copy(); m = out[..., 3] > 0
    out[..., :3][m] = (out[..., :3][m] * (1 - amt) + 255 * amt).astype(np.uint8)
    return out

def dissolve(arr, t):
    noise = np.random.default_rng(3).random(arr.shape[:2])
    out = arr.copy(); out[..., 3] = np.where(noise > t, out[..., 3], 0); return out

hurt_f = [paste(tint(crop, f), dx=d) for d, f in [(8, 0.85), (6, 0.5), (3, 0.15), (1, 0.0)]]
death_f = []
for sx, sy, f, d in [(1.0, 1.0, 0.8, 0), (1.0, 1.0, 0.4, 0), (1.02, 0.85, 0.2, 0), (1.06, 0.65, 0, 0.15),
                     (1.12, 0.45, 0, 0.35), (1.18, 0.28, 0, 0.55), (1.22, 0.18, 0, 0.78), (1.25, 0.12, 0, 0.95)]:
    p = paste(tint(crop, f) if f else crop, sx=sx, sy=sy)
    death_f.append(dissolve(p, d) if d else p)

for name in [r for r in os.environ.get("PAINTED_ROWS", "").split(",") if r]:
    r = {"hurt": 2, "death": 3}[name]
    painted = [game[r * 128:(r + 1) * 128, i * 128:(i + 1) * 128].copy() for i in range(4 if r == 2 else 8)]
    if os.environ.get("PAINTED_KEEP"):
        keep = {tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in os.environ["PAINTED_KEEP"].split(",") if len(h) == 6}
        face = set(FACE)
        pal = np.concatenate([body_pal, red_pal])
        for cell in painted:
            m = cell[..., 3] > 0
            px = cell[..., :3][m]
            hold = np.array([tuple(p) in keep or tuple(p) in face for p in px.tolist()], bool)
            px[~hold] = snap(px[~hold], pal) if (~hold).any() else px[~hold]
            cell[..., :3][m] = px
    if name == "hurt": hurt_f = painted
    else: death_f = painted

rows = [idle_f, atk_f, hurt_f, death_f]
sheet = np.zeros((CELL * 4, CELL * COLS, 4), np.uint8)
for r, fr in enumerate(rows):
    for c, f in enumerate(fr):
        sheet[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL] = f
Image.fromarray(sheet, "RGBA").save(OUT)
prev = Image.new("RGBA", (sheet.shape[1], sheet.shape[0]), (70, 80, 95, 255))
prev.alpha_composite(Image.fromarray(sheet, "RGBA"))
prev.save(OUT.replace(".png", "_preview.png"))
print("done", OUT, "body colours", len(body_pal), "red colours", len(red_pal))
