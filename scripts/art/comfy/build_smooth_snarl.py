"""Builds the smooth chain snarl sheet: redrawn parts, moved by the painter's own poses.

    python build_smooth_snarl.py <qwen dir> <out.png>

Qwen redraws a chain differently every time, so each part (lock faces, heap, links, cuff) is drawn
once (snarl_parts_guide.py -> gen_qwen_edit.py -> <qwen dir>/parts/idle-0..4.png). This script runs
snarl_frame() of paint_foes.py with its drawing functions swapped for ones that paste those parts,
so all 28 poses match the painted guide. 288px cells (1.5 pixels per painted one; the
game draws them at 2x, so it stands as tall as the pixel foes painted at 3x), feet at (180, 276).
"""
import functools
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paint_foes as pf

DIR, OUT = Path(sys.argv[1]), Path(sys.argv[2])
CELL, OX, OY = pf.SNARL_CELL
S = 6                       # working pixels per painted pixel
N = 4                       # of which this many become one sheet pixel
SHEET_CELL = CELL * S // N  # 288
PART = 100                  # painted pixels across one part picture
R = 1024 / PART
ROAR = 1
# Round the roaring face (brows, eyes, mouth) in its 1024px picture.
ROAR_FACE = [(284, 444), (330, 446), (462, 505), (620, 444), (660, 458), (655, 510), (630, 600), (560, 650), (556, 720), (580, 828), (354, 828), (388, 720), (384, 655), (310, 610), (296, 520), (278, 490)]


@functools.lru_cache(None)
def part(i):
    """One redrawn part, cut from its grey background. The guide's outline says where to look."""
    def picture(n):
        return Image.open(DIR / 'parts' / f'idle-{n}.png').convert('RGB').resize((1024, 1024), Image.LANCZOS)

    src = picture(i)
    if i == ROAR:  # only its face, on the idle lock, so the body never changes shade or shape
        face = Image.new('L', src.size)
        d = ImageDraw.Draw(face)
        d.polygon(ROAR_FACE, fill=255)
        src = Image.composite(src, picture(0), face.filter(ImageFilter.GaussianBlur(5)))
    guide = Image.open(DIR / 'parts-guide.png').crop((i * 400, 0, i * 400 + 400, 400)).getchannel('A').resize((1024, 1024))
    a = np.asarray(src).astype(float)
    m = np.asarray(src.filter(ImageFilter.MedianFilter(5))).astype(float)
    bg = np.median(np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3)]), 0)
    alpha = np.clip((np.sqrt(((m - bg) ** 2).sum(2)) - 16) / 34, 0, 1)
    alpha = np.where(np.asarray(guide.filter(ImageFilter.MinFilter(25))) > 128, 1, alpha)
    alpha = np.where(np.asarray(guide.filter(ImageFilter.MaxFilter(25))) < 128, 0, alpha)
    rgb = np.clip((a - (1 - alpha[..., None]) * bg) / np.maximum(alpha, 1e-3)[..., None], 0, 255)
    pm = np.dstack([rgb * alpha[..., None], alpha * 255])  # premultiplied from here on
    return Image.fromarray(pm.astype(np.uint8), 'RGBA')


@functools.lru_cache(None)
def piece(i, box, shrink):
    im = part(i).crop(tuple(round(v * R) for v in box))
    return im.resize((max(1, round(im.width * shrink)), max(1, round(im.height * shrink))), Image.LANCZOS)


