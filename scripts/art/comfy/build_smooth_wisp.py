"""Build a smooth wisp sheet from frames redrawn off wisp_guide.py's guide.

    python build_smooth_wisp.py <frames dir> <out.png> [attack frames] [death frames]

Every idle frame is idle-0 swayed in code (hair and tail wave, face stays still), because Qwen
changes the tail from frame to frame. When all of idle-0..7 exist, those are swayed instead. Attack frames are used as redrawn. Hurt and death use
hurt-<i>.png / death-<i>.png when every frame of the row exists; until then they are DRAFTS made in
code from hurt-0 (or idle-0): a white flash and shake, then a drift apart into nothing.
320px cells: 4 sheet pixels per painted one, over the guide's 80x80 window, feet at (160, 288).

An attack frame may be wider than it is tall: the extra is on its left, and every cell grows to fit.

When <frames dir>/still-base.json exists ({"y": 790}), the wisp stands on something (a splash):
the body above that working y sways instead of a tail, and the splash below it ripples (waves run
along it) while its bottom edge stays on the ground.
With "drops": true, each loose piece apart from the body also floats round on its own.

When <frames dir>/flames.json exists, each attack pose it lists is repeated with its flames waving:
{"attack": [{"frame": 0, "phases": 3, "flames": [[root x, root y, tip x, tip y, half width]]}]}.

When <frames dir>/throw-body.png exists (the last attack frame with its orb and light removed), three
more attack frames are added: the orb has flown on ahead, trailing a longer streak; it bursts where it
lands; the burst fades to a ring of sparks. The cell
then grows by 80px on the left and top to make room: 400px, feet at (240, 368).
Needs numpy and scipy (ComfyUI's embedded Python). Also writes <frames dir>/sheet-preview.png."""
import json
import math
import os
import sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC, OUT = sys.argv[1:3]
ATTACK = int(sys.argv[3]) if len(sys.argv) > 3 else 8
DEATH = int(sys.argv[4]) if len(sys.argv) > 4 else 6
POOL = ThreadPoolExecutor(6)
W, CELL, COLS, TAU = 1024, 320, 8, math.tau
THROW = f"{SRC}/throw-body.png"
BASE, DROPS = None, False
if os.path.exists(f"{SRC}/still-base.json"):
    with open(f"{SRC}/still-base.json", encoding="utf-8") as fh:
        still = json.load(fh)
        BASE, DROPS = still["y"], still.get("drops", False)


def extra(path):
    """How much wider than tall a frame is, in working px."""
    with Image.open(path) as im:
        return max(0, round(im.width * W / im.height) - W)


# working px added left and top: room for the thrown orb, or for attack frames drawn wider to the left
PAD = 256 if os.path.exists(THROW) else max(
    [extra(p) for p in (f"{SRC}/attack-{i}.png" for i in range(ATTACK)) if os.path.exists(p)], default=0)
CELL += PAD * CELL // W
# In the last attack frame: the orb's centre and radius; then how far it flies on and its tail's length.
ORB_X, ORB_Y, ORB_R, FLIGHT, TAIL = 218, 535, 82, 365, 400
YY, XX = np.mgrid[0:W, 0:W].astype(float)


def cut(path):
    """Frame on grey -> premultiplied float RGBA (0..1). Clears the background, and grey pockets
    enclosed by smoke."""
    im = Image.open(path).convert("RGB")
    a = np.asarray(im.resize((round(im.width * W / im.height), W), Image.LANCZOS)).astype(float)
    m = np.stack([ndi.median_filter(a[..., i], 5) for i in range(3)], -1)
    bg = np.median(np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3)]), 0)
    dist = np.sqrt(((m - bg) ** 2).sum(2))
    alpha = np.clip((dist - 14) / 32, 0, 1)
    lab, n = ndi.label(alpha < 1)
    ids = np.arange(1, n + 1)
    pocket = (ndi.sum(dist < 14, lab, ids) > 60)          # really background, not a grey-ish stroke
    alpha = np.where(np.isin(lab, ids[pocket]), alpha, 1.0)
    # drop specks of paper texture
    lab, n = ndi.label(alpha > 0.1)
    ids = np.arange(1, n + 1)
    alpha = alpha * np.isin(lab, ids[ndi.sum(alpha, lab, ids) > 80])
    rgb = np.clip(a - (1 - alpha[..., None]) * bg, 0, 255 * alpha[..., None]) / 255
    return np.dstack([rgb, alpha])


def warp(im, dx, dy):
    return np.dstack([ndi.map_coordinates(im[..., i], [YY - dy, XX - dx], order=1) for i in range(4)])


