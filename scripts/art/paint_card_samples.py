#!/usr/bin/env python3
"""
Story-card STYLE SAMPLES (nothing here is used by the game yet).

    npm ci   # once: the pixel font comes from @fontsource
    python3 scripts/art/paint_card_samples.py        # everything
    python3 scripts/art/paint_card_samples.py 4 5    # only these numbers

Writes to art/card-samples/: three pixel-art cards in the illuminated frame (plain and gold), the
same Noah scene as a parchment ink drawing and as stained glass, and mock-ups of the collection
and open-card screens. Needs Pillow and numpy.
"""

from __future__ import annotations

import math
import re
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from card_kit import Scene, dilate, noise, ramp, rgb, spline
from card_scenes import GOLD, SCENES, H as SH, W as SW

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'art' / 'card-samples'
BACK = ROOT / 'src' / 'assets' / 'backdrops'
CW, CH = 200, 280  # card, native pixels
WX, WY = 16, 16  # where the scene window sits
Z = 4  # output pixels per native pixel
INK = '#3b2414'
CAP = (17, 206, 36)  # x, y, size of the decorated capital

PAPER = ramp('8a6236 b08a54 cfae76 e2c892 eed9aa f7e8c4')
JEWEL = {
    'ruby': ramp('4a0f1c 8a1c2c c03440 ee7a6a'),
    'sapphire': ramp('101f4c 1f3f8a 3a6cc0 86b4ea'),
    'emerald': ramp('0f3524 1f6a42 3aa060 96dc98'),
}


def font(size: float, weight=700):
    return ImageFont.truetype(
        str(ROOT / f'node_modules/@fontsource/pixelify-sans/files/pixelify-sans-latin-{weight}-normal.woff'), round(size)
    )


def plain(size: float, bold=False):
    return ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"-Bold" if bold else ""}.ttf', round(size))


def box(s: Scene, x0, y0, x1, y1, r=0):
    m = (s.x > x0) & (s.x < x1) & (s.y > y0) & (s.y < y1)
    if r:
        dx = np.maximum(np.maximum(x0 + r - s.x, s.x - (x1 - r)), 0)
        dy = np.maximum(np.maximum(y0 + r - s.y, s.y - (y1 - r)), 0)
        m &= np.hypot(dx, dy) <= r
    return m


def bevel(s: Scene, x0, y0, x1, y1, w, r, rad=0):
    """A raised moulding `w` wide, lit from the upper left."""
    m = box(s, x0, y0, x1, y1, rad) & ~box(s, x0 + w, y0 + w, x1 - w, y1 - w, max(0, rad - w))
    e = np.minimum.reduce([s.x - x0, x1 - s.x, s.y - y0, y1 - s.y]) / w
    side = np.minimum(s.x - x0, s.y - y0) < np.minimum(x1 - s.x, y1 - s.y)
    t = 0.62 - 0.5 * np.abs(e - 0.4) + np.where(side, 0.22, -0.12) + 0.16 * (noise(s.x, s.y, 7, 3) - 0.5)
    s.fill(m, r, t, dith=0.5)