class Stage:
    def __init__(self):
        self.im = np.zeros((CELL * S, CELL * S, 4), float)

    def over(self, layer, x, y):
        h, w = layer.shape[:2]
        x0, y0, x1, y1 = max(0, x), max(0, y), min(CELL * S, x + w), min(CELL * S, y + h)
        if x0 >= x1 or y0 >= y1:
            return
        top = layer[y0 - y:y1 - y, x0 - x:x1 - x].astype(float)
        under = self.im[y0:y1, x0:x1]
        self.im[y0:y1, x0:x1] = top + under * (1 - top[..., 3:4] / 255)

    def place(self, i, box, pivot, x, y, ang=0.0, kx=1.0, ky=1.0, shade=1.0):
        """Pastes `box` of part i with its `pivot` at (x, y), scaled then turned (painted pixels)."""
        shrink = round(min(1.0, S * max(kx, ky) / R), 2)
        src = piece(i, box, shrink)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [((u - pivot[0]) * kx, (v - pivot[1]) * ky) for u in box[::2] for v in box[1::2]]
        xs = [x + u * ca - v * sa for u, v in pts]
        ys = [y + u * sa + v * ca for u, v in pts]
        X, Y = math.floor((min(xs) + OX) * S), math.floor((min(ys) + OY) * S)
        w, h = math.ceil((max(xs) - min(xs)) * S) + 2, math.ceil((max(ys) - min(ys)) * S) + 2
        ex, ey = src.width / (box[2] - box[0]), src.height / (box[3] - box[1])
        dx, dy = X / S - OX - x, Y / S - OY - y
        fx, fy = ex / kx, ey / ky
        m = (ca / S * fx, sa / S * fx, (dx * ca + dy * sa) * fx + (pivot[0] - box[0]) * ex,
             -sa / S * fy, ca / S * fy, (-dx * sa + dy * ca) * fy + (pivot[1] - box[1]) * ey)
        layer = np.asarray(src.transform((w, h), Image.AFFINE, m, Image.BICUBIC)).astype(float)
        layer[..., :3] = np.minimum(layer[..., :3] * shade, layer[..., 3:4])
        self.over(layer, X, Y)

    def shape(self, draw):
        im = Image.new('RGBA', (CELL * S, CELL * S))
        draw(ImageDraw.Draw(im), lambda x, y: ((x + OX) * S, (y + OY) * S))
        a = np.asarray(im).astype(float)
        a[..., :3] *= a[..., 3:4] / 255
        self.over(a, 0, 0)


stage = None


def link(c, x, y, ang, flat, k=1.0, rusty=False, dark=0):
    u = 71 if rusty else 29
    box, pivot = ((u - 20, 8, u + 20, 38.5), (u, 23)) if flat else ((u - 20, 38.5, u + 20, 56), (u, 46))
    stage.place(4, box, pivot, x, y, ang, k / 2.3, k / 2.3, 1 - 0.2 * dark)


def cuff(c, x, y, ang, gap=0.7, r=8.0):
    cx, cy = x + math.cos(ang) * (r + 1), y + math.sin(ang) * (r + 1)
    stage.place(4, (28, 57, 72, 100), (50, 74.5), cx, cy, ang + math.pi / 2, r / 9.5, r / 9.5)
    return cx + math.cos(ang) * r, cy + math.sin(ang) * r


def lock(c, x, y, ang, k, eye, gape, look, pop):
    face = 2 if eye == 'shut' else 1 if gape > 0.35 else 0
    if not pop:
        stage.place(face, (20, 12, 80, 90), (50, 82), x, y, ang, *k)
        return
    # Sprung open: the shackle swings up round its far leg, which stays in the lock.
    ca, sa = math.cos(ang), math.sin(ang)
    hx, hy = 13 * k[0], -40 * k[1]
    lift = 3 * pop
    turn = ang + 0.34 * pop
    ct, st = math.cos(turn), math.sin(turn)
    px, py = x + hx * ca - (hy + lift) * sa, y + hx * sa + (hy + lift) * ca
    # The dark rim of the freed leg's cut end.
    rim = [(px + u * k[0] * ct - v * k[1] * st, py + u * k[0] * st + v * k[1] * ct) for u, v in ((-30.6, -3), (-21.4, -3), (-21.6, 0.3), (-30.4, 0.3))]
    stage.shape(lambda d, at: d.polygon([at(*q) for q in rim], fill=(18, 16, 22, 255)))
    stage.place(face, (20, 12, 80, 41.2), (63, 42), px, py, turn, *k)
    stage.place(face, (20, 42, 80, 90), (50, 82), x, y, ang, *k)


