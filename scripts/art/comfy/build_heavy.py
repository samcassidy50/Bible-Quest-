"""Build foes' charging and heavy-attack sheets from the poses heavy_poses.py drew.

    python build_heavy.py [name…]     (ComfyUI's embedded Python: numpy, scipy; WIP=<dir> as there)

Writes src/assets/foes/<name>-heavy.webp: 8 columns, three rows (four for a foe that charges), the foe's own cell with 40px of room
added at each side, 64px above and 16px below (`heavy()` in FoeSprite.ts):
  row 0, charge: 0-3 gather strength once, 4-7 loop while the foe waits for its next turn
  row 1, heavy:  0 crouch, 1 rear up, 2-4 the attack, 5 easing off, 6-7 spent
  row 2, hurt:   struck while charged: 0-1 knocked back, 2-5 shaking as its light sputters, 6-7 it flares up again
  row 3, run:    only for a foe that charges head down: 0-5 the six steps of its run
Every frame is one of the foe's drawn poses, squashed, stretched and shaken in code, with a glow
round it and motes rising (or lightning crawling) over it. The bolt, blast, wind or splash itself is
drawn by the game (src/scenes/fx/heavyFx.ts). Also writes <WIP>/<name>-heavy/sheet-preview.png."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charge_poses import RUN, charge_frames  # noqa: E402
from heavy_poses import FOES, ROOT, WIP  # noqa: E402

SIDE, TOP, EXTRA = 40, 64, 80
SS = 2                                                   # working px per sheet px

GOLD, EMBER, VIOLET, AQUA, WIND = (255, 196, 60), (255, 120, 30), (170, 80, 255), (70, 205, 255), (170, 230, 255)
# name -> glow colour, sparks ("arcs" of lightning or rising "motes"), poses for frames 2-5 of the attack
LOOKS = {
    "rock-rhino": (EMBER, "motes", ("run0", "run1", "hit", "hit")),
    "grain-scarab": (GOLD, "motes", ("run0", "run1", "hit", "hit")),
    "wave": (AQUA, "motes", ("mid", "charge", "roar", "roar")),
    "deluge": (AQUA, "motes", ("mid", "charge", "roar", "roar")),
    "viper": (EMBER, "motes", ("roar",) * 4),
    "fire-spirit": (EMBER, "motes", ("roar",) * 4),
    "shade-wisp": (VIOLET, "motes", ("roar",) * 4),
    "surf-wisp": (AQUA, "motes", ("roar",) * 4),
    "slime-lava": (EMBER, "motes", ("roar",) * 4),
    "whirlwind": (GOLD, "arcs", ("roar",) * 4),
    "storm-wisp": (GOLD, "arcs", ("roar",) * 4),
    "squall": (WIND, "motes", ("roar",) * 4),
    "gust": (WIND, "motes", ("roar",) * 4),
    "wind-wisp": (WIND, "motes", ("roar",) * 4),
}


def cut(path, size):
    """A drawn pose on its flat background -> RGBA with soft, colour-unmixed edges, `size` px square."""
    src = Image.open(path).convert("RGB")
    a = np.asarray(src).astype(float)
    m = np.asarray(src.filter(ImageFilter.MedianFilter(5))).astype(float)
    border = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    bg = np.median(border, 0)
    dist = np.sqrt(((m - bg) ** 2).sum(2))
    alpha = np.clip((dist - 16) / 34, 0, 1)
    lab, n = ndi.label(alpha < 1)
    ids = np.arange(1, n + 1)
    edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    pockets = ids[ndi.sum(dist < 10, lab, ids) > 120]     # real background shut in by the body
    alpha = np.where(np.isin(lab, np.concatenate([edge[edge > 0], pockets])), alpha, 1.0)
    # a ground shadow is the background colour, only darker, along the feet
    k = np.clip((m * bg).sum(2) / (bg * bg).sum(), 0, 1)
    shadow = (np.sqrt(((m - k[..., None] * bg) ** 2).sum(2)) < 14) & (k > 0.55)
    solid = np.nonzero((alpha > 0.5) & ~shadow)[0].max()
    shadow[:solid - 80] = False
    lab, _ = ndi.label(shadow | (alpha < 0.05))
    out = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    alpha = np.where(shadow & np.isin(lab, out[out > 0]), 0, alpha)
    lab, n = ndi.label(alpha > 0.15)
    ids = np.arange(1, n + 1)
    alpha = alpha * np.isin(lab, ids[ndi.sum(alpha, lab, ids) > 150])
    rgb = np.clip((a - (1 - alpha[..., None]) * bg) / np.maximum(alpha, 1e-3)[..., None], 0, 255)
    im = Image.fromarray(np.dstack([rgb, alpha * 255]).round().astype(np.uint8), "RGBA")
    return im.convert("RGBa").resize((size, size), Image.LANCZOS).convert("RGBA")


def box(im):
    return im.getchannel("A").point(lambda v: 255 if v > 110 else 0).getbbox()


def core(im):
    """The solid middle of a body, past thin parts (a horn, flames, dust) that change between poses."""
    a = np.asarray(im)[..., 3] > 110
    rows = np.nonzero(a.sum(1) > 0.10 * a.sum(1).max())[0]
    cols = np.nonzero(a.sum(0) > 0.45 * a.sum(0).max())[0]
    return cols[0], rows[0], cols[-1] + 1, rows[-1] + 1


def lone(im):
    """Only the body: dust kicked up behind it goes (the game draws its own)."""
    a = np.asarray(im).copy()
    lab, n = ndi.label(a[..., 3] > 40)
    sizes = ndi.sum(np.ones_like(lab), lab, range(1, n + 1))
    a[ndi.binary_dilation(~np.isin(lab, [0, 1 + int(np.argmax(sizes))]), iterations=3)] = 0
    return Image.fromarray(a, "RGBA")


def within(im, outline, room=7):
    """Clears anything further than `room` px outside another pose: specks the model left behind."""
    a = np.asarray(im).copy()
    a[~ndi.binary_dilation(np.asarray(outline)[..., 3] > 110, iterations=room * SS)] = 0
    return Image.fromarray(a, "RGBA")


class Foe:
    def __init__(self, name):
        self.name, self.dir = name, WIP / f"{name}-heavy"
        self.glow, self.sparks, self.attack = LOOKS[name]
        sheet = Image.open(ROOT / f"src/assets/foes/{name}-smooth.png").convert("RGBA")
        self.base = sheet.height // 4
        self.cell = self.base + EXTRA
        self.W = self.cell * SS
        calm = sheet.crop((0, 0, self.base, self.base)).convert("RGBa").resize((self.base * SS,) * 2, Image.LANCZOS).convert("RGBA")
        self.poses = {"calm": self.seat(calm)}
        if "glow" in FOES[name][2]:
            self.pose_charge(calm)
            return
        for pose in FOES[name][2]:
            drawn = cut(self.dir / f"{pose}.png", self.base * SS)
            made_from = cut(self.dir / f"src-{pose}.png", self.base * SS)
            fitted = self.match(pose, drawn, made_from)
            if pose == "charge":
                charged = fitted
            self.poses[pose] = self.seat(fitted)
        # drawn from the charging pose, so it is matched to that pose as it ended up
        hurt = self.match("hurt", cut(self.dir / "hurt.png", self.base * SS), charged)
        self.poses["hurt"] = self.seat(within(hurt, charged))

    def pose_charge(self, calm):
        """Every pose of a foe that charges head down, from its one lit-up drawing (glow.png), moved as
        smooth_redraw.py moved the plain one onto the sheet."""
        plain = cut(ROOT / f"art/foe-wip/{self.name}-qwen/idle-0.png", 1024)
        glow = cut(self.dir / "glow.png", 1024)               # must line up with idle-0.png
        b, g = box(plain), box(calm)
        k = math.sqrt((g[2] - g[0]) * (g[3] - g[1]) / ((b[2] - b[0]) * (b[3] - b[1])))
        ox, oy = (g[0] + g[2]) / 2 - k * (b[0] + b[2]) / 2, g[3] - k * b[3]
        posed = {i: im.convert("RGBa").transform(calm.size, Image.AFFINE, (1 / k, 0, -ox / k, 0, 1 / k, -oy / k),
                                                 Image.BICUBIC).convert("RGBA")
                 for i, im in charge_frames(self.name, glow, dusty=False).items()}
        names = {"charge": 2, "hit": 5, **{f"run{n}": i for n, i in enumerate(RUN)}}
        self.poses.update({pose: self.seat(posed[i]) for pose, i in names.items()})
        flat = Image.new("RGBA", calm.size, FOES[self.name][0] + (255,))
        flat.alpha_composite(posed[2])
        flat.convert("RGB").resize((1024, 1024), Image.LANCZOS).save(self.dir / "src-hurt.png")
        struck = posed[2]
        if (self.dir / "hurt.png").exists():
            struck = within(self.match("hurt", cut(self.dir / "hurt.png", self.base * SS), posed[2]), posed[2])
        else:
            print(f"  {self.name}: no hurt.png yet; draw it with heavy_poses.py render, then build again")
        self.poses["hurt"] = self.seat(struck)

    def match(self, pose, drawn, source):
        """Undoes any growth or drift the model added, so poses join up with the ordinary sheet."""
        b, s = core(drawn), core(source)
        k = math.sqrt((s[2] - s[0]) * (s[3] - s[1]) / ((b[2] - b[0]) * (b[3] - b[1])))
        if abs(k - 1) < 0.01 and abs(b[3] - s[3]) < 3 and abs(b[0] + b[2] - s[0] - s[2]) < 6:
            return drawn
        k = min(1.12, max(0.88, k))
        print(f"  {self.name} {pose}: resized {k:.3f}, moved {s[0] - b[0]},{s[3] - b[3]}")
        cx, by, gx, gy = (b[0] + b[2]) / 2, b[3], (s[0] + s[2]) / 2, s[3]
        return drawn.convert("RGBa").transform(drawn.size, Image.AFFINE, (1 / k, 0, cx - gx / k, 0, 1 / k, by - gy / k), Image.BICUBIC).convert("RGBA")

    def seat(self, im):
        out = Image.new("RGBA", (self.W, self.W))
        out.paste(im, (SIDE * SS, TOP * SS))
        return out

    def frame(self, pose, sx=1.0, sy=1.0, dx=0, dy=0, lean=0.0, glow=0.0, bright=0.0, sparks=0, seed=0):
        """A pose scaled about its foot, moved (sheet px) and leaned (toward the hero: positive)."""
        im = self.poses[pose]
        b = box(im)
        ax, ay = (b[0] + b[2]) / 2, b[3]
        ox, oy = ax + dx * SS, ay + dy * SS
        # x_src = ax + (x - ox) / sx + lean * (oy - y), y_src = ay + (y - oy) / sy
        im = im.convert("RGBa").transform(
            (self.W, self.W), Image.AFFINE,
            (1 / sx, -lean, ax - ox / sx + lean * oy, 0, 1 / sy, ay - oy / sy), Image.BICUBIC).convert("RGBA")
        if bright:
            a = np.asarray(im).astype(float)
            lum = a[..., :3].max(2, keepdims=True) / 255
            a[..., :3] += (255 - a[..., :3]) * bright * lum ** 2 * (np.array(self.glow) / 255)
            im = Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")
        out = Image.new("RGBA", im.size)
        if glow:
            alpha = im.getchannel("A")
            for radius, k in ((13, 0.85), (5, 0.9)):
                halo = alpha.filter(ImageFilter.GaussianBlur(radius * SS / 2)).point(lambda v, k=k: min(255, int(v * k * glow * 1.4)))
                out.alpha_composite(Image.merge("RGBA", [Image.new("L", im.size, c) for c in self.glow] + [halo]))
        out.alpha_composite(im)
        if sparks:
            (self.arcs if self.sparks == "arcs" else self.motes)(out, box(im), sparks, seed)
        return out

    def light(self, out, draw):
        """Draws bright shapes with a coloured glow: `draw(d, grow)` paints them `grow` px fatter."""
        wide, core = Image.new("L", out.size), Image.new("L", out.size)
        draw(ImageDraw.Draw(wide), 3 * SS)
        draw(ImageDraw.Draw(core), 0)
        soft = wide.filter(ImageFilter.GaussianBlur(2.5 * SS))
        pale = tuple(int(c + (255 - c) * 0.8) for c in self.glow)
        for colour, mask in ((self.glow, soft), (pale, core.filter(ImageFilter.GaussianBlur(0.4 * SS)))):
            out.alpha_composite(Image.merge("RGBA", [Image.new("L", out.size, c) for c in colour] + [mask]))

    def motes(self, out, b, count, seed):
        rng = np.random.default_rng(seed)
        spots = []
        for i in range(count):
            u, v = (i + rng.uniform(0, 1)) / count, rng.uniform(-0.12, 0.95)
            spots.append((b[0] + (b[2] - b[0]) * u, b[1] + (b[3] - b[1]) * v, rng.uniform(1.0, 2.6) * SS))

        def draw(d, grow):
            for x, y, r in spots:
                r += grow * 0.6
                d.ellipse([x - r, y - r * 1.5, x + r, y + r * 1.5], fill=255)
        self.light(out, draw)

    def arcs(self, out, b, count, seed):
        rng = np.random.default_rng(seed)
        cx, cy, rx, ry = (b[0] + b[2]) / 2, b[1] + (b[3] - b[1]) * 0.42, (b[2] - b[0]) / 2, (b[3] - b[1]) * 0.42
        lines = []
        for i in range(count):
            a = -math.pi * 1.15 + 1.3 * math.pi * (i + rng.uniform(0.1, 0.9)) / count
            x, y = cx + math.cos(a) * rx * 0.55, cy + math.sin(a) * ry * 0.6
            pts, length = [(x, y)], rng.uniform(0.35, 0.6) * rx
            for _ in range(5):
                t = a + rng.uniform(-0.85, 0.85)
                x, y = x + math.cos(t) * length / 5, y + math.sin(t) * length / 5
                pts.append((x, y))
            lines.append(pts)

        def draw(d, grow):
            for pts in lines:
                for j in range(len(pts) - 1):
                    d.line(pts[j:j + 2], 255, max(1, round((2.6 - 0.35 * j) * SS + grow * 0.7)))
        self.light(out, draw)

    def rows(self):
        n = 9 if self.sparks == "motes" else 6
        f = self.frame
        charge = [
            f("calm", 1.06, 0.90, glow=0.2),
            f("charge", 0.97, 1.04, glow=0.45, bright=0.1, sparks=n // 2, seed=1),
            f("charge", 1.04, 1.06, dx=-1, glow=0.7, bright=0.25, sparks=n, seed=2),
            f("charge", 1.11, 1.11, glow=1.0, bright=0.5, sparks=n + 4, seed=3),
            f("charge", 1.06, 1.06, dx=-1, glow=0.7, bright=0.2, sparks=n, seed=4),
            f("charge", 1.07, 1.08, dx=1, glow=0.85, bright=0.3, sparks=n, seed=5),
            f("charge", 1.06, 1.07, dx=-1, glow=0.72, bright=0.22, sparks=n, seed=6),
            f("charge", 1.07, 1.05, dx=1, glow=0.88, bright=0.32, sparks=n, seed=7),
        ]
        a = self.attack
        heavy = [
            f("charge", 1.12, 0.90, dx=2, glow=0.9, bright=0.3, sparks=n, seed=11),
            f("charge", 0.99, 1.12, dx=5, lean=-0.10, glow=1.0, bright=0.45, sparks=n + 4, seed=12),
            f(a[0], 1.08, 1.03, dx=-5, lean=0.08, glow=0.95, bright=0.3, sparks=n + 2, seed=13),
            f(a[1], 1.05, 1.06, dx=-3, lean=0.06, glow=0.85, bright=0.2, sparks=n, seed=14),
            f(a[2], 1.08, 1.02, dx=-5, lean=0.08, glow=0.9, bright=0.3, sparks=n, seed=15),
            f(a[3], 1.03, 1.0, dx=-2, glow=0.4, sparks=n // 2, seed=16),
            f("calm", 1.05, 0.90),
            f("calm", 0.99, 0.98),
        ]
        hurt = [
            f("hurt", 1.10, 0.90, dx=8, lean=-0.12, glow=1.0, bright=0.7),
            f("hurt", 0.96, 1.05, dx=12, lean=-0.17, glow=0.55, bright=0.2, sparks=n + 6, seed=21),
            f("hurt", 1.05, 0.97, dx=7, lean=-0.10, glow=0.2),
            f("hurt", 1.02, 1.00, dx=10, lean=-0.09, glow=0.4, sparks=n // 2, seed=22),
            f("hurt", 1.05, 0.98, dx=5, lean=-0.05, glow=0.25),
            f("hurt", 1.04, 1.02, dx=6, lean=-0.03, glow=0.5, sparks=n // 2, seed=23),
            f("charge", 1.08, 0.98, dx=2, glow=0.7, bright=0.15, sparks=n, seed=24),
            f("charge", 1.07, 1.10, glow=0.95, bright=0.4, sparks=n + 2, seed=25),
        ]
        if "run0" not in self.poses:
            return charge, heavy, hurt
        run = [f(f"run{i}", 1.05, 1.03, dx=-4, glow=0.9, bright=0.25 + 0.08 * (i % 2), sparks=n, seed=31 + i)
               for i in range(len(RUN))]
        return charge, heavy, hurt, run

    def build(self):
        c = self.cell
        rows = self.rows()
        sheet = Image.new("RGBA", (c * 8, c * len(rows)))
        for r, frames in enumerate(rows):
            for i, fr in enumerate(frames):
                small = fr.convert("RGBa").resize((c, c), Image.BOX).convert("RGBA")
                a = np.asarray(small)[..., 3]
                if max(a[[0, -1]].max(), a[:, [0, -1]].max()) > 60:
                    print(f"  WARNING {self.name} row {r} frame {i} touches the edge of its cell")
                sheet.paste(small, (i * c, r * c))
        dest = ROOT / f"src/assets/foes/{self.name}-heavy.webp"
        sheet.save(dest, quality=90, alpha_quality=100, method=6)
        prev = Image.new("RGBA", sheet.size, (96, 108, 132, 255))
        prev.alpha_composite(sheet)
        prev.save(self.dir / "sheet-preview.png")
        print(f"{self.name}: cell {c}, {dest.stat().st_size // 1024} KB", flush=True)


for foe in sys.argv[1:] or LOOKS:
    Foe(foe).build()
