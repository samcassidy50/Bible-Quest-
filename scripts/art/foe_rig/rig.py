"""
The rig: a foe is a set of flat parts (ellipses, tapered capsules, polygons) drawn in rest-pose
coordinates inside one 128px cell, facing LEFT, standing on the ground line. A pose rotates,
moves and squashes parts about their pivots; children follow their parent. Rendering produces a
label map (which part owns each pixel), so the same pose can be coloured as a grey-box preview,
used as a guide for the AI finisher, or textured with finished art (the parts finisher).

Needs numpy and Pillow (ComfyUI's bundled Python has both).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Optional

import numpy as np

CELL = 128
GY = 120  # ground line: feet meet it, eight pixels above the cell bottom (FoeSprite PAINTED)
GX = 64


@dataclass
class Part:
    name: str
    shape: str  # 'ellipse' | 'capsule' | 'poly'
    geom: tuple  # ellipse (cx, cy, rx, ry); capsule (x1, y1, x2, y2, r1, r2); poly ((x, y), ...)
    role: str  # palette role: body, belly, dark, accent, eye, pupil, horn...
    pivot: tuple[float, float]
    parent: Optional[str] = None
    z: float = 0.0
    shade: bool = True  # light top, dark bottom


@dataclass
class Pose:
    """Per-part (angle degrees, dx, dy, sx, sy); plus a root transform about the feet."""

    parts: dict[str, tuple[float, float, float, float, float]] = field(default_factory=dict)
    root: tuple[float, float, float, float, float] = (0.0, 0.0, 0.0, 1.0, 1.0)
    root_pivot: tuple[float, float] = (GX, GY)
    effects: list[tuple] = field(default_factory=list)  # applied after colouring/finishing

    def set(self, name: str, a: float = 0, dx: float = 0, dy: float = 0, sx: float = 1, sy: float = 1):
        self.parts[name] = (a, dx, dy, sx, sy)
        return self

    def add(self, name: str, a: float = 0, dx: float = 0, dy: float = 0):
        o = self.parts.get(name, (0, 0, 0, 1, 1))
        self.parts[name] = (o[0] + a, o[1] + dx, o[2] + dy, o[3], o[4])
        return self


def _local(pivot, a, dx, dy, sx, sy) -> np.ndarray:
    """translate(pivot + d) . rotate(a) . scale(sx, sy) . translate(-pivot) as a 3x3 matrix."""
    px, py = pivot
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    t1 = np.array([[1, 0, -px], [0, 1, -py], [0, 0, 1]], float)
    sc = np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1]], float)
    r = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)
    t2 = np.array([[1, 0, px + dx], [0, 1, py + dy], [0, 0, 1]], float)
    return t2 @ r @ sc @ t1


class Rig:
    def __init__(self, parts: list[Part]):
        self.parts = sorted(parts, key=lambda p: p.z)
        self.by_name = {p.name: p for p in parts}
        self.index = {p.name: i + 1 for i, p in enumerate(self.parts)}  # label 0 = empty

    def transforms(self, pose: Pose) -> dict[str, np.ndarray]:
        out: dict[str, np.ndarray] = {}
        root = _local(pose.root_pivot, *pose.root)

        def get(name: str) -> np.ndarray:
            if name in out:
                return out[name]
            p = self.by_name[name]
            base = get(p.parent) if p.parent else root
            out[name] = base @ _local(p.pivot, *pose.parts.get(name, (0, 0, 0, 1, 1)))
            return out[name]

        for p in self.parts:
            get(p.name)
        return out

    @staticmethod
    def shape_mask(p: Part, X: np.ndarray, Y: np.ndarray) -> np.ndarray:
        if p.shape == 'ellipse':
            cx, cy, rx, ry = p.geom
            return ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 <= 1.0
        if p.shape == 'capsule':
            x1, y1, x2, y2, r1, r2 = p.geom
            vx, vy = x2 - x1, y2 - y1
            L2 = vx * vx + vy * vy or 1e-6
            t = np.clip(((X - x1) * vx + (Y - y1) * vy) / L2, 0, 1)
            d = np.hypot(X - (x1 + t * vx), Y - (y1 + t * vy))
            return d <= r1 + (r2 - r1) * t
        if p.shape == 'poly':
            pts = p.geom
            inside = np.zeros(X.shape, bool)
            j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]
                xj, yj = pts[j]
                cond = ((yi > Y) != (yj > Y)) & (X < (xj - xi) * (Y - yi) / ((yj - yi) or 1e-9) + xi)
                inside ^= cond
                j = i
            return inside
        raise ValueError(p.shape)

    def render(self, pose: Pose, k: int = 1):
        """Label map (H, W) of part indices and rest coordinates (RX, RY) per pixel, at k x 128."""
        n = CELL * k
        ys, xs = np.mgrid[0:n, 0:n]
        X = (xs + 0.5) / k
        Y = (ys + 0.5) / k
        label = np.zeros((n, n), np.int32)
        RX = np.zeros((n, n), float)
        RY = np.zeros((n, n), float)
        for p, m in self.transforms(pose).items():
            part = self.by_name[p]
            inv = np.linalg.inv(m)
            lx = inv[0, 0] * X + inv[0, 1] * Y + inv[0, 2]
            ly = inv[1, 0] * X + inv[1, 1] * Y + inv[1, 2]
            mask = self.shape_mask(part, lx, ly)
            idx = self.index[p]
            label[mask] = idx
            RX[mask] = lx[mask]
            RY[mask] = ly[mask]
        return label, RX, RY

    def rest_masks(self) -> dict[str, np.ndarray]:
        """Each part's full (unoccluded) shape at rest, at native resolution."""
        ys, xs = np.mgrid[0:CELL, 0:CELL]
        X, Y = xs + 0.5, ys + 0.5
        return {p.name: self.shape_mask(p, X, Y) for p in self.parts}


