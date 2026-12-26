"""
Shared engine for the story-card painters: a scene is described once with shapes in native card
pixels and can be rendered at any scale, so the same drawing can become pixel art (scale 1, hard
edges, dithered ramps) or smooth art (scale 8, for the ink and stained-glass style samples).
Needs Pillow and numpy.
"""

from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BAYER = (
    np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=float) + 0.5
) / 16


def rgb(s: str) -> np.ndarray:
    s = s.lstrip('#')
    return np.array([int(s[i : i + 2], 16) for i in (0, 2, 4)], dtype=float)


def ramp(s: str) -> np.ndarray:
    """'112233 445566 …' (dark to light) → colours."""
    return np.array([rgb(c) for c in s.split()])


def spline(pts, closed=True, n=10):
    """Catmull-Rom curve through the points."""
    p = [np.array(q, dtype=float) for q in pts]
    m = len(p)
    out = []
    for i in range(m if closed else m - 1):
        at = (lambda j: p[j % m]) if closed else (lambda j: p[min(max(j, 0), m - 1)])
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(n):
            t = k / n
            out.append(
                tuple(
                    0.5
                    * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3)
                )
            )
    if not closed:
        out.append(tuple(p[-1]))
    return out


def noise(x: np.ndarray, y: np.ndarray, cell: float, seed: int, octaves: int = 4) -> np.ndarray:
    """Fractal value noise in about [0, 1] at native coordinates."""
    total, amp, norm = np.zeros_like(x), 1.0, 0.0
    for o in range(octaves):
        r = np.random.default_rng(seed * 31 + o)
        g = r.random((257, 257))
        u, v = x / cell + 64, y / cell + 64
        iu, iv = np.floor(u).astype(int), np.floor(v).astype(int)
        fu, fv = u - iu, v - iv
        fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
        G = lambda a, b: g[b % 256, a % 256]
        total += amp * (
            (G(iu, iv) * (1 - fu) + G(iu + 1, iv) * fu) * (1 - fv)
            + (G(iu, iv + 1) * (1 - fu) + G(iu + 1, iv + 1) * fu) * fv
        )
        norm += amp
        amp *= 0.5
        cell /= 2
    return total / norm


def dilate(m: np.ndarray, r: int = 1, diag: bool = False) -> np.ndarray:
    for _ in range(r):
        p = np.pad(m, 1)
        m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        if diag:
            m = m | p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2]
    return m