def sway(im, t):
    """One moment (t in 0..1) of the idle loop."""
    hair = np.clip((390 - YY) / 290, 0, 1) ** 1.3
    tail = np.clip((YY - 620) / 290, 0, 1) ** 1.3
    dx = 24 * hair * np.sin(TAU * (t + YY / 520)) + 28 * tail * np.sin(TAU * (t - YY / 560))
    arms = np.clip((np.abs(XX - 510) - 130) / 160, 0, 1) * np.clip(1 - np.abs(YY - 520) / 220, 0, 1)
    dy = 9 * math.sin(TAU * t) + 9 * arms * math.sin(TAU * (t - 0.2))
    if BASE:                                             # it stands on something that stays put
        above = np.clip((BASE - YY) / 120, 0, 1)
        middle = np.clip(1 - np.abs(YY - (BASE - 210)) / 240, 0, 1)
        dx = (24 * hair * np.sin(TAU * (t + YY / 520)) + 16 * middle * np.sin(TAU * (t - YY / 560))) * above
        dy = dy * above
        bottom = np.nonzero((im[..., 3] > 0.5).any(1))[0].max()
        splash = np.clip((YY - (BASE - 90)) / 90, 0, 1) * np.clip((bottom - 12 - YY) / 80, 0, 1)
        dy = dy + 26 * splash * np.sin(TAU * (t + XX / 210))
        dx = dx + 10 * splash * np.sin(TAU * (t - XX / 260))
    return warp(im, dx, dy)


def float_drops(im, t):
    """sway(), with every loose piece (all but the biggest) taken off and circling in its own time."""
    lab, n = ndi.label(im[..., 3] > 0.04)
    ids = np.arange(1, n + 1)
    drops = ids[ids != ids[np.argmax(ndi.sum(im[..., 3], lab, ids))]]
    out = sway(im * ~np.isin(lab, drops)[..., None], t)
    for k, i in enumerate(drops):
        phase = TAU * (t + k * 0.37)
        layer = ndi.shift(im * (lab == i)[..., None], (24 * math.sin(phase), 10 * math.cos(phase), 0), order=1)
        out = layer + out * (1 - layer[..., 3:])
    return out


def ripple(im, t, flames):
    """One moment (t in 0..1) of flames flickering in a still pose. Each flame is
    [root x, root y, tip x, tip y, half width]: it waves more toward its tip, and nothing behind its
    root (the face, the hands) moves."""
    dx = dy = 0
    for x0, y0, x1, y1, half in flames:
        length = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / length, (y1 - y0) / length
        u = ((XX - x0) * ux + (YY - y0) * uy) / length
        across = np.abs((YY - y0) * ux - (XX - x0) * uy)
        w = np.clip(u, 0, 1) ** 1.3 * np.clip((half - across) / 60 + 1, 0, 1)
        wave = 26 * w * np.sin(TAU * (t - 1.3 * u))
        dx, dy = dx - uy * wave, dy + ux * wave
    return warp(im, dx, dy)


def flash(im, k):
    out = im.copy()
    out[..., :3] = im[..., :3] * (1 - k) + im[..., 3:] * k
    return out


def drift(im, t):
    """Smoke coming apart: soft holes open and the pieces rise and spread."""
    rng = np.random.default_rng(5)
    n = ndi.gaussian_filter(rng.random((W, W)), 26)
    n = (n - n.min()) / (n.max() - n.min())
    keep = np.clip((n - (0.12 + 0.75 * t)) / 0.08, 0, 1)
    f = 1 + 0.25 * t
    big = np.dstack([ndi.map_coordinates(im[..., i] * keep, [(YY - 520 + 70 * t) / f + 520, (XX - 510) / f + 510], order=1) for i in range(4)])
    return big * (1 - 0.5 * t)


def fly(body, last):
    """The empty-handed body, with the orb from `last` flown on to the left, trailing a tapering
    violet and white streak."""
    out = np.pad(body, ((PAD, 0), (PAD, 0), (0, 0)))
    y, x = np.mgrid[0:W + PAD, 0:W + PAD].astype(float)
    ox, oy = ORB_X - FLIGHT + PAD, ORB_Y + PAD
    u = np.clip((x - ox) / TAIL, 0, 1)
    side = np.where(y < oy, 0.0, 2.1)                       # the two edges flicker differently
    jag = 1 + 0.22 * u ** 0.5 * np.sin(u * 31 + side) + 0.12 * u * np.sin(u * 67 + 2 * side)
    half = ORB_R * 0.94 * (1 - u) ** 0.75 * jag
    d = np.abs(y - oy - 10 * u * np.sin(u * 9))
    behind = (x > ox) & (u < 1)
    tail = np.zeros(out.shape)
    for width, colour in [(1.0, (106, 40, 226)), (0.74, (166, 112, 246)), (0.46, (250, 246, 255))]:
        a = np.clip((half * width - d) / 3 + 0.5, 0, 1) * behind * (half * width > 1)
        a = (a * np.clip((1 - u) / 0.25, 0, 1))[..., None]
        tail = np.dstack([np.broadcast_to(np.array(colour) / 255, a.shape[:2] + (3,)) * a, a]) + tail * (1 - a)
    disc = np.clip(ORB_R + 1 - np.hypot(XX - ORB_X, YY - ORB_Y), 0, 1)[..., None]
    orb = np.pad(last * disc, ((PAD, 0), (PAD, 0), (0, 0)))
    orb = np.roll(orb, -FLIGHT, 1)
    for layer in (tail, orb):
        out = layer + out * (1 - layer[..., 3:])
    return out


