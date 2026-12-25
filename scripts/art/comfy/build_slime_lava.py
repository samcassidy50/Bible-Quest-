"""Build the smooth lava slime sheet from ONE redrawn body, moved in code, so no frame can drift.

    python smooth_redraw.py build slime-lava      (calls build() here)

Frames drawn one by one changed the slime's shape, size and face, and the old pixel sheet's poses
squashed the body whenever a flame moved. So, as for the squall, only parts of Qwen's frames are used:
  - idle-0.png: the only body, and two of its flames (idle-2.png gives the third);
  - attack-4.png: the lava pillars, cut out by colour;
and the squash and stretch, ground cracks, drops, breaking rocks and lava pool are done here.
The layout is smooth_redraw.py's: 304px cells (a 152 painted px window), feet at (152, 242)."""
import math

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

W, CELL = 1024, 304                       # working canvas = one of Qwen's frames; sheet cell
FX, FY = 512, 815                         # the feet on the working canvas
TAU = math.tau
INK = (58, 22, 20)
RED, ORANGE, YELLOW = (222, 70, 22), (250, 138, 28), (255, 214, 92)
BODY_FOOT = (497, 817)                    # bottom middle of the body in idle-0
YY, XX = np.mgrid[0:W, 0:W].astype(float)


def load(path):
    """A drawn frame -> (rgb 0..255, alpha of everything that is not the grey background)."""
    a = np.asarray(Image.open(path).convert("RGB")).astype(float)
    bg = np.median(np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3)]), 0)
    m = np.stack([ndi.median_filter(a[..., i], 5) for i in range(3)], -1)
    alpha = np.clip((np.sqrt(((m - bg) ** 2).sum(2)) - 14) / 34, 0, 1)
    lab, _ = ndi.label(alpha < 1)
    edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    alpha = np.where(np.isin(lab, edge[edge > 0]), alpha, 1.0)
    rgb = np.clip((a - (1 - alpha[..., None]) * bg) / np.maximum(alpha, 1e-3)[..., None], 0, 255)
    return rgb, alpha


def premul(rgb, alpha):
    return np.dstack([rgb / 255 * alpha[..., None], alpha])


def parts(path, count):
    """The `count` biggest separate things in a frame, biggest first."""
    rgb, alpha = load(path)
    lab, n = ndi.label(alpha > 0.1)
    sizes = ndi.sum(np.ones_like(lab), lab, range(1, n + 1))
    return [premul(rgb, alpha * (lab == 1 + i)) for i in np.argsort(sizes)[::-1][:count]]


def pillars(path):
    """The lava pillars of the eruption frame: its bright orange shapes, given a fresh outline."""
    a = np.asarray(Image.open(path).convert("RGB")).astype(float)
    hot = ndi.binary_fill_holes((a[..., 0] > 150) & (a[..., 0] - a[..., 2] > 70))
    hot = ndi.binary_opening(hot, iterations=2)
    lab, n = ndi.label(hot)
    sizes = ndi.sum(hot, lab, range(1, n + 1))
    out = []
    for i in np.argsort(sizes)[::-1][:5]:
        mask = lab == i + 1
        ring = ndi.binary_dilation(mask, iterations=7)
        rgb = np.where(mask[..., None], a, np.array(INK, float))
        alpha = np.clip(ndi.gaussian_filter(ring.astype(float), 1.2), 0, 1)
        ys, xs = np.nonzero(ring)
        out.append((premul(rgb, alpha), (float(xs.mean()), float(ys.max()))))
    return sorted(out, key=lambda p: p[1][0])


def over(dst, src):
    return src + dst * (1 - src[..., 3:4])


def place(im, pivot, at, sx=1.0, sy=1.0, turn=0.0, wave=0.0, phase=0.0):
    """im scaled by (sx, sy) and turned about `pivot`, which lands on `at`; `wave` sways its top."""
    dx, dy = XX - at[0], YY - at[1]
    c, s = math.cos(turn), math.sin(turn)
    u, v = (dx * c + dy * s) / sx, (-dx * s + dy * c) / sy
    if wave:
        u = u - wave * np.clip(-v / 150, 0, 1) * np.sin(TAU * (phase + v / 170))
    x, y = u + pivot[0], v + pivot[1]
    return np.stack([ndi.map_coordinates(im[..., k], [y, x], order=1, cval=0) for k in range(4)], -1)