class Scene:
    """Painted back to front. Keeps colour, tone and region maps for the other styles."""

    def __init__(self, w: int, h: int, k: int = 1, light=(0.6, -0.8)):
        self.w, self.h, self.k, self.light = w, h, k, light
        W, H = w * k, h * k
        self.col = np.zeros((H, W, 3))
        self.tone = np.zeros((H, W))
        self.region = np.zeros((H, W), dtype=int)
        self.detail = np.zeros((H, W), dtype=bool)
        self.n = 0
        yy, xx = np.mgrid[0:H, 0:W]
        self.x, self.y = (xx + 0.5) / k, (yy + 0.5) / k
        self.bay = BAYER[yy % 4, xx % 4]

    # ── masks ──
    def _raster(self, fn) -> np.ndarray:
        ss = 4 if self.k < 4 else 1
        f = self.k * ss
        im = Image.new('L', (self.w * f, self.h * f), 0)
        fn(ImageDraw.Draw(im), f)
        if ss > 1:
            im = im.resize((self.w * self.k, self.h * self.k), Image.BOX)
        return np.asarray(im) > 127

    def poly(self, pts):
        return self._raster(lambda d, f: d.polygon([(x * f, y * f) for x, y in pts], fill=255))

    def smooth(self, pts):
        return self.poly(spline(pts))

    def oval(self, cx, cy, rx, ry=None):
        ry = rx if ry is None else ry
        return ((self.x - cx) / rx) ** 2 + ((self.y - cy) / ry) ** 2 <= 1

    def stroke(self, pts, width, curve=True, taper=None):
        """A line `width` native pixels wide; `taper` is the width at its end."""
        q = spline(pts, closed=False) if curve and len(pts) > 2 else list(pts)
        if len(q) == 2:
            a, b = q
            q = [(a[0] + (b[0] - a[0]) * i / 8, a[1] + (b[1] - a[1]) * i / 8) for i in range(9)]

        def fn(d, f):
            for i in range(len(q) - 1):
                wd = width if taper is None else width + (taper - width) * i / (len(q) - 1)
                (x1, y1), (x2, y2) = q[i], q[i + 1]
                d.line([(x1 * f, y1 * f), (x2 * f, y2 * f)], fill=255, width=max(1, round(wd * f)))
                r = wd * f / 2
                d.ellipse([x2 * f - r, y2 * f - r, x2 * f + r, y2 * f + r], fill=255)

        return self._raster(fn)

    # ── paint ──
    def pick(self, r: np.ndarray, t: np.ndarray, dith: float) -> np.ndarray:
        v = np.clip(t, 0, 1) * (len(r) - 1)
        if self.k > 1:
            i = np.minimum(np.floor(v).astype(int), len(r) - 2)
            f = (v - i)[..., None]
            return r[i] * (1 - f) + r[i + 1] * f
        i = np.floor(v + 0.5 + (self.bay - 0.5) * dith).astype(int)
        return r[np.clip(i, 0, len(r) - 1)]

    def fill(self, mask, r, t, dith=0.9, new=True):
        """Colours a mask from a ramp by a tone map."""
        t = np.broadcast_to(t, mask.shape)
        self.col[mask] = self.pick(r, t, dith)[mask]
        lum = (r @ np.array([0.3, 0.59, 0.11])) / 255
        v = np.clip(t, 0, 1) * (len(r) - 1)
        self.tone[mask] = np.interp(v, range(len(r)), lum)[mask]
        self.detail[mask] = False
        if new:
            self.n += 1
            self.region[mask] = self.n
        return mask

    def solid(self, mask, r, *, base=0.5, gain=0.5, soft=4.0, dith=0.5, tex=0.0, cell=6, seed=1,
              line='auto', extra=None, new=True):
        """A lit, rounded form: normals come from the blurred mask, light from the upper right."""
        W, H = self.w * self.k, self.h * self.k
        h = np.asarray(
            Image.fromarray((mask * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(soft * self.k)),
            dtype=float,
        ) / 255
        p = np.pad(h, 1, mode='edge')
        gx, gy = (p[1:-1, 2:] - p[1:-1, :-2]) / 2, (p[2:, 1:-1] - p[:-2, 1:-1]) / 2
        lit = -(gx * self.light[0] + gy * self.light[1]) * soft * self.k * 2.5
        t = base + gain * lit
        if tex:
            t = t + tex * (noise(self.x, self.y, cell, seed) - 0.5)
        if extra is not None:
            t = t + extra
        if line is not None:
            self.outline(mask, r[0] * 0.55 if isinstance(line, str) and line == 'auto' else rgb(line))
        return self.fill(mask, r, t, dith, new)

    def outline(self, mask, c):
        ring = dilate(mask, max(1, self.k)) & ~mask if self.k == 1 else np.zeros_like(mask)
        self.col[ring] = c

    def ink(self, mask, c, clip=None):
        """Flat detail (plank lines, eyes): drawn as line work in every style."""
        if clip is not None:
            mask = mask & clip
        self.col[mask] = rgb(c) if isinstance(c, str) else c
        self.detail |= mask

    def glow(self, amount: np.ndarray, c: str):
        """Adds light: `amount` 0…1 towards colour c, in dithered steps at pixel scale."""
        a = np.clip(amount, 0, 1)
        if self.k == 1:
            a = np.clip(np.floor(a * 7 + self.bay) / 7, 0, 1)
        self.col += (rgb(c) - self.col) * a[..., None]

    def image(self) -> Image.Image:
        return Image.fromarray(np.clip(self.col, 0, 255).astype('uint8'))