def burst(body, stage):
    """The orb exploding where it landed: 0 = a spiky flash, 1 = a thinning ring and flying sparks."""
    out = np.pad(body, ((PAD, 0), (PAD, 0), (0, 0)))
    y, x = np.mgrid[0:W + PAD, 0:W + PAD].astype(float)
    cx, cy = 168, ORB_Y + PAD                               # a little in front of where the orb hit
    d, ang = np.hypot(x - cx, y - cy), np.arctan2(y - cy, x - cx)

    def add(a, colour):
        nonlocal out
        a = np.clip(a, 0, 1)[..., None]
        out = np.dstack([np.broadcast_to(np.array(colour) / 255, a.shape[:2] + (3,)) * a, a]) + out * (1 - a)

    spikes = (1 - np.abs(np.sin(ang * 6 + 0.6))) * (0.72 + 0.28 * np.sin(ang * 5 + 1))   # sharp, uneven points
    if stage == 0:
        for size, colour in [(158, (78, 26, 180)), (144, (122, 58, 236)), (112, (186, 140, 250)), (80, (252, 248, 255))]:
            add((size * (0.5 + 0.5 * spikes) - d) / 3 + 0.5, colour)
    else:
        wob = 6 * np.sin(ang * 7)
        gap = np.clip(1.4 * np.sin(ang * 4 + 0.5) + 0.9, 0, 1)            # the ring is breaking up
        add(((15 * gap) - np.abs(d - 112 - wob)) / 3 * 0.75, (106, 40, 226))
        add(((7 * gap) - np.abs(d - 112 - wob)) / 3 * 0.8, (206, 176, 252))
        for k in range(9):
            a, far, size = k * TAU / 9 + 0.35, 78 + 62 * ((k * 5) % 9) / 9, 7 + 6 * (k % 3)
            dist = np.hypot(x - cx - far * math.cos(a), y - cy - far * math.sin(a))
            add((size - dist) / 3 + 0.5, (122, 58, 236))
            add((size * 0.5 - dist) / 3 + 0.5, (246, 238, 255))
    return out


def cell(im):
    # line every frame up by its bottom right corner
    im = np.pad(im, ((W + PAD - im.shape[0], 0), (W + PAD - im.shape[1], 0), (0, 0)))
    pm = Image.fromarray((np.clip(im, 0, 1) * 255).round().astype(np.uint8), "RGBA").resize((CELL, CELL), Image.BOX)
    a = np.asarray(pm).astype(float)
    a[..., :3] = np.where(a[..., 3:] > 0, np.clip(a[..., :3] * 255 / np.maximum(a[..., 3:], 1), 0, 255), 0)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def row(name, n):
    paths = [f"{SRC}/{name}-{i}.png" for i in range(n)]
    return list(POOL.map(cut, paths)) if all(map(os.path.exists, paths)) else None


idle0 = cut(f"{SRC}/idle-0.png")
hurt0 = cut(f"{SRC}/hurt-0.png") if os.path.exists(f"{SRC}/hurt-0.png") else idle0
drawn = row("idle", 8) or [idle0] * 8                 # idle-0..7 when something flickers between them
idle = list(POOL.map(lambda i: (float_drops if DROPS else sway)(drawn[i], i / 8), range(8)))
attack = row("attack", ATTACK)
if attack is None:
    sys.exit("missing attack frames")
if os.path.exists(f"{SRC}/flames.json"):          # still poses whose flames keep moving
    with open(f"{SRC}/flames.json", encoding="utf-8") as fh:
        poses = json.load(fh)["attack"]
    attack = [ripple(attack[p["frame"]], i / p["phases"], p["flames"]) if "flames" in p else attack[p["frame"]]
              for p in poses for i in range(p["phases"])]
if os.path.exists(THROW):
    empty = cut(THROW)
    attack += [fly(empty, attack[-1]), burst(empty, 0), burst(empty, 1)]
hurt, death = row("hurt", 4), row("death", DEATH)
if hurt is None:
    print("hurt: DRAFT made from hurt-0")
    hurt = [warp(flash(hurt0, k), dx, 0) for k, dx in [(0.75, 40), (0.35, 28), (0, 14), (0, 4)]]
if death is None:
    print("death: DRAFT made from hurt-0")
    death = [flash(hurt0, 0.5), hurt0] + [drift(hurt0, (i + 1) / (DEATH - 2)) for i in range(DEATH - 2)]

sheet = Image.new("RGBA", (CELL * COLS, CELL * 4))
for r, frames in enumerate([idle, attack, hurt, death]):
    for c, f in enumerate(frames):
        im = cell(f)
        box = im.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
        if box and (box[0] < 1 or box[1] < 1 or box[2] > CELL - 1 or box[3] > CELL - 1):
            print("touches the edge:", ["idle", "attack", "hurt", "death"][r], c, box)
        sheet.paste(im, (c * CELL, r * CELL))
sheet.save(OUT, optimize=True)
prev = Image.new("RGBA", sheet.size, (96, 104, 120, 255))
prev.alpha_composite(sheet)
prev.convert("RGB").save(f"{SRC}/sheet-preview.png")
print("done", OUT, sheet.size)
