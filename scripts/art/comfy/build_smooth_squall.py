"""Build the smooth squall sheet from ONE redrawn body, moved in code, so no frame can drift.

    python build_smooth_squall.py <parts dir> <out.png>

Qwen redraws the cloud a little differently in every frame, and its three trailing wisps change
shape through the idle, so build_smooth_foe.py's body fitting is not enough here. Instead:
  - <parts>/idle-0.png is the only body: it bobs, swells and squashes on the painted squall's own
    timing (squall_frame in paint_foes.py), and a travelling wave bends its wisps;
  - <parts>/parts/face-hurt.png is the same picture with a hurt face (hurt row, start of death);
  - <parts>/parts/wind.png is the gust alone, pinned to the mouth and kept inside the cell;
  - the round blowing mouth, the falling rain and the puffs it bursts into are drawn here.
Same layout as build_smooth_foe.py (256px cells, ground line at y=240). Needs numpy and scipy
(ComfyUI's embedded Python). Also writes <out>_preview.png."""
import math
import os
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from foe_engine import ease, noise  # noqa: E402
from paint_foes import SQUALL  # noqa: E402

SRC, OUT = sys.argv[1:3]
W, CELL, U = 1024, 256, 8                  # working cell, sheet cell, working px per native px
TAU = math.tau
ANCHOR_SRC, ANCHOR = (540, 752), (614, 790)   # bottom middle of the body: in idle-0 / in the cell
BODY = 0.71                                # idle-0 is drawn larger than the guide
MOUTH = (292, 633)                         # in idle-0; the blowing mouth covers the frown there
WIND_AT = (362, 714)                       # where the streams meet in wind.png; the white blob right of it goes
INK = np.array([20, 24, 66.0])
YY, XX = np.mgrid[0:W, 0:W].astype(float)


def cut(path, holes=False):
    """Frame on grey -> premultiplied float RGBA (0..1), background removed with a soft edge.
    `holes` also clears grey enclosed by paint (the gaps between the streams of wind)."""
    a = np.asarray(Image.open(path).convert("RGB")).astype(float)
    m = np.stack([ndi.median_filter(a[..., i], 7) for i in range(3)], -1)
    bg = np.median(np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3)]), 0)
    alpha = np.clip((np.sqrt(((m - bg) ** 2).sum(2)) - 14) / 32, 0, 1)
    lab, _ = ndi.label(alpha < 1)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    if not holes:
        alpha = np.where(np.isin(lab, border[border > 0]), alpha, 1.0)
    rgb = np.clip(a - (1 - alpha[..., None]) * bg, 0, 255 * alpha[..., None]) / 255
    return np.dstack([rgb, alpha])


def sample(im, x, y):
    return np.stack([ndi.map_coordinates(im[..., k], [y, x], order=1, cval=0) for k in range(4)], -1)


def over(dst, src):
    return src + dst * (1 - src[..., 3:4])


def paint(shape, rgb):
    return np.dstack([np.broadcast_to(np.asarray(rgb) / 255, shape.shape + (3,)) * shape[..., None], shape])


def split_rain(im):
    """The body alone, and one raindrop as a small sprite."""
    lab, n = ndi.label(im[..., 3] > 0.1)
    sizes = ndi.sum(np.ones_like(lab), lab, range(1, n + 1))
    body = im * (lab == 1 + int(np.argmax(sizes)))[..., None]
    drops = [i for i in range(n) if 300 < sizes[i] < 4000 and ndi.find_objects(lab)[i][0].start > 752]
    drop = ndi.find_objects(lab)[drops[0]] if drops else None
    return body, im[drop] if drop else None


idle0, DROP = split_rain(cut(f"{SRC}/idle-0.png"))
hurt0, _ = split_rain(cut(f"{SRC}/parts/face-hurt.png"))
assert DROP is not None, "no raindrop found under the cloud in idle-0.png"

wind = cut(f"{SRC}/parts/wind.png", holes=True)