def hot(im, k):
    """Lava (the orange and yellow paint) glowing brighter by k."""
    a = im[..., 3:4]
    rgb = im[..., :3] / np.maximum(a, 1e-3)
    lava = np.clip((rgb[..., 0] - rgb[..., 2] - 0.25) * 3, 0, 1)[..., None]
    lit = np.clip(rgb * np.array([1.12, 1.45, 1.25]) + np.array([0.12, 0.08, 0.0]), 0, 1)
    return np.dstack([(rgb + (lit - rgb) * lava * k) * a, im[..., 3]])


def tint(im, colour, k):
    a = im[..., 3:4]
    return np.dstack([im[..., :3] * (1 - k) + np.array(colour) / 255 * a * k, im[..., 3]])


def shapes(draw_on):
    """Run draw_on(ImageDraw) on a clear canvas -> premultiplied float RGBA."""
    im = Image.new("RGBA", (W, W))
    draw_on(ImageDraw.Draw(im))
    a = np.asarray(im).astype(float) / 255
    return np.dstack([a[..., :3] * a[..., 3:4], a[..., 3]])


def drops(points):
    """Lava drops, each (x, y, radius), pointing up like the slime's flames."""
    def draw(d):
        for x, y, r in points:
            for colour, k, grow in ((INK, 1.0, 6), (RED, 1.0, 0), (ORANGE, 0.72, 0), (YELLOW, 0.36, 0)):
                q = r * k + grow
                cy = y + (r - r * k) * 0.5
                d.polygon([(x - q * 0.86, cy - q * 0.4), (x, cy - q * 1.9), (x + q * 0.86, cy - q * 0.4)], fill=colour)
                d.ellipse([x - q, cy - q, x + q, cy + q], fill=colour)

    return shapes(draw)


# the cracks the lava breaks through, from the feet: flat on the ground and forked, not like legs
CRACKS = [[(-105, -8), (-150, 16), (-205, 6), (-238, 30), (-305, 34)], [(-150, 16), (-160, 46), (-215, 62)],
          [(105, -4), (150, 22), (212, 10), (246, 36), (318, 30)], [(212, 10), (238, -16), (286, -22)],
          [(-20, 6), (-52, 40), (-24, 64), (-60, 100)], [(30, 8), (78, 46), (64, 72), (108, 104)],
          [(-205, 6), (-222, -24), (-272, -30)]]


def bubbles(left, right, y):
    """Lava bubbling where a rising pillar breaks out of the ground, hiding the pillar's cut end."""
    def draw(d):
        n = max(2, round((right - left) / 20))
        blobs = [(left + (right - left) * i / n, y - 3 - 4 * (i % 2), 11 + 5 * (i % 2)) for i in range(n + 1)]
        for colour, k, grow in ((INK, 1.0, 6), (ORANGE, 1.0, 0), (YELLOW, 0.4, 0)):
            for x, cy, r in blobs:
                q = r * k + grow
                d.ellipse([x - q, cy - q * 0.8, x + q, cy + q * 0.8], fill=colour)

    return shapes(draw)