painted_heap = pf.snarl_heap


def heap(c, cx, w, h):
    if h < 0.8:  # collapsing: lay it link by link, or the picture would squash flat
        painted_heap(c, cx, w, h)
        return
    stage.place(3, (0, 34, 100, 84), (50, 69), cx, pf.GY - 6, 0, w, h)


def spark(c, x, y, big=False):
    for r, col in ((5.5 if big else 3.4, (255, 190, 50, 255)), (3.2 if big else 1.9, (255, 250, 205, 255))):
        pts = [(x + math.cos(i * math.pi / 4) * (r if i % 2 == 0 else r * 0.26), y + math.sin(i * math.pi / 4) * (r if i % 2 == 0 else r * 0.26)) for i in range(8)]
        stage.shape(lambda d, at: d.polygon([at(*p) for p in pts], fill=col))


def poof(c, cx, cy, k, size=1.0, salt=0):
    k = min(1.0, k)
    r = 8.5 * size * (1 - k) ** 0.7
    balls = [(cx + math.cos(i * math.tau / 8 + salt) * (5 + 22 * k) * size, cy + math.sin(i * math.tau / 8 + salt) * (4 + 15 * k) * size - 5 * k,
              r * (0.8 + 0.4 * pf.noise(i, 1, salt))) for i in range(8)]
    if k < 0.45:
        balls.append((cx, cy - 2, 9 * size * (1 - k * 1.6)))
    for grow, up, col in ((1.0, 0, (84, 80, 112, 255)), (0, 0, (203, 200, 224, 255)), (-0.28, -0.2, (246, 245, 253, 255))):
        def draw(d, at, grow=grow, up=up, col=col):
            for x, y, q in balls:
                e = q + grow if grow >= 0 else q * (1 + grow)
                if e > 0.4 and q > 0.4:
                    d.ellipse([*at(x - e + up * q, y - e + up * q), *at(x + e + up * q, y + e + up * q)], fill=col)
        stage.shape(draw)


def frame(job):
    global stage
    state, f = job
    pf.chain_link, pf.cuff, pf.paint_lock, pf.snarl_heap, pf.spark, pf.poof = link, cuff, lock, heap, spark, poof
    stage = Stage()
    pf.snarl_frame(state, f)
    a = stage.im
    if state == 'hurt' and f == 0:
        a[..., :3] += (a[..., 3:4] - a[..., :3]) * 0.55
    small = a.reshape(SHEET_CELL, N, SHEET_CELL, N, 4).mean((1, 3))
    al = small[..., 3:4]
    small[..., :3] = np.where(al > 0, small[..., :3] * 255 / np.maximum(al, 1), 0)
    return Image.fromarray(np.clip(small, 0, 255).astype(np.uint8), 'RGBA')


if __name__ == '__main__':
    jobs = [(s, f) for s in pf.ROWS for f in range(pf.FRAMES[s])]
    sheet = Image.new('RGBA', (SHEET_CELL * pf.COLS, SHEET_CELL * len(pf.ROWS)))
    with ProcessPoolExecutor(6) as pool:
        for (s, f), im in zip(jobs, pool.map(frame, jobs, chunksize=2)):
            sheet.paste(im, (f * SHEET_CELL, pf.ROWS.index(s) * SHEET_CELL))
    sheet.save(OUT, optimize=True)
    prev = Image.new('RGBA', sheet.size, (126, 134, 150, 255))
    prev.alpha_composite(sheet)
    prev.save(OUT.with_name(OUT.stem + '_preview.png'))
    print('wrote', OUT, sheet.size)