def body_frame(im, f, at=(0, 0), sx=1.0, sy=1.0, mouth=0.0, wave=1.0):
    """The body placed in the cell. Returns the frame and where its mouth is."""
    kx, ky = BODY * sx, BODY * sy
    ox, oy = ANCHOR[0] + at[0] * U, ANCHOR[1] + at[1] * U
    x = (XX - ox) / kx + ANCHOR_SRC[0]
    y = (YY - oy) / ky + ANCHOR_SRC[1]
    if mouth:
        # a round dark mouth over the frown, on the body itself so it moves with it
        d = np.hypot((x - MOUTH[0]) / (33 * mouth), (y - MOUTH[1]) / (37 * mouth))
        hole = np.clip((1 - d) * 33 * mouth * kx + 0.5, 0, 1)
    t = np.clip((x - 705) / 240, 0, 1.2) ** 1.5
    y = y - wave * 26 * t * np.sin(TAU * f / 8 - (x - 705) / 110 + (y - 550) / 130)
    out = sample(im, x, y)
    if mouth:
        out = over(out, paint(hole, INK))
    return out, (ox + (MOUTH[0] - ANCHOR_SRC[0]) * kx, oy + (MOUTH[1] - ANCHOR_SRC[1]) * ky)


def rain(frame, f, at, k=1.0):
    """Six drops falling in a seamless 8-frame loop, slanting back as the cloud rushes on."""
    h, w = DROP.shape[:2]
    top, fall = ANCHOR[1] + 14, 945 - ANCHOR[1] - 14
    for i in range(6):
        p = (f / 8 + noise(i, 5, 9)) % 1
        x = ANCHOR[0] - 235 + i * 72 + at[0] * U - p * 40
        y = top + p * fall
        s = 0.62 * k * min(1, p * 6, (1 - p) * 5 + 0.2)
        if s > 0.1:
            frame = over(sample(DROP, (XX - x) / s + w / 2, (YY - y) / s + h / 2), frame)
    return frame


def gust(frame, mouth, length, fade=1.0):
    """The gust, its streams pinched together so that they all leave the mouth."""
    s, sy = 1.08 * length, 0.8 * (0.4 + 0.6 * length)
    x = (XX - mouth[0]) / s + WIND_AT[0]
    near = np.clip((x - 60) / (WIND_AT[0] - 60), 0, 1) ** 0.6
    # streams narrow to the mouth's height, and the open ends fade out inside its dark hole
    y = (YY - mouth[1]) / (sy * (1 - 0.62 * near)) + WIND_AT[1]
    w = sample(wind, np.where(x <= WIND_AT[0], x, -9), y)
    w *= (np.clip((WIND_AT[0] - x) / 16, 0, 1) * fade)[..., None]
    return over(frame, w)


def flash(frame, k):
    out = frame.copy()
    out[..., :3] = out[..., :3] * (1 - k) + out[..., 3:4] * k
    return out


def ball(frame, cx, cy, r, tones, edge):
    """One soft-shaded puff in the body's look."""
    d = np.hypot(XX - cx, YY - cy)
    lit = np.clip(np.hypot(XX - cx + r * 0.38, YY - cy + r * 0.42) / (r * 1.45), 0, 1)
    stops = np.linspace(0, 1, len(tones))
    rgb = np.stack([np.interp(lit, stops, [t[k] for t in tones]) for k in range(3)], -1)
    shine = np.clip((1 - np.hypot((XX - cx + r * 0.42) / (r * 0.26), (YY - cy + r * 0.46) / (r * 0.17))) * 4, 0, 1)[..., None]
    rgb = rgb * (1 - shine) + np.array([246, 251, 255.0]) * shine
    line = min(9, r * 0.3)
    inside = np.clip(r - line - d + 0.5, 0, 1)[..., None]
    rgb = rgb * inside + np.array(edge, float) * (1 - inside)
    a = np.clip(r - d + 0.5, 0, 1)
    return over(frame, np.dstack([rgb / 255 * a[..., None], a]))


