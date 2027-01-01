"""Pose Creeping Dark: one smooth drawing (Qwen's rest frame) bent in code, so every frame is the same creature.

`cut(path)` lifts the drawing off its grey background; `pose(img, bend, sx, sy, sway)` bends it along its
height like a breaking wave (degrees at the top: + forward/left, - back). Its foot stays on the ground.
Needs Pillow, numpy and scipy (ComfyUI's python)."""
import numpy as np
from PIL import Image
from scipy import ndimage

W, H = 1500, 1300  # canvas, in the drawing's own pixels
FOOT = (800, 1200)  # where the middle of its base stands on that canvas
BASE = (560, 918)  # the same point on the drawing
TALL = 850.0


def cut(path):
    rgb = np.asarray(Image.open(path).convert("RGB")).astype(float)
    bg = np.median(np.concatenate([rgb[:12].reshape(-1, 3), rgb[-12:].reshape(-1, 3)]), axis=0)
    far = np.abs(rgb - bg).max(axis=2)
    lab, _ = ndimage.label(far < 40)
    rim = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    solid = ~np.isin(lab, rim[rim > 0])
    parts, n = ndimage.label(solid)
    solid = parts == 1 + np.argmax(ndimage.sum(solid, parts, range(1, n + 1)))
    alpha = ndimage.gaussian_filter(ndimage.binary_erosion(solid, iterations=2).astype(float), 0.9)
    # Colour under the soft edge comes from inside the outline, so no grey fringe is left.
    idx = ndimage.distance_transform_edt(~ndimage.binary_erosion(solid, iterations=4), return_distances=False, return_indices=True)
    return np.dstack([rgb[idx[0], idx[1]], alpha * 255])


def pose(img, bend=0.0, sx=1.0, sy=1.0, sway=0.0, phase=0.0):
    y, x = np.mgrid[0:H, 0:W].astype(float)
    dx, up = x - FOOT[0], FOOT[1] - y
    if abs(bend) > 0.01:
        r0 = TALL * sy / np.radians(bend)  # the wave's spine as an arc, its centre to the left (+) or right (-)
        ax, ay = dx + r0, up
        r = np.hypot(ax, ay) * np.sign(r0)
        th = np.arctan2(ay * np.sign(r0), ax * np.sign(r0))
        bx, h = r - r0, th * r0
        under = up < 0
        bx, h = np.where(under, dx, bx), np.where(under, up, h)
    else:
        bx, h = dx, up
    h = h / sy
    ripple = sway * np.clip(h / TALL, 0, 1.2) ** 1.5 * np.sin(phase - h / 170)
    u, v = bx / sx - ripple + BASE[0], BASE[1] - h
    pre = img.copy()
    pre[..., :3] *= img[..., 3:] / 255
    o = np.dstack([ndimage.map_coordinates(pre[..., k], [v, u], order=1, cval=0) for k in range(4)])
    a = np.maximum(o[..., 3:], 1e-3) / 255
    return Image.fromarray(np.dstack([np.clip(o[..., :3] / a, 0, 255), o[..., 3:]]).astype("uint8"), "RGBA")