def cracks(grow, glow):
    """Jagged dark cracks in the ground, `grow` of the way out, with lava glowing inside."""
    def draw(d):
        for colour, width, reach in ((INK, 17, 1.0), (RED if glow < 0.5 else ORANGE, 8, 0.82), (YELLOW, 3, 0.55)):
            if colour == YELLOW and glow < 0.75:
                continue
            for line in CRACKS:
                fork = any(line[0] in other[1:] for other in CRACKS)       # starts on another crack
                pts = [(FX + x, FY - 8 + y) for x, y in ([] if fork else [(line[0][0] * 0.2, -6)]) + line]
                n = len(pts) - 1
                done = max(0.0, grow * 1.6 - 0.6) if fork else grow
                for i in range(n):
                    t = min(1.0, done * reach * n - i)
                    if t <= 0:
                        break
                    (x0, y0), (x1, y1) = pts[i], pts[i + 1]
                    end = (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
                    taper = lambda k: max(2, width * (1 - 0.8 * k / n) * (0.6 if fork else 1))
                    a, b = taper(i) / 2, taper(i + t) / 2
                    length = math.hypot(end[0] - x0, end[1] - y0) or 1
                    nx, ny = -(end[1] - y0) / length, (end[0] - x0) / length
                    d.polygon([(x0 + nx * a, y0 + ny * a), (end[0] + nx * b, end[1] + ny * b),
                               (end[0] - nx * b, end[1] - ny * b), (x0 - nx * a, y0 - ny * a)], fill=colour)
                    d.ellipse([x0 - a, y0 - a, x0 + a, y0 + a], fill=colour)

    return shapes(draw)


def pool(rx, ry):
    """The cooling lava the broken slime leaves."""
    def draw(d):
        for colour, k in ((INK, 1.0), (RED, 0.9), (ORANGE, 0.64), (YELLOW, 0.26)):
            d.ellipse([FX - rx * k, FY - 8 - ry * k, FX + rx * k, FY - 8 + ry * k], fill=colour)

    return shapes(draw)


class Slime:
    def __init__(self, src):
        body, f1, f2 = parts(src / "idle-0.png", 3)
        third = min(parts(src / "idle-2.png", 4)[1:], key=lambda p: (p[..., 3] > 0.5).sum())
        self.body = body
        self.flames = []                   # (picture, foot of the flame, where it floats above the feet)
        for im, shift in ((f1, (0, 0)), (f2, (6, 0)), (third, (-22, -44))):
            ys, xs = np.nonzero(im[..., 3] > 0.5)
            foot = ((xs.min() + xs.max()) / 2, float(ys.max()))
            self.flames.append((im, foot, (foot[0] - BODY_FOOT[0] + shift[0], foot[1] - BODY_FOOT[1] + shift[1])))
        self.pillars = pillars(src / "attack-4.png")

    def draw(self, t, sx=1.0, sy=1.0, dx=0.0, glow=0.0, flare=1.0, lift=0.0, flames=True):
        """The body standing on the feet, with its flames flickering at loop time t."""
        out = place(hot(self.body, glow) if glow else self.body, BODY_FOOT, (FX + dx, FY), sx, sy)
        if not flames:
            return out
        for n, (im, foot, (ox, oy)) in enumerate(self.flames):
            p = t + n / 3
            flick = math.sin(TAU * p)
            at = (FX + dx + ox * sx + 5 * math.sin(TAU * p + 1.3), FY + oy * sy - 12 * flick - lift * (1 + n / 2))
            out = over(out, place(im, foot, at, flare * (1 - 0.07 * flick), flare * (1 + 0.13 * flick),
                                  wave=9, phase=p))
        return out

    # ------------------------------------------------------------ rows

    def idle(self):
        out = []
        for i in range(8):
            t = i / 8
            b = math.sin(TAU * t)
            out.append(self.draw(t, 1 + 0.045 * b, 1 - 0.055 * b, glow=0.18 + 0.18 * math.sin(TAU * t - 1.2)))
        return out

    def erupt(self, heights, rise=0.0):
        """The pillars at these heights (0 = none), split into those behind and in front of the body."""
        back, front = np.zeros((W, W, 4)), np.zeros((W, W, 4))
        # left to right: two on the left, the tall one (moved aside to show the body), the low one, the right one
        shift = [(-6, 0), (-30, 0), (62, 0), (14, 0), (26, 0)]
        for n, ((im, foot), h, (ox, oy)) in enumerate(zip(self.pillars, heights, shift)):
            if h <= 0:
                continue
            ys = np.nonzero(im[..., 3].max(1) > 0.5)[0]
            sunk = (1 - h) * (foot[1] - ys.min())
            moved = place(im, foot, (foot[0] + ox, foot[1] + oy + sunk - rise), wave=5, phase=n / 3 + h)
            base = foot[1] + oy - rise
            moved = moved * (YY <= base)[..., None]
            cut = np.nonzero((moved[..., 3] > 0.5)[int(base) - 3:int(base)].any(0))[0]
            if h < 1 and len(cut):
                moved = over(moved, bubbles(cut[0], cut[-1], base))
            if n in (1, 4):
                back = over(back, moved)
            else:
                front = over(front, moved)
        return back, front

    def attack(self):
        # sx, sy, glow, crack growth, crack fade, pillar heights
        frames = [(1.10, 0.88, 0.35, 0.00, 1.0, [0, 0, 0, 0, 0]),
                  (1.18, 0.78, 0.65, 0.50, 1.0, [0, 0, 0, 0, 0]),
                  (1.22, 0.74, 1.00, 1.00, 1.0, [0.22, 0.26, 0.00, 0.26, 0.24]),
                  (0.90, 1.14, 1.00, 1.00, 1.0, [0.52, 0.60, 0.36, 0.55, 0.48]),
                  (0.95, 1.07, 1.00, 1.00, 1.0, [0.82, 0.90, 0.72, 0.86, 0.80]),
                  (1.04, 0.96, 1.00, 1.00, 1.0, [1.00, 1.00, 1.00, 1.00, 1.00]),
                  (1.02, 0.98, 0.60, 1.00, 0.8, [0.52, 0.46, 0.40, 0.50, 0.56]),
                  (1.00, 1.00, 0.25, 1.00, 0.4, [0, 0, 0, 0, 0])]
        out = []
        for i, (sx, sy, glow, grow, fade, heights) in enumerate(frames):
            back, front = self.erupt(heights, rise=14 if i == 6 else 0)
            im = cracks(grow, glow) * fade if grow else np.zeros((W, W, 4))
            im = over(over(im, back), self.draw(i / 8, sx, sy, glow=glow, flare=1 + 0.25 * glow))
            im = over(im, front)
            if i in (3, 4, 5):
                k = i - 3
                im = over(im, drops([(250 - 14 * k, 560 - 80 * k, 17), (790 + 12 * k, 590 - 70 * k, 15),
                                     (430, 440 - 55 * k, 13), (660 + 8 * k, 500 - 75 * k, 16)]))
            elif i == 6:                                                   # the pillars fall apart into drops
                im = over(im, drops([(222, 560, 24), (268, 470, 18), (312, 620, 22), (480, 380, 20), (548, 470, 26),
                                     (606, 388, 18), (712, 580, 21), (766, 500, 17), (818, 660, 20), (640, 660, 18)]))
            elif i == 7:
                im = over(im, drops([(214, 760, 12), (300, 715, 10), (742, 735, 12), (828, 790, 9)]))
            out.append(im)
        return out

    def hurt(self):
        out = []
        for i, (sx, sy, dx, white, flare, lift) in enumerate([(1.16, 0.82, 34, 0.85, 0.75, 46),
                                                             (0.92, 1.09, 26, 0.40, 0.85, 30),
                                                             (1.06, 0.95, 12, 0.12, 0.95, 12),
                                                             (1.00, 1.00, 0, 0.0, 1.0, 0)]):
            out.append(tint(self.draw(i / 8, sx, sy, dx, flare=flare, lift=lift), (255, 255, 255), white))
        return out

    def chunks(self):
        """The body broken into rocks: (picture, centre) each, with glowing broken edges."""
        mask = self.body[..., 3] > 0.5
        ys, xs = np.nonzero(mask)
        rng = np.random.default_rng(11)
        seeds = [(xs.mean(), ys.mean())]
        while len(seeds) < 7:
            i = rng.integers(len(xs))
            if all(math.hypot(xs[i] - x, ys[i] - y) > 74 for x, y in seeds):
                seeds.append((float(xs[i]), float(ys[i])))
        near = np.argmin([(XX - x) ** 2 + (YY - y) ** 2 for x, y in seeds], 0)
        out = []
        for n in range(len(seeds)):
            piece = mask & (near == n)
            inner = ndi.binary_erosion(piece, iterations=5)
            lit = ndi.binary_erosion(piece, iterations=8)
            dark = tint(self.body, (62, 46, 48), 0.45)          # broken rock is cooling: less lava showing
            im = dark * piece[..., None]
            im = np.where((piece & mask & ~lit)[..., None], np.array([c / 255 for c in ORANGE] + [1.0]), im)
            im = np.where((piece & ~inner)[..., None], np.array([c / 255 for c in INK] + [1.0]), im)
            py, px = np.nonzero(piece)
            out.append((im, (float(px.mean()), float(py.mean())), float(py.max() - py.mean())))
        return out

    def death(self):
        out = [tint(self.draw(0.0, 1.14, 0.84, dx=20, flare=0.8, lift=30), (255, 255, 255), 0.7),
               self.draw(0.25, 1.12, 1.10, glow=0.8, flare=1.15),
               tint(self.draw(0.5, 1.22, 1.20, glow=1.0, flare=1.3), ORANGE, 0.25)]
        chunks = self.chunks()
        mid = np.mean([c for _, c, _ in chunks], 0)
        rng = np.random.default_rng(5)
        rest = [(c[0] - mid[0]) * 1.75 + rng.uniform(-18, 18) for _, c, _ in chunks]
        # per frame: how far out, how high in the hop, how far down, pool size, darkening, dissolved
        for spread, hop, fall, rx, cool, gone in [(0.28, 46, 0.0, 0, 0.00, 0), (0.72, 30, 0.6, 120, 0.00, 0),
                                                  (1.00, 0, 1.0, 190, 0.10, 0), (1.04, 0, 1.0, 212, 0.34, 0.12),
                                                  (1.06, 0, 1.0, 216, 0.55, 0.72)]:
            im = pool(rx, rx * 0.2) if rx else np.zeros((W, W, 4))
            order = sorted(range(len(chunks)), key=lambda n: chunks[n][1][1])
            for n in order:
                pic, c, below = chunks[n]
                lie = FY + 6 - below * 0.8 - (n % 3) * 9
                x = FX + (c[0] - mid[0]) * (1 - spread) + rest[n] * spread
                y = (FY + (c[1] - BODY_FOOT[1])) * (1 - fall) + lie * fall - hop * (1 + (n % 3) * 0.5)
                turn = (rest[n] / 260) * spread
                squash = 1 - 0.35 * max(0.0, cool - 0.1)
                im = over(im, place(pic, c, (x, y), 1.0, squash, turn))
            if cool:
                im = tint(im, (44, 28, 32), cool)
            life = 1 - min(1.0, fall * 0.55 + cool)
            if life > 0.05:
                for k, (pic, foot, (ox, _)) in enumerate(self.flames):
                    at = (FX + ox * 2.1 - 70 + 40 * k, FY - 40 - 70 * (1 - fall) - 14 * k)
                    im = over(im, place(pic, foot, at, life, life, wave=8, phase=spread + k / 3))
            if fall >= 1:
                im = over(im, drops([(FX - 150, FY - 100 - 260 * cool, 11), (FX + 40, FY - 130 - 300 * cool, 9),
                                     (FX + 165, FY - 90 - 240 * cool, 10)]))
            out.append(dissolve(im, gone) if gone else im)
        return out


_field = ndi.gaussian_filter(np.random.default_rng(3).random((W, W)), W / 110)
NOISE = _field.ravel().argsort().argsort().reshape(W, W) / (W * W)


def dissolve(im, t):
    return im * (NOISE > t)[..., None]


def cell(im):
    """A working canvas -> one sheet cell."""
    a = np.clip(im, 0, 1)
    out = Image.fromarray((a * 255).round().astype(np.uint8), "RGBa")
    return out.resize((CELL, CELL), Image.LANCZOS).convert("RGBA")


def build(src, out_path):
    slime = Slime(src)
    rows = [slime.idle(), slime.attack(), slime.hurt(), slime.death()]
    sheet = Image.new("RGBA", (CELL * 8, CELL * 4))
    for r, frames in enumerate(rows):
        for c, f in enumerate(frames):
            small = cell(f)
            box = small.getchannel("A").point(lambda a: 255 if a > 110 else 0).getbbox()
            if box and (box[0] < 1 or box[1] < 1 or box[2] > CELL - 1 or box[3] > CELL - 1):
                print("touches the edge:", r, c, box)
            sheet.paste(small, (c * CELL, r * CELL))
    sheet.save(out_path, optimize=True)
    prev = Image.new("RGBA", sheet.size, (96, 104, 120, 255))
    prev.alpha_composite(sheet)
    prev.convert("RGB").save(src / "sheet-preview.png")
    print("slime-lava cell", CELL, "->", out_path)