def burst(k):
    """The cloud breaking into the painted squall's own puffs, which drift apart and shrink."""
    frame = np.zeros((W, W, 4))
    light = [(206, 226, 241), (170, 198, 222), (128, 152, 190), (78, 90, 142)]
    dark = [(176, 200, 222), (138, 164, 196), (100, 120, 164), (62, 72, 122)]
    for key, salt, tones in (("behind", 1, dark), ("front", 2, light)):
        for i, (dx, dy, r, _) in enumerate(SQUALL[key]):
            rr = r * (1 - k ** 1.3 * (0.7 + 0.5 * noise(i, salt, 3)))
            if rr < 1.3:
                continue
            d, push = math.hypot(dx, dy) or 1, 20 * ease(k) * (0.6 + 0.8 * noise(i, salt, 4))
            frame = ball(frame, (66 + dx + dx / d * push) * U, (80 + dy + dy / d * push * 0.8 - 5 * ease(k)) * U, rr * U, tones, INK)
    return frame


def small(frame):
    """Working cell -> 256px uint8 RGBA."""
    a = frame.reshape(CELL, W // CELL, CELL, W // CELL, 4).mean((1, 3))
    al = a[..., 3:4]
    rgb = np.where(al > 0, a[..., :3] / np.maximum(al, 1e-4), 0)
    return (np.clip(np.dstack([rgb, al]), 0, 1) * 255 + 0.5).astype(np.uint8)


def s8(f, phase=0.0):
    return math.sin((f / 8 + phase) * TAU)


idle, attack, hurt, death = [], [], [], []
for f in range(8):
    at, puff = (s8(f, 0.25) * 1.2, s8(f) * 2.2), 0.03 * s8(f, 0.5)
    fr, _ = body_frame(idle0, f, at, 1 + puff, 1 + puff * 1.2)
    idle.append(rain(fr, f, at))
for f in range(8):
    at = ((3, 5, 6, -4, -5, -3, -1, 0)[f], (-1, -2, -3, 1, 2, 1, 0, 0)[f])
    sx = (1.03, 1.07, 1.10, 0.96, 0.93, 0.95, 0.98, 1)[f]
    sy = (1.04, 1.09, 1.13, 0.99, 0.97, 0.98, 0.99, 1)[f]
    fr, m = body_frame(idle0, f, at, sx, sy, mouth=(0, 1, 1, 1.1, 1.15, 1.1, 1, 0)[f])
    fr = rain(fr, f, at)
    blow = (0, 0, 0, 0.72, 1.0, 0.9, 0.5, 0)[f]
    attack.append(gust(fr, m, blow, 0.85 if f == 6 else 1.0) if blow else fr)
for f, (at, sx, sy) in enumerate([((5, 0), 1.1, 0.86), ((8, 0), 1.14, 0.8), ((5, 0), 1.07, 0.9), ((2, 0), 1.02, 0.97)]):
    fr, _ = body_frame(hurt0, f * 2, at, sx, sy, wave=0.6)
    fr = rain(fr, f * 2, at)
    hurt.append(flash(fr, 0.55) if f == 0 else fr)
for f in range(2):
    fr, _ = body_frame(hurt0, f, (5 - f, 0), 1.1 - 0.05 * f, 0.86 - 0.06 * f, wave=0.4)
    death.append(flash(rain(fr, f, (5 - f, 0)), 0.15 + 0.3 * f))
death += [burst((f - 1) / 6) for f in range(2, 8)]

sheet = np.zeros((CELL * 4, CELL * 8, 4), np.uint8)
for r, (name, frames) in enumerate([("idle", idle), ("attack", attack), ("hurt", hurt), ("death", death)]):
    for c, frame in enumerate(frames):
        im = small(frame)
        sheet[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL] = im
        a = im[..., 3] > 20
        if a[0].any() or a[-1].any() or a[:, 0].any() or a[:, -1].any():
            print(f"WARNING {name} {c} touches the edge of its cell and will look cut off")
Image.fromarray(sheet, "RGBA").save(OUT, optimize=True)
prev = Image.new("RGBA", (sheet.shape[1], sheet.shape[0]), (126, 134, 150, 255))
prev.alpha_composite(Image.fromarray(sheet, "RGBA"))
prev.save(OUT.replace(".png", "_preview.png"))
print("done", OUT)