def vine(s: Scene, pts, gold: bool, seed: int):
    """An illuminated vine along the margin: stem, leaves and jewel berries."""
    q = spline(pts, closed=False, n=12)
    s.ink(s.stroke(pts, 1.0), '2f6a3c' if not gold else '1f6a42')
    leaf = ramp('1b4a2c 2f7a44 5cae5c a8dc84')
    names = list(JEWEL)
    for n, i in enumerate(range(6, len(q) - 5, 9)):
        (x0, y0), (x1, y1) = q[i], q[i + 1]
        a = math.atan2(y1 - y0, x1 - x0) + (1.0 if n % 2 else -1.0)
        cx, cy = x0 + math.cos(a) * 3, y0 + math.sin(a) * 3
        if n % 3 == 2:
            s.solid(s.oval(cx, cy, 2.1), JEWEL[names[(n // 3 + seed) % 3]], soft=1.2, base=0.6, dith=0, line='3b2414')
        else:
            dx, dy = math.cos(a) * 2.9, math.sin(a) * 2.9
            s.solid(s.smooth([(cx - dx, cy - dy), (cx - dy * 0.55, cy + dx * 0.55), (cx + dx, cy + dy), (cx + dy * 0.55, cy - dx * 0.55)]), leaf, soft=1.2, base=0.6, dith=0, line=None)


def corner(s: Scene, cx, cy, gold: bool, jewel: str):
    s.solid(box(s, cx - 7, cy - 7, cx + 7, cy + 7), GOLD if gold else ramp('57321e 7a4a2a 9c6638 c79458'), soft=2, base=0.55, dith=0.2, line='3b2414')
    s.solid(s.poly([(cx, cy - 5.5), (cx + 5.5, cy), (cx, cy + 5.5), (cx - 5.5, cy)]), JEWEL[jewel], soft=2, base=0.6, dith=0.2, line='3b2414')
    s.ink(s.oval(cx - 1.4, cy - 1.6, 0.9), 'ffffff')


def star5(s: Scene, cx, cy, r, on: bool):
    pts = [(cx + math.cos(-math.pi / 2 + i * math.pi / 5) * (r if i % 2 == 0 else r * 0.45), cy + math.sin(-math.pi / 2 + i * math.pi / 5) * (r if i % 2 == 0 else r * 0.45)) for i in range(10)]
    s.solid(s.poly(pts), GOLD if on else ramp('a5865a b89a6c c8ac7e'), soft=1.5, base=0.62 if on else 0.4, dith=0, line='6b3d10' if on else '8a6a40')


def frame(scene: Image.Image, gold: bool, stars: int, locked=False) -> Image.Image:
    """The illuminated-manuscript frame at native size, with the scene set into it (RGBA)."""
    s = Scene(CW, CH, 1)
    whole = box(s, 0, 0, CW, CH, 7)
    s.col[:] = rgb('2a170c')
    wood = ramp('3a2015 57321e 7a4a2a 9c6638 c08a50')
    if gold:  # gold leaf margin
        t = 0.60 + 0.3 * (noise(s.x, s.y, 16, 5) - 0.5) + 0.13 * np.sin((s.x + s.y) / 26)
        s.fill(box(s, 1, 1, CW - 1, CH - 1, 6), ramp('a8761e c8962e deb34a edcb6c f8e09a'), t, dith=0.8)
    else:
        edge = np.minimum.reduce([s.x, CW - s.x, s.y, CH - s.y])
        s.fill(box(s, 1, 1, CW - 1, CH - 1, 6), PAPER, 0.74 - 0.3 * np.exp(-edge / 5) + 0.25 * (noise(s.x, s.y, 20, 5) - 0.5), dith=0.7)
    bevel(s, 1, 1, CW - 1, CH - 1, 4, GOLD if gold else wood, 6)
    s.ink(box(s, 5, 5, CW - 5, CH - 5) & ~box(s, 6, 6, CW - 6, CH - 6), '3b2414')
    if not locked:
        for j, xx in enumerate((9.5, CW - 9.5)):
            vine(s, [(xx + (1.7 if (i + j) % 2 else -1.7), 18 + i * 9.3) for i in range(27)], gold, j)
        vine(s, [(18 + i * 9.1, 9.5 + (1.5 if i % 2 else -1.5)) for i in range(19)], gold, 2)
        vine(s, [(18 + i * 9.1, CH - 9.5 + (1.5 if i % 2 else -1.5)) for i in range(19)], gold, 1)
    # Title panel.
    y0 = WY + SH + 6
    t = 0.80 + 0.22 * (noise(s.x, s.y, 18, 8) - 0.5)
    s.fill(box(s, 15, y0 - 4, CW - 15, CH - 15), GOLD if gold else wood, 0.5, dith=0)
    s.fill(box(s, 16, y0 - 3, CW - 16, CH - 16), PAPER, t, dith=0.6)
    # Scene window, in a thin gold line.
    s.fill(box(s, WX - 2, WY - 2, WX + SW + 2, WY + SH + 2), ramp('3b2414 3b2414'), 0, dith=0)
    s.fill(box(s, WX - 1, WY - 1, WX + SW + 1, WY + SH + 1), GOLD, 0.62 - (s.x + s.y) / 1200, dith=0.4)
    s.col[WY : WY + SH, WX : WX + SW] = np.asarray(scene.convert('RGB'), dtype=float)
    if not locked:
        for (cx, cy), j in zip([(10, 10), (CW - 10, 10), (10, CH - 10), (CW - 10, CH - 10)], ['ruby', 'sapphire', 'emerald', 'ruby']):
            corner(s, cx, cy, gold, j)
        capital(s, gold)
        for i in range(3):
            star5(s, 146 + i * 13.5, 253, 6, i < stars)
    im = s.image().convert('RGBA')
    im.putalpha(Image.fromarray((whole * 255).astype('uint8')))
    return im


def capital(s: Scene, gold: bool):
    x0, y0, z = CAP
    s.solid(box(s, x0, y0, x0 + z, y0 + z), GOLD, soft=1.5, base=0.6, dith=0.2, line='3b2414')
    s.fill(box(s, x0 + 2, y0 + 2, x0 + z - 2, y0 + z - 2), JEWEL['ruby'] if gold else JEWEL['sapphire'], 0.34 + (s.x - s.y + y0 - x0) / 160, dith=0.8)
    c = 'e8b73c'
    inner = box(s, x0 + 2, y0 + 2, x0 + z - 2, y0 + z - 2)
    for ox, oy, d in [(x0 + 8, y0 + 8, 1), (x0 + z - 8, y0 + 8, -1), (x0 + 8, y0 + z - 8, 1), (x0 + z - 8, y0 + z - 8, -1)]:
        up = 1 if oy < y0 + z / 2 else -1
        pts = [(ox + d * math.cos(q * 0.8 + 2.4) * (5.2 - q * 0.6), oy + up * math.sin(q * 0.8 + 2.4) * (5.2 - q * 0.6)) for q in range(7)]
        s.ink(s.stroke(pts, 0.9), c, clip=inner)


def wrap(d, text, f, width):
    lines, cur = [], ''
    for w in text.split(' '):
        if cur and d.textlength(f'{cur} {w}', font=f) > width:
            lines.append(cur)
            cur = w
        else:
            cur = f'{cur} {w}'.strip()
    return lines + [cur]


def letter(im: Image.Image, z: float, title: str, ref: str, ink=INK, cap='#fff6c8', capedge='#3b1408'):
    """Title, reference and capital, drawn at output resolution like the game's own text."""
    d = ImageDraw.Draw(im)
    x0, y0, size = CAP
    first = re.sub(r'[^A-Za-z]', '', title)[0].upper()
    d.text(((x0 + size / 2) * z, (y0 + size / 2 + 0.5) * z), first, font=font(34 * z), fill=cap, anchor='mm', stroke_width=round(1.4 * z), stroke_fill=capedge)
    tx = x0 + size + 6
    for fs in (17, 15.5, 14):
        f = font(fs * z)
        lines = wrap(d, title, f, (CW - 19 - tx) * z)
        if len(lines) <= 2:
            break
    top = y0 + size / 2 - (len(lines) - 1) * 9
    for i, ln in enumerate(lines):
        d.text((tx * z, (top + i * 18) * z), ln, font=f, fill=ink, anchor='lm')
    d.text((20 * z, 253.5 * z), ref, font=plain(9.6 * z, True), fill='#7a4a1c', anchor='lm')


def card(scene, title, ref, stars, z=Z, gold=None):
    im = frame(scene, stars == 3 if gold is None else gold, stars)
    im = im.resize((round(CW * z), round(CH * z)), Image.NEAREST if z == int(z) else Image.LANCZOS)
    letter(im, z, title, ref)
    return im


def locked(scene: Image.Image, z=1) -> Image.Image:
    """An unearned card: the scene as a dim silhouette, no words."""
    g = np.asarray(scene.convert('L').filter(ImageFilter.GaussianBlur(1.6)), dtype=float) / 255
    lv = np.digitize(g, [0.28, 0.5, 0.72])
    col = ramp('1c1830 29233f 383050 463c60')[lv]
    fr = np.asarray(frame(Image.fromarray(col.astype('uint8')), False, 0, locked=True).convert('RGBA'), dtype=float).copy()
    m = np.ones(fr.shape[:2], bool)
    m[WY : WY + SH, WX : WX + SW] = False
    grey = fr[..., :3].mean(axis=2, keepdims=True)
    fr[m, :3] = ((grey * 0.62 + fr[..., :3] * 0.38) * np.array([0.52, 0.47, 0.55]))[m]
    im = Image.fromarray(np.clip(fr, 0, 255).astype('uint8'), 'RGBA').resize((CW * z, CH * z), Image.NEAREST)
    d = ImageDraw.Draw(im)
    d.text((CW * z / 2, (WY + SH / 2) * z), '?', font=font(64 * z), fill='#8d81ac', anchor='mm')
    d.text((CW * z / 2, 233 * z), 'Not found yet', font=font(16 * z), fill='#3a3040', anchor='mm')
    return im


# ── Alternative styles ───────────────────────────────────────────────────────


def edges(r: np.ndarray) -> np.ndarray:
    e = np.zeros(r.shape, bool)
    e[:, 1:] |= r[:, 1:] != r[:, :-1]
    e[1:, :] |= r[1:, :] != r[:-1, :]
    return e


def blur(a: np.ndarray, r: float) -> np.ndarray:
    return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)), dtype=float) / 255


def warp(a: np.ndarray, s: Scene, amp: float, seed: int) -> np.ndarray:
    """Shakes the drawing slightly so lines look drawn by hand."""
    hh, ww = a.shape[:2]
    dx = (noise(s.x, s.y, 14, seed) - 0.5) * 2 * amp * s.k
    dy = (noise(s.x, s.y, 14, seed + 1) - 0.5) * 2 * amp * s.k
    yy, xx = np.mgrid[0:hh, 0:ww]
    return a[np.clip(yy + dy, 0, hh - 1).astype(int), np.clip(xx + dx, 0, ww - 1).astype(int)]


def paper(s: Scene, edge=14.0) -> np.ndarray:
    e = np.minimum.reduce([s.x, s.w - s.x, s.y, s.h - s.y])
    t = 0.86 + 0.34 * (noise(s.x, s.y, 40, 5) - 0.5) + 0.10 * (noise(s.x, s.y, 1.2, 6, 2) - 0.5) - 0.42 * np.exp(-e / edge * 2)
    return s.pick(PAPER, t, 0)


def ink_card(key: str, title: str, ref: str, stars: int) -> Image.Image:
    sc = SCENES[key](8)
    big = Scene(CW, CH, 8)
    pap = paper(big)
    col, tone = warp(sc.col, sc, 0.7, 40), warp(sc.tone, sc, 0.7, 40)
    reg, det = warp(sc.region, sc, 0.7, 40), warp(sc.detail, sc, 0.7, 40)
    lines = blur((dilate(edges(reg), 1)).astype(float), 3.2) * 2.3 * (0.75 + 0.7 * noise(sc.x, sc.y, 9, 50))
    lines = np.clip((lines - 0.42) * 5, 0, 1)
    lines = np.maximum(lines, blur(det.astype(float), 1.5) * 0.62)
    # Pen hatching: one set of strokes in half shade, a crossing set in deep shade.
    wob = (noise(sc.x, sc.y, 12, 60) - 0.5) * 2.4
    h1 = np.abs(((sc.x + sc.y + wob) / 2.3) % 1 - 0.5) * 2
    h2 = np.abs(((sc.x - sc.y * 0.9 + wob) / 2.5) % 1 - 0.5) * 2
    tt = blur(tone, 7)
    hatch = np.maximum(np.clip((0.50 - tt) * 2.6, 0, 0.62) > h1, np.clip((0.27 - tt) * 3, 0, 0.5) > h2).astype(float)
    hatch = blur(hatch, 1.2) * 0.62
    window = pap[WY * 8 : (WY + SH) * 8, WX * 8 : (WX + SW) * 8]
    grey = col.mean(axis=2, keepdims=True)
    wash = (col * 0.62 + grey * 0.38) * 0.55 + 255 * 0.45  # faded watercolour, like the map
    out = window * (0.42 + 0.58 * wash / 255) + 6
    a = np.clip(np.maximum(lines, hatch), 0, 1)[..., None]
    out = out * (1 - a) + rgb('3a2413') * a
    big.col = pap
    big.col[WY * 8 : (WY + SH) * 8, WX * 8 : (WX + SW) * 8] = out
    im = big.image().resize((CW * Z, CH * Z), Image.LANCZOS).convert('RGBA')
    d = ImageDraw.Draw(im)
    for m, w in ((6, 6), (9.5, 2)):
        d.rectangle([m * Z, m * Z, (CW - m) * Z, (CH - m) * Z], outline=INK, width=w)
    d.rectangle([WX * Z - 2, WY * Z - 2, (WX + SW) * Z + 2, (WY + SH) * Z + 2], outline=INK, width=5)
    x0, y0, z = CAP
    d.rectangle([x0 * Z, y0 * Z, (x0 + z) * Z, (y0 + z) * Z], outline=INK, width=4)
    for i in range(3, z * 2, 3):
        a_, b_ = max(0, i - z), min(i, z)
        d.line([((x0 + a_) * Z, (y0 + i - a_) * Z), ((x0 + b_) * Z, (y0 + i - b_) * Z)], fill='#8a6236', width=2)
    letter(im, Z, title, ref, cap='#8e2a24', capedge='#f7e8c4')
    stars_flat(d, stars, '#8e2a24')
    return im


def stars_flat(d, stars, c):
    for i in range(3):
        cx, cy = (146 + i * 13.5) * Z, 253 * Z
        p = [(cx + math.cos(-math.pi / 2 + j * math.pi / 5) * (6 if j % 2 == 0 else 2.7) * Z, cy + math.sin(-math.pi / 2 + j * math.pi / 5) * (6 if j % 2 == 0 else 2.7) * Z) for j in range(10)]
        d.polygon(p, fill=c if i < stars else None, outline=c, width=3)


def glass_card(key: str, title: str, ref: str, stars: int) -> Image.Image:
    sc = SCENES[key](8)
    x, y = sc.x, sc.y
    reg = sc.region.astype(np.int64)
    ys, xs = np.nonzero(reg >= 0)
    areas = np.bincount(reg.ravel())
    sun = (136, 108)
    ang, dist = np.arctan2(y - sun[1], x - sun[0]), np.hypot(x - sun[0], y - sun[1])
    ring = np.floor(dist / 30).astype(int)
    ray = np.floor(ang / math.pi * 13 + (ring % 2) * 0.5).astype(int) + 40
    rng = np.random.default_rng(3)
    seeds = np.stack([rng.uniform(0, SW, 60), rng.uniform(0, SH, 60)], 1)
    vor = np.argmin((x[..., None] - seeds[:, 0]) ** 2 + ((y[..., None] - seeds[:, 1]) * 1.4) ** 2, axis=2)
    band = np.floor((y - 122 + 1.6 * np.sin(x / 7)) / 8).astype(int) + 9
    sub = np.zeros_like(reg)
    sub = np.where(reg == 1, ring * 100 + ray, sub)
    # Colour of a place, not painted detail, decides how large flat areas are cut up.
    seen = {}
    for r in np.nonzero(areas > 60 * 64)[0]:
        m = reg == r
        cy, cx = ys[m.ravel()].mean() / 8, xs[m.ravel()].mean() / 8
        seen[int(r)] = (round(cx), round(cy), int(areas[r] / 64))
        if r != 1 and areas[r] / 64 > 1200 and cy > 130 and cx > 110:
            sub = np.where(m, band * 10 + np.floor((x + band * 9) / 26).astype(int), sub)
        elif r != 1 and cy > 145:
            sub = np.where(m, vor, sub)
        elif 85 < cy < 125 and areas[r] / 64 > 2500:  # hull: long planks
            u = np.floor((y - (86 - 20 * np.clip((x - 70) / 58, 0, 1) ** 2.2)) / 10.5).astype(int)
            sub = np.where(m, u * 20 + np.floor((x + u * 17) / 34).astype(int) + 5, sub)
        elif cx < 60 and cy < 80 and areas[r] / 64 > 700:  # roof and house
            sub = np.where(m, np.floor(y / 14).astype(int) * 50 + np.floor((x + np.floor(y / 14) * 9) / 19).astype(int), sub)
    key_ = reg * 100000 + sub
    _, ids = np.unique(key_, return_inverse=True)
    ids = ids.reshape(reg.shape)
    cnt = np.bincount(ids.ravel())
    mean = np.stack([np.bincount(ids.ravel(), sc.col[..., c].ravel()) / cnt for c in range(3)], 1)
    grey = mean.mean(axis=1, keepdims=True)
    mean = np.clip(grey + (mean - grey) * 1.75, 0, 255) * (0.86 + 0.34 * rng.random((len(cnt), 1)))
    out = mean[ids]
    soft = np.stack([blur(sc.col[..., c] / 255, 6) * 255 for c in range(3)], 2)
    out = out * 0.78 + (soft - soft.mean(axis=2, keepdims=True)) * 0.35 + soft * 0.24
    out *= (0.84 + 0.36 * noise(x, y, 13, 70, 5))[..., None]
    out += (np.clip(1 - dist / 95, 0, 1) ** 1.6 * 75)[..., None] * np.array([1, 0.85, 0.5])
    big_e = blur(dilate(edges(ids), 4).astype(float), 2.5)
    size_ok = np.clip(cnt[ids] / (64 * 60), 0.45, 1)
    lead = np.clip((big_e * (0.7 + 0.5 * size_ok) - 0.38) * 4, 0, 1)
    face = np.maximum(lead, blur((sc.detail & (cnt[ids] < 64 * 420)).astype(float), 1.5) * 0.75)
    shine = np.clip(blur(dilate(edges(ids), 1).astype(float), 1.5) * 1.2, 0, 1) * (big_e > 0.8)
    out = np.clip(out, 0, 255) * (1 - face[..., None]) + rgb('14121a') * face[..., None]
    out += (shine * 40)[..., None]
    big = Scene(CW, CH, 8)
    stone = ramp('24222e 383545 4e4a5c 686376 868095')
    e = np.minimum.reduce([big.x, CW - big.x, big.y, CH - big.y])
    big.col = big.pick(stone, 0.45 + 0.5 * (noise(big.x, big.y, 6, 80) - 0.5) + 0.35 * np.cos(e / 15 * math.pi), 0)
    # Coloured border panes, then the picture under a pointed arch.
    pane = (np.floor((big.x + big.y) / 12) % 3).astype(int)
    b = box(big, 5, 5, CW - 5, CH - 5) & ~box(big, 12, 12, CW - 12, CH - 12)
    for j, n in enumerate(JEWEL):
        big.col[b & (pane == j)] = (big.pick(JEWEL[n], 0.55 + 0.5 * (noise(big.x, big.y, 8, 81) - 0.5), 0))[b & (pane == j)]
    f = ((big.x + big.y) / 12) % 1
    big.col[b & ((f < 0.09) | (f > 0.94))] = rgb('14121a')
    rim = (box(big, 4, 4, CW - 4, CH - 4) & ~box(big, 5.3, 5.3, CW - 5.3, CH - 5.3)) | (box(big, 11.4, 11.4, CW - 11.4, CH - 11.4) & ~box(big, 13, 13, CW - 13, CH - 13))
    big.col[rim] = rgb('14121a')
    big.col[WY * 8 : (WY + SH) * 8, WX * 8 : (WX + SW) * 8] = out
    fr = box(big, WX - 1.5, WY - 1.5, WX + SW + 1.5, WY + SH + 1.5) & ~box(big, WX, WY, WX + SW, WY + SH)
    big.col[fr] = rgb('14121a')
    m = box(big, 16, 199, CW - 16, CH - 16)
    big.col[m] = (big.pick(ramp('d8b878 ecd6a0 f8eccc'), 0.6 + 0.8 * (noise(big.x, big.y, 14, 9) - 0.5), 0))[m]
    x0, y0, z = CAP
    m = box(big, x0, y0, x0 + z, y0 + z)
    big.col[m] = big.pick(JEWEL['ruby'], 0.4 + 0.6 * (noise(big.x, big.y, 9, 11) - 0.5), 0)[m]
    big.col[m & ~box(big, x0 + 1.4, y0 + 1.4, x0 + z - 1.4, y0 + z - 1.4)] = rgb('14121a')
    im = big.image().resize((CW * Z, CH * Z), Image.LANCZOS).convert('RGBA')
    letter(im, Z, title, ref, ink='#1c1822')
    stars_flat(ImageDraw.Draw(im), stars, '#a86a10')
    return im


# ── Screen mock-ups ──────────────────────────────────────────────────────────


def backdrop(env: str, w: int, h: int, x=0, gy=0.62) -> Image.Image:
    """A game backdrop, native painted pixels, with the ground line at gy of the height."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 255))
    g = round(h * gy)
    get = lambda l: Image.open(BACK / f'{env}-{l}.png').convert('RGBA') if (BACK / f'{env}-{l}.png').exists() else None
    for l in ('sky', 'far', 'mid', 'landmark', 'ground'):
        a = get(l)
        if a is None:
            continue
        if l == 'landmark':
            im.alpha_composite(a, (max(0, w // 2 - a.width // 2), max(0, g + 3 - a.height)))
        elif l == 'ground':
            im.alpha_composite(a.crop((x, 0, x + w, min(a.height, h - g + 8))), (0, g - 8))
        else:
            a = a.crop((x, max(0, a.height - g), x + w, a.height))
            im.alpha_composite(a, (0, max(0, g - a.height) + (3 if l != 'sky' else 0)))
    return im.convert('RGB')


def screen_base(heading: str, z: int) -> Image.Image:
    im = backdrop('canaan', 640, 360, 0, 0.72).resize((1280 * z, 720 * z), Image.NEAREST)
    im = Image.blend(im, Image.new('RGB', im.size, '#120a06'), 0.45).convert('RGBA')
    d = ImageDraw.Draw(im)
    d.text((640 * z, 44 * z), heading, font=font(40 * z), fill='#f4c95d', anchor='mm', stroke_width=3 * z, stroke_fill='#3a2a10')
    pill(d, 24, 20, 130, 52, '‹ Back', '#6b4a3a', z)
    return im


def pill(d, x, y, w, h, label, fill, z, size=21, ink='#ffffff'):
    d.rounded_rectangle([x * z, (y + 4) * z, (x + w) * z, (y + h + 4) * z], h / 2 * z, fill='#2a170c')
    d.rounded_rectangle([x * z, y * z, (x + w) * z, (y + h) * z], h / 2 * z, fill=fill, outline='#2a170c', width=2 * z)
    d.text(((x + w / 2) * z, (y + h / 2) * z), label, font=plain(size * z, True), fill=ink, anchor='mm')


def drop(im, card_, x, y, z):
    sh = Image.new('RGBA', card_.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 130), (0, 0), card_.getchannel('A'))
    im.alpha_composite(sh, ((x + 4) * z, (y + 6) * z))
    im.alpha_composite(card_, (x * z, y * z))


INFO = {
    'gen-001': ('In the Beginning', 'Genesis 1:1–5'),
    'gen-024': ('The Raven and the Dove', 'Genesis 8:1–12'),
    'gen-118': ('Joseph’s Dreams', 'Genesis 37:1–11'),
}


def collection(art) -> Image.Image:
    z = 2
    im = screen_base('Story Cards', z)
    d = ImageDraw.Draw(im)
    pill(d, 1080, 20, 176, 52, '7 / 68 cards', '#8a5a14', z)
    stand = lambda env, x=0: backdrop(env, SW, SH, x)
    cells = [
        card(art['gen-001'], *INFO['gen-001'], 3, z),
        card(stand('shore', 60), 'Sky, Sea and Land', 'Genesis 1:6–13', 2, z),
        card(stand('light', 0), 'Sun, Moon and Stars', 'Genesis 1:14–19', 1, z),
        card(stand('garden', 120), 'The Garden of Eden', 'Genesis 2:8–17', 3, z),
        card(art['gen-024'], *INFO['gen-024'], 2, z),
        card(stand('babel', 60), 'The Tower of Babel', 'Genesis 11:1–9', 2, z),
        card(art['gen-118'], *INFO['gen-118'], 3, z),
        locked(stand('dothan', 40), z),
        locked(stand('caravan', 0), z),
        locked(stand('palace', 0), z),
    ]
    gap = 22
    x0 = (1280 - 5 * CW - 4 * gap) // 2
    for i, c in enumerate(cells):
        drop(im, c, x0 + (i % 5) * (CW + gap), 96 + (i // 5) * (CH + 18), z)
    pill(d, 16, 360, 64, 64, '◀', '#6b4a3a', z, 24, '#b09a88')
    pill(d, 1200, 360, 64, 64, '▶', '#6b4a3a', z, 24)
    return im.convert('RGB')


def opened(art, key: str, stars: int, verses: tuple[int, int, int]) -> Image.Image:
    z = 2
    im = screen_base('', z)
    c = frame(art[key], stars == 3, stars).resize((CW * 2 * z, CH * 2 * z), Image.NEAREST)
    letter(c, 2 * z, *INFO[key])
    drop(im, c, 60, 100, z)
    p = Image.open(ROOT / 'src/assets/ui/panel.png').convert('RGBA')
    x, y, w, h, b = 500, 100, 740, 560, 14
    u = 3 * z
    P = Image.new('RGBA', (w * z, h * z))
    P.paste(p.crop((b, b, p.width - b, p.height - b)).resize((w * z - 2 * b * u, h * z - 2 * b * u), 0), (b * u, b * u))
    pw, ph = p.size
    for sx, dx, sw, dw in ((0, 0, b, b * u), (b, b * u, pw - 2 * b, w * z - 2 * b * u), (pw - b, w * z - b * u, b, b * u)):
        for sy, dy, s_h, dh in ((0, 0, b, b * u), (b, b * u, ph - 2 * b, h * z - 2 * b * u), (ph - b, h * z - b * u, b, b * u)):
            P.paste(p.crop((sx, sy, sx + sw, sy + s_h)).resize((dw, dh), 0), (dx, dy))
    im.alpha_composite(P, (x * z, y * z))
    d = ImageDraw.Draw(im)
    d.text(((x + 44) * z, (y + 56) * z), f'{INFO[key][0]} · {INFO[key][1]}', font=plain(20 * z, True), fill='#8a5a00', anchor='lm')
    d.line([((x + 44) * z, (y + 82) * z), ((x + w - 44) * z, (y + 82) * z)], fill='#a58a5c', width=3 * z)
    text = (ROOT / 'content/source/retelling/GEN.txt').read_text()
    ch, a, bb = verses
    ty = y + 100
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', 23 * z)
    for v in range(a, bb + 1):
        t = re.search(rf'^GEN {ch}:{v} (.*)$', text, re.M).group(1)
        for ln in wrap(d, f'{ch}:{v}  {t}', f, (w - 92) * z):
            if ty > y + h - 62:
                break
            d.text(((x + 44) * z, ty * z), ln, font=f, fill=INK)
            ty += 31
        ty += 14
    pill(d, 1060, 20, 180, 52, 'Play again', '#2f7a3a', z)
    return im.convert('RGB')


def job(name: str) -> str:
    art = {k: f(1).image() for k, f in SCENES.items()}
    pixel = lambda k, stars: card(art[k], *INFO[k], stars)
    noah = ('gen-024', *INFO['gen-024'], 2)
    if name == '1-three-cards':
        im = _row([pixel('gen-001', 3), pixel('gen-024', 2), pixel('gen-118', 3)])
    elif name == '2-style-comparison':
        with ThreadPoolExecutor() as ex:  # numpy and Pillow release the GIL for the heavy parts
            ink, glass = ex.submit(ink_card, *noah), ex.submit(glass_card, *noah)
            im = _row([pixel('gen-024', 2), ink.result(), glass.result()])
    elif name == '3-normal-and-gold-frame':
        im = _row([pixel('gen-024', 2), pixel('gen-024', 3)])
    elif name == '4-collection-mockup':
        im = collection(art)
    else:
        im = opened(art, 'gen-001', 3, (1, 1, 5))
    im.save(OUT / f'{name}.png', optimize=True)
    return name


JOBS = ['1-three-cards', '2-style-comparison', '3-normal-and-gold-frame', '4-collection-mockup', '5-open-card-mockup']


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    want = [j for j in JOBS if not sys.argv[1:] or j[0] in sys.argv[1:]]  # e.g. `4 5`
    with ProcessPoolExecutor() as ex:
        for name in ex.map(job, want):
            print(name)


def _row(ims):
    g = 48
    im = Image.new('RGBA', (sum(i.width for i in ims) + g * (len(ims) + 1), ims[0].height + 2 * g), '#241c38')
    x = g
    for i in ims:
        im.alpha_composite(i, (x, g))
        x += i.width + g
    return im.convert('RGB')


if __name__ == '__main__':
    main()