# ---------------------------------------------------------------- colour

def hexrgb(s: str) -> tuple[int, int, int]:
    s = s.lstrip('#')
    return tuple(int(s[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def mix(a, b, f):
    return tuple(int(round(a[i] + (b[i] - a[i]) * f)) for i in range(3))


def colourize(rig: Rig, label: np.ndarray, RY: np.ndarray, palette: dict[str, str], outline: bool = True) -> np.ndarray:
    """Flat shaded colours per part (light top third, dark bottom third) plus a dark outline."""
    h, w = label.shape
    img = np.zeros((h, w, 4), np.uint8)
    for p in rig.parts:
        idx = rig.index[p.name]
        m = label == idx
        if not m.any():
            continue
        base = hexrgb(palette.get(p.role, palette['body']))
        light, dark = mix(base, (255, 250, 230), 0.22), mix(base, (20, 16, 30), 0.3)
        img[m] = (*base, 255)
        if p.shade:
            ys = RY[m]
            y0, y1 = ys.min(), ys.max()
            span = max(1e-6, y1 - y0)
            f = (ys - y0) / span
            cols = np.where(f[:, None] < 0.3, light, np.where(f[:, None] > 0.72, dark, base))
            img[m, :3] = cols
    if outline:
        ol = hexrgb(palette.get('outline', '#1a1424'))
        a = img[..., 3] > 0
        edge = np.zeros_like(a)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sh = np.roll(np.roll(a, dy, 0), dx, 1)
            edge |= a & ~sh
        # internal boundaries between parts: darken the part in front's edge slightly
        img[edge] = (*ol, 255)
    return img


def add_outline(img: np.ndarray, colour: tuple[int, int, int]) -> np.ndarray:
    """1px outline on the inside edge of the silhouette."""
    a = img[..., 3] > 0
    edge = np.zeros_like(a)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        edge |= a & ~np.roll(np.roll(a, dy, 0), dx, 1)
    out = img.copy()
    out[edge] = (*colour, 255)
    return out


# ---------------------------------------------------------------- effects (after colouring/finishing)

def apply_effects(img: np.ndarray, effects: list[tuple], seed: int = 0) -> np.ndarray:
    out = img.copy()
    rng = np.random.default_rng(seed)
    for e in effects:
        kind = e[0]
        a = out[..., 3] > 0
        if kind == 'flash':  # ('flash', amount 0..1)
            out[a, :3] = (out[a, :3] * (1 - e[1]) + 255 * e[1]).astype(np.uint8)
        elif kind == 'tint':  # ('tint', '#rrggbb', amount)
            c = np.array(hexrgb(e[1]), float)
            out[a, :3] = (out[a, :3] * (1 - e[2]) + c * e[2]).astype(np.uint8)
        elif kind == 'dissolve':  # ('dissolve', fraction removed, salt)
            noise = np.random.default_rng(1000 + e[2] if len(e) > 2 else 1000).random(out.shape[:2])
            out[(noise < e[1]) & a] = 0
        elif kind == 'fade':
            out[..., 3] = (out[..., 3] * (1 - e[1])).astype(np.uint8)
        elif kind == 'specks':  # ('specks', [(x, y, '#hex'), ...])
            for x, y, c in e[1]:
                xi, yi = int(round(x)), int(round(y))
                if 0 <= xi < out.shape[1] and 0 <= yi < out.shape[0]:
                    out[yi, xi] = (*hexrgb(c), 255)
    return out


def dust(cx: float, cy: float, t: float, n: int, colour: str, spread: float = 26, seed: int = 3):
    """Particles flying out from (cx, cy), t from 0 to 1."""
    rng = np.random.default_rng(seed)
    pts = []
    for _ in range(n):
        ang = rng.uniform(math.pi * 1.05, math.pi * 1.95)
        sp = rng.uniform(0.4, 1.0) * spread
        x = cx + math.cos(ang) * sp * t
        y = cy + math.sin(ang) * sp * t + 30 * t * t * rng.uniform(0.3, 1)
        if rng.random() > t * 0.9:
            pts.append((x, min(y, GY), colour))
    return pts
