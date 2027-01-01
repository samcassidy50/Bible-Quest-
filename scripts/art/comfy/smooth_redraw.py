"""Redraw an existing foe sheet smooth with Qwen-Image-Edit, keeping its character and poses.

    python smooth_redraw.py guide  <name…>      (ComfyUI's embedded Python: numpy)
    python smooth_redraw.py render <name…>      (needs ComfyUI on :8188; skips frames already drawn)
    python smooth_redraw.py build  <name…>      (ComfyUI's embedded Python: numpy, scipy)

The guide is the foe's old pixel sheet in art/foe-guides/, upscaled and softened, laid out like the painted foes
(idle 8, attack 8, hurt 4, death 8). Qwen redraws only the frames a foe needs (FOES below); `build`
makes the rest in code from those and from the guide's motion, and writes
src/assets/foes/<name>-smooth.png at 2 sheet pixels per painted pixel (`smooth()` in FoeSprite.ts).
Work files are in art/foe-wip/<name>-qwen/. Extra words for one frame go in its notes.json
({"attack": {"4": "…"}}); delete a frame's PNG to draw it again, with SEED=<n> for another try."""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[3]
FOE_DIR = ROOT / "src/assets/foes"
GUIDES = ROOT / "art/foe-guides"
ROWS = ["idle", "attack", "hurt", "death"]
COUNTS = [8, 8, 4, 8]
QCELL = 512          # guide cell Qwen reads
DETAIL = 2           # sheet pixels per painted pixel (as the thunder cloud; every sheet is loaded at boot)
GREY, PINK = (180, 179, 182), (206, 140, 186)


def foe(desc, *, bg=GREY, idle=(0,), attack=(1, 2, 3, 4, 5, 6), hurt=(), death=(), sway=0,
        cell=128, feet=(64, 120), factor=1.0, pick=None, blur=None, match=False, still=False, bubbles=None, bone=None):
    """cell/feet/factor/pick describe a sheet that is not in the painted layout: its cell size and
    feet, painted pixels per native pixel, and which of its frames fill the attack/death rows. still: idle breathes up and down only, for a foe
    whose tongue, arm or tail widens the old frames (copying that width would stretch the whole body).
    bubbles: build the whole idle from the drawn idle 0 alone (see bubbling()).
    bone: how much of its width a beige bone sticks out past the back of the body (see poke_bone())."""
    return dict(desc=desc, bg=bg, frames={"idle": idle, "attack": attack, "hurt": hurt, "death": death},
                sway=sway, cell=cell, feet=feet, factor=factor, pick=pick or {}, blur=blur, match=match, still=still, bubbles=bubbles, bone=bone)


FOES = {
    "viper": foe("a coiled green cobra with dark red bands, a golden belly and red eyes"),
    "hissling": foe("a small coiled green snake with a yellow belly and yellow eyes", still=True),
    "deluge": foe("a great curling blue wave come alive, with white foam bubbles and two angry yellow eyes", sway=2),
    "wave": foe("a curling blue ocean wave come alive, with white foam and two angry yellow eyes", sway=2),
    "whirlwind": foe("a dark blue-purple tornado with a puffy storm cloud on top, angry yellow eyes and a small mouth", bg=PINK, sway=2),
    "gust": foe("a little pale blue-white whirlwind come alive, with a grumpy face", bg=PINK, sway=2, still=True),
    "grabsack": foe("a greedy living coin pouch made of brown cloth, full of gold coins at the top, with two grabbing arms, "
                    "yellow eyes and a sly grin", hurt=(1,), death=(1, 2)),
    # these two charge head down: their attack frames are posed in code (charge_poses.py)
    "rock-rhino": foe("a heavy rhinoceros made of grey stone blocks with a pale horn", bg=PINK, attack=()),
    "stone-golem": foe("a hulking golem made of rounded grey boulders, seen from the side, with small glowing yellow eyes, "
                       "a big raised stone fist in front and thick stone legs", bg=PINK, still=True),
    "grain-scarab": foe("a big golden beetle whose shell is made of rows of grain kernels, with small horns and six legs",
                        attack=()),
    "famine-cow": foe("a gaunt, bony, starving brown cow with visible ribs, crooked pale horns and dull yellow eyes",
                      match=True, still=True),
    "pecking-crow": foe("a ragged black crow with a big orange beak and pale yellow eyes, flying", idle=(0, 2, 4, 6),
                        hurt=(1,), death=(2,)),
    "empty-basket": foe("a grumpy living woven wicker basket with a lid, big white eyes, a toothy mouth and small arms",
                        hurt=(1,), death=(2,)),
    "slime-blue": foe("a small round blue slime blob with exactly one round pink eye", cell=64, feet=(33.5, 40), factor=2.0,
                      pick={"idle": (0, 0, 1, 2, 3, 3, 4, 5), "attack": (0, 2, 3, 4, 5, 6, 8, 10),
                            "death": (0, 1, 2, 3, 4, 6, 8, 9)}, death=(2, 4, 6), bone=0.6,
                      # measured on idle-0.png: re-measure if that frame is drawn again
                      bubbles={"seam": [(540, 648), (553, 653), (563, 660), (570, 667), (578, 675)],
                               "root": (561, 661), "free": [(578, 597, 44), (633, 641, 30)]}),
    "slime-lava": foe("a small round slime of dark cracked rock with glowing orange lava in the cracks and little flames",
                      cell=256, feet=(134, 160), factor=0.5, blur=5.0,
                      pick={"idle": (0, 0, 1, 2, 3, 3, 4, 5), "attack": (0, 1, 3, 4, 5, 6, 7, 8),
                            "death": (0, 1, 2, 3, 4, 6, 8, 9)}, idle=(0, 2, 5), death=(2, 4, 6)),
    "thorn-plant": foe("a small creature with a dark round body, tiny pale eyes, little feet and a crown "
                       "of spiky purple leaves", cell=128, feet=(64, 129),
                       pick={"idle": (0, 0, 1, 2, 2, 3, 4, 4), "attack": (0, 1, 1, 2, 3, 4, 5, 5),
                             "hurt": (0, 1, 2, 2), "death": (0, 0, 0, 1, 1, 1, 1, 1)},
                       idle=(0, 2, 5), attack=(1, 3, 4, 5, 6), hurt=(1,), death=(3,)),
    "fire-spirit": foe("a little living flame with angry eyes and a jagged zigzag grin", cell=128, feet=(64, 101),
                       factor=4 / 3, pick={"idle": (0, 1, 1, 2, 3, 4, 4, 5), "attack": (0, 3, 5, 6, 8, 10, 12, 13),
                                           "death": (0, 1, 1, 2, 2, 3, 3, 4)},
                       idle=(0, 2, 4), death=(2,)),
}


def work(name):
    return ROOT / f"art/foe-wip/{name}-qwen"


def layout(name):
    path = work(name) / "layout.json"
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- guide

def source_frames(name):
    """The pixel sheet as the painted layout's rows, each frame with its place relative to the feet."""
    spec = FOES[name]
    sheet = Image.open(GUIDES / f"{name}.png").convert("RGBA")
    c = spec["cell"]
    rows = []
    for r, state in enumerate(ROWS):
        n = COUNTS[r]
        have = [i for i in range(sheet.width // c) if sheet.crop((i * c, r * c, (i + 1) * c, (r + 1) * c)).getbbox()]
        pick = spec["pick"].get(state) or tuple(have[min(len(have) - 1, i * len(have) // n)] for i in range(n))
        rows.append([sheet.crop((i * c, r * c, (i + 1) * c, (r + 1) * c)) for i in pick])
    return rows


def guide(name):
    spec = FOES[name]
    rows = source_frames(name)
    k, (fx, fy) = spec["factor"], spec["feet"]
    # the window, in painted pixels around the feet, that holds every frame
    half, up, down = 64.0, 120.0, 8.0
    for row in rows:
        for f in row:
            box = f.getbbox()
            if box:
                half = max(half, (fx - box[0]) * k + 4, (box[2] - fx) * k + 4)
                up = max(up, (fy - box[1]) * k + 4)
                down = max(down, (box[3] - fy) * k + 2)
    w = int(math.ceil(max(2 * half, up + down) / 8) * 8)
    feet = (w // 2, w - int(math.ceil(down)))
    s = QCELL / w                                    # guide pixels per painted pixel
    out = Image.new("RGBA", (QCELL * 8, QCELL * 4))
    for r, row in enumerate(rows):
        for i, f in enumerate(row):
            z = k * s
            big = f.resize((round(f.width * z), round(f.height * z)), Image.NEAREST)
            cell = Image.new("RGBA", (QCELL, QCELL))
            at = (round(feet[0] * s - fx * z), round(feet[1] * s - fy * z))
            cell.paste(big, at, big)
            # blur premultiplied, to hide the pixel blocks without a dark fringe
            cell = cell.convert("RGBa").filter(ImageFilter.GaussianBlur(spec["blur"] or max(1.8, 0.75 * z))).convert("RGBA")
            out.paste(cell, (i * QCELL, r * QCELL))
    d = work(name)
    d.mkdir(parents=True, exist_ok=True)
    out.save(d / "guide.png")
    (d / "layout.json").write_text(json.dumps({"window": w, "feet": feet}) + "\n", encoding="utf-8")
    print(name, "window", w, "feet", feet)


# ---------------------------------------------------------------- render

def prompt(name):
    spec = FOES[name]
    colour = "grey" if spec["bg"] == GREY else "pink"
    return (f"This is a blurry, blocky picture of {spec['desc']}: a monster in a 2D fantasy game. Redraw it as a clean, "
            "smooth, hand-painted game sprite with crisp dark outlines and soft cel shading. Copy the picture exactly: "
            "same pose, size, position, silhouette, colours, face and facing direction. Do not add anything that is not "
            f"in the picture, and do not leave anything out. It is not pixel art: draw smooth flowing curves, no square pixels, "
            "no stair-step edges. Plain flat {colour} background, no text, no ground shadow.")


def render(name, rows):
    d = work(name)
    notes = d / "notes.json"
    (d / "prompt.txt").write_text(prompt(name) + "\n", encoding="utf-8")
    for state in rows:
        for i in FOES[name]["frames"][state]:
            if (d / f"{state}-{i}.png").exists():
                continue
            env = dict(os.environ, CELL=str(QCELL), START=str(i), BG=",".join(map(str, FOES[name]["bg"])))
            if notes.exists():
                env["NOTES"] = str(notes)
            subprocess.run([sys.executable, str(Path(__file__).with_name("gen_qwen_edit.py")), str(d / "guide.png"), str(d),
                            str(ROWS.index(state)), "1", os.environ.get("SEED", "7"), prompt(name)], env=env, check=True)


# ---------------------------------------------------------------- bubbles

def bubbling(src, parts):
    """A drawn frame with bubbles budding on a stalk, taken apart on its flat background: the body with
    the stalk cut off along `seam` and its outline closed, the stalk's cluster on its own, and each
    bubble of `free` (x, y, outer radius) as a whole ringed circle. All in the drawing's pixels."""
    im = Image.open(src).convert("RGB")
    w, h = im.size
    bg = im.getpixel((8, 8))
    ink = (45, 24, 70)

    def mask(draw):
        m = Image.new("L", (w * 4, h * 4))
        draw(ImageDraw.Draw(m), lambda pts: [(x * 4, y * 4) for x, y in pts])
        return m.resize((w, h), Image.LANCZOS)

    def above(drop):
        seam = [(x, y + drop) for x, y in parts["seam"]]
        (x0, y0), (x1, y1) = seam[0], seam[-1]
        return mask(lambda d, up: d.polygon(
            up([(x0 - 30, 0), (x0 - 30, y0 - 30), *seam, (w, y1), (w, 0)]), fill=255))

    flat = Image.new("RGB", (w, h), bg)
    body = Image.composite(flat, im, above(0))
    body.paste(ink, mask=mask(lambda d, up: d.line(up(parts["seam"]), fill=255, width=40, joint="curve")))
    cluster = Image.composite(im, flat, above(7))
    free = []
    for x, y, r in parts["free"]:
        disc = lambda rad: mask(lambda d, up: d.ellipse(up([(x - rad, y - rad), (x + rad, y + rad)]), fill=255))
        one = Image.composite(Image.new("RGB", (w, h), ink), flat, disc(r))
        free.append(Image.composite(im, one, disc(r - 9)))
    return body, cluster, free


# ---------------------------------------------------------------- the gust's blast of wind

GUST_PAD = 56   # sheet pixels added round every gust cell, so the blast has room
# attack frame -> (how far the tip is ahead of the feet in sheet pixels, thickness at the body)
GUST_BLAST = {2: (80, 24), 3: (140, 36), 4: (172, 42), 5: (132, 30), 6: (92, 18)}


def gust_blast(frames):
    """Pad the gust's cells and draw its blast behind the body, replacing Qwen's thin wisp."""
    pad, ss = GUST_PAD, 4
    for row in frames:
        for i, f in enumerate(row):
            out = Image.new("RGBA", (f.width + 2 * pad, f.height + 2 * pad))
            out.paste(f, (pad, pad))
            row[i] = out
    import numpy as np
    from scipy import ndimage as ndi

    disk = np.hypot(*np.mgrid[-6:7, -6:7]) <= 6.2
    for i in (3, 4):                                          # the old wisp: only what is thin, left of the body
        a = np.asarray(frames[1][i]).copy()
        solid = a[..., 3] > 40
        thin = solid & ~ndi.binary_dilation(ndi.binary_opening(solid, disk), iterations=2)
        thin[:pad + 140] = thin[pad + 180:] = False
        thin[:, pad + 70:] = False
        a[thin] = 0
        frames[1][i] = Image.fromarray(a, "RGBA")
    for i, (ahead, thick) in GUST_BLAST.items():
        body = frames[1][i]
        root, tip, y = pad + 104, pad + 128 - ahead, pad + 160
        layer = Image.new("RGBA", (body.width * ss, body.height * ss))
        draw = ImageDraw.Draw(layer)

        def ribbon(dy, width, length, colour, edge):
            """A wavy band from the body forward, tapering to a round tip."""
            for grow, fill in ((edge, (30, 28, 72, 255)), (0, colour)):
                for k in range(161):
                    t = k / 160
                    x = root + (tip - root) * length * t
                    cy = y + dy * (0.4 + 0.6 * t) + thick * 0.22 * math.sin(math.tau * (1.25 * t + i / 8))
                    r = width * (1 - 0.72 * t) / 2 + grow
                    draw.ellipse([(x - r) * ss, (cy - r) * ss, (x + r) * ss, (cy + r) * ss], fill=fill)

        ribbon(-thick * 0.55, thick * 0.36, 0.72, (146, 162, 208, 255), 2.5)
        ribbon(thick * 0.6, thick * 0.34, 0.62, (146, 162, 208, 255), 2.5)
        ribbon(0, thick, 1.0, (178, 193, 232, 255), 3)
        ribbon(-thick * 0.12, thick * 0.3, 0.86, (232, 238, 255, 255), 0)
        blast = layer.resize(body.size, Image.LANCZOS)
        blast.alpha_composite(body)
        frames[1][i] = blast


# ---------------------------------------------------------------- bone

def poke_bone(im, out_by):
    """A sheet cell whose beige bone lies flat on the body -> the bone pushed back (right) until `out_by`
    of its width sticks out of the side, the rest showing faintly through the jelly. Cells with no bone
    come back unchanged."""
    import numpy as np
    from scipy import ndimage as ndi

    a = np.asarray(im).astype(float)
    r, g, b, alpha = np.moveaxis(a, 2, 0)
    lab, n = ndi.label((alpha > 200) & (r > 110) & (r >= b) & (g >= b - 12))
    if not n:
        return im
    sizes = ndi.sum(np.ones_like(r), lab, np.arange(1, n + 1))
    if sizes.max() < 25:
        return im
    core = ndi.binary_fill_holes(lab == 1 + sizes.argmax())
    bone = ndi.binary_dilation(core, iterations=3) & (alpha > 110)          # with its outline
    # paint over where it lay with the nearest jelly, smoothed
    hole = ndi.binary_dilation(bone, iterations=2) & (alpha > 8)
    ink = r + g + b < 260
    _, (iy, ix) = ndi.distance_transform_edt(hole | ink | (alpha < 250), return_indices=True)
    body = a.copy()
    body[hole, :3] = a[iy[hole], ix[hole], :3]
    soft = np.dstack([ndi.gaussian_filter(body[..., c], 2.5) for c in range(3)])
    body[hole, :3] = soft[hole]
    ys, xs = np.nonzero(bone)
    width = xs.max() - xs.min() + 1
    edge = np.median([np.nonzero(alpha[y] > 110)[0].max() for y in np.unique(ys)])   # the body's back, at the bone
    dx = int(round(edge + out_by * width - xs.max()))
    moved = np.zeros_like(a)
    moved[ys, np.minimum(xs + dx, a.shape[1] - 1)] = a[ys, xs]
    on = moved[..., 3] / 255
    inside = body[..., 3] / 255
    # faint inside the jelly and behind its outline, solid outside
    total = on * (1 - inside) + inside
    mix = np.where(body[..., :3].sum(2) < 260, 0.0, 0.4) * on * inside
    rgb = body[..., :3] * (inside * 1.0 - mix)[..., None] + moved[..., :3] * (mix + on * (1 - inside))[..., None]
    rgb /= np.maximum(total, 1e-3)[..., None]
    return Image.fromarray(np.clip(np.dstack([rgb, total * 255]), 0, 255).round().astype(np.uint8), "RGBA")


# ---------------------------------------------------------------- build

def build(name):
    import numpy as np
    from scipy import ndimage as ndi

    spec, lay, d = FOES[name], layout(name), work(name)
    w, feet = lay["window"], lay["feet"]
    size = w * DETAIL
    gsheet = Image.open(d / "guide.png")

    def arr(im):
        return np.asarray(im).astype(float)

    def image(a):
        return Image.fromarray(np.clip(a, 0, 255).round().astype(np.uint8), "RGBA")

    def shrink(im):
        return im.convert("RGBa").resize((size, size), Image.LANCZOS).convert("RGBA")

    def guide_cell(state, i):
        r = ROWS.index(state)
        return shrink(gsheet.crop((i * QCELL, r * QCELL, (i + 1) * QCELL, (r + 1) * QCELL)))

    def box(im):
        return im.getchannel("A").point(lambda a: 255 if a > 110 else 0).getbbox()

    def cut(path, small=True):
        """A redrawn frame on a flat background -> a sheet cell with soft, colour-unmixed edges."""
        src = Image.open(path).convert("RGB")
        a, m = arr(src), arr(src.filter(ImageFilter.MedianFilter(5)))
        border = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)])
        bg = np.median(border, 0)
        dist = np.sqrt(((m - bg) ** 2).sum(2))
        alpha = np.clip((dist - 14) / 30, 0, 1)
        lab, n = ndi.label(alpha < 1)
        ids = np.arange(1, n + 1)
        edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
        pockets = ids[ndi.sum(dist < 9, lab, ids) > 500]       # real background shut in by the body
        alpha = np.where(np.isin(lab, np.concatenate([edge[edge > 0], pockets])), alpha, 1.0)
        # Qwen sometimes paints a ground shadow: the background colour, only darker, round the feet
        shade = np.clip((m * bg).sum(2) / (bg * bg).sum(), 0, 1)
        shadow = (np.sqrt(((m - shade[..., None] * bg) ** 2).sum(2)) < 12) & (shade > 0.6)
        low = np.nonzero((alpha > 0.5) & ~shadow)[0].max()
        shadow[:low - 70] = False
        lab, n = ndi.label(shadow | (alpha < 0.05))
        outside = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
        alpha = np.where(shadow & np.isin(lab, outside[outside > 0]), 0.0, alpha)
        lab, n = ndi.label(alpha > 0.15)
        ids = np.arange(1, n + 1)
        alpha = alpha * np.isin(lab, ids[ndi.sum(alpha, lab, ids) > 60])
        rgb = np.clip((a - (1 - alpha[..., None]) * bg) / np.maximum(alpha, 1e-3)[..., None], 0, 255)
        out = image(np.dstack([rgb, alpha * 255]))
        return shrink(out) if small else out

    def place(im, sx, sy, cx, bottom):
        """im's painted part scaled by (sx, sy), standing with its bottom centre at (cx, bottom)."""
        b = box(im)
        full = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
        if not b:
            return im
        part = im.crop(full)
        nw, nh = max(1, round(part.width * sx)), max(1, round(part.height * sy))
        part = part.convert("RGBa").resize((nw, nh), Image.LANCZOS).convert("RGBA")
        x = cx - ((b[0] + b[2]) / 2 - full[0]) * sx
        y = bottom - (b[3] - full[1]) * sy
        out = Image.new("RGBA", (size, size))
        out.paste(part, (round(x), round(y)))
        return out

    def fit(im, gim):
        """A redrawn frame held to its guide's size and place, so nothing grows or shrinks."""
        b, g = box(im), box(gim)
        if not b or not g:
            return im
        s = math.sqrt((g[2] - g[0]) * (g[3] - g[1]) / ((b[2] - b[0]) * (b[3] - b[1])))
        s = min(1.15, max(0.87, s))
        return place(im, s, s, (g[0] + g[2]) / 2, g[3])

    def follow(im, gfrom, gto, limit=0.12, still=False):
        """im moved and squashed the way the guide changes from frame gfrom to frame gto."""
        a, b, o = box(gfrom), box(gto), box(im)
        if not a or not b or not o:
            return im
        clamp = lambda v: min(1 + limit, max(1 - limit, v))
        sx, sy = clamp((b[2] - b[0]) / (a[2] - a[0])), clamp((b[3] - b[1]) / (a[3] - a[1]))
        shift = 0 if still else (b[0] + b[2] - a[0] - a[2]) / 2
        return place(im, 1 if still else sx, sy, (o[0] + o[2]) / 2 + shift, o[3] + b[3] - a[3])

    def sway(im, t):
        amp = spec["sway"] * DETAIL
        b = box(im)
        if not amp or not b:
            return im
        a = arr(im.convert("RGBa"))
        yy, xx = np.mgrid[0:size, 0:size].astype(float)
        lift = np.clip((b[3] - yy) / max(1, b[3] - b[1]), 0, 1)          # the foot stays put
        dx = amp * lift * np.sin(math.tau * (t + yy / (size * 0.35)))
        moved = np.dstack([ndi.map_coordinates(a[..., c], [yy, xx - dx], order=1) for c in range(4)])
        return Image.fromarray(np.clip(moved, 0, 255).astype(np.uint8), "RGBa").convert("RGBA")

    def white(im, k):
        a = arr(im).copy()
        a[..., :3] = a[..., :3] * (1 - k) + 255 * k
        return image(a)

    def dissolve(im, t):
        noise = arr_noise
        a = arr(im).copy()
        a[..., 3] = np.where(noise > t, a[..., 3], 0)
        return image(a)

    # soft-edged holes of even coverage: each pixel's rank in a blurred noise field
    field = ndi.gaussian_filter(np.random.default_rng(3).random((size, size)), size / 110)
    arr_noise = field.ravel().argsort().argsort().reshape(size, size) / (size * size)

    guides = {s: [guide_cell(s, i) for i in range(COUNTS[r])] for r, s in enumerate(ROWS)}
    drawn = {}
    for state, frames in spec["frames"].items():
        for i in frames:
            path = d / f"{state}-{i}.png"
            if not path.exists():
                sys.exit(f"missing {path}")
            drawn[state, i] = fit(cut(path), guides[state][i])
    if spec["bone"]:
        # not the splashes (death 4 and 6): their brown blobs pass for bone
        drawn = {key: im if key in (("death", 4), ("death", 6)) else poke_bone(im, spec["bone"]) for key, im in drawn.items()}
    idle0 = drawn["idle", 0]
    if spec["match"]:                       # a foe whose hide Qwen tints differently from frame to frame
        def tones(a):
            body = a[..., :3][(a[..., 3] > 200) & (a[..., :3].sum(2) > 150)]   # paint, not outlines
            return body.mean(0), body.std(0)

        mean0, std0 = tones(arr(idle0))
        for key, im in drawn.items():
            a = arr(im).copy()
            mean, std = tones(a)
            paint = a[..., :3].sum(2) > 150
            a[..., :3][paint] = (a[..., :3][paint] - mean) * std0 / std + mean0
            drawn[key] = image(a)

    def nearest(state, i):
        have = [j for j in spec["frames"][state]]
        return min(have, key=lambda j: (abs(j - i), j)) if have else None

    def bubble_idle():
        """Breathing (height only, feet still) while the drawn bubbles let go, rise and pop and a new
        pair buds from the stalk, back into the drawn pose."""
        source = d / "idle-0.png"
        parts = spec["bubbles"]
        body, cluster, free = bubbling(source, parts)
        for name_, img in [("body", body), ("cluster", cluster), ("big", free[0]), ("small", free[1])]:
            img.save(d / f"part-{name_}.png")
        body, cluster, *free = [cut(d / f"part-{n}.png") for n in ("body", "cluster", "big", "small")]
        # the same move fit() gave the whole drawing, for its parts
        raw = cut(source)
        b, g = box(raw), box(guides["idle"][0])
        k = min(1.15, max(0.87, math.sqrt((g[2] - g[0]) * (g[3] - g[1]) / ((b[2] - b[0]) * (b[3] - b[1])))))
        ox, oy = (g[0] + g[2]) / 2 - k * (b[0] + b[2]) / 2, g[3] - k * b[3]

        def scaled(im, k, at, to):
            """im scaled by (kx, ky) with the point `at` moved to `to`."""
            kx, ky = k
            data = (1 / kx, 0, at[0] - to[0] / kx, 0, 1 / ky, at[1] - to[1] / ky)
            return im.convert("RGBa").transform((size, size), Image.AFFINE, data, Image.BICUBIC).convert("RGBA")

        body, cluster, *free = [scaled(p, (k, k), (0, 0), (ox, oy)) for p in (body, cluster, *free)]
        unit = size / Image.open(source).width
        def cell_at(x, y):
            return (k * x * unit + ox, k * y * unit + oy)
        root = cell_at(*parts["root"])
        foot = box(body)[3]
        frames = []
        # per frame: height, bud size, how far the free bubbles have risen, their size, their opacity
        for height, bud, rise, grown, seen in [
                (1.000, None, 0, 1, 1), (0.988, 0, 6, 1, 1), (0.972, 0, 13, 1, 1), (0.958, 0, 20, 0.97, 1),
                (0.952, 0, 27, 0.92, 1), (0.958, 0, 33, 0.82, 0.8), (0.972, 0.45, 38, 0.68, 0.45), (0.988, 0.75, 0, 0, 0)]:
            if bud is None:
                frames.append(idle0)
                continue
            f = poke_bone(body, spec["bone"]) if spec["bone"] else body.copy()
            if bud:
                f.alpha_composite(scaled(cluster, (bud, bud), root, root))
            f = scaled(f, (1, height), (0, foot), (0, foot))
            for n, (x, y, r) in enumerate(parts["free"]):
                if not seen or (n == 1 and rise > 27):          # the small one pops first
                    continue
                c = cell_at(x, y)
                one = scaled(free[n], (grown, grown), c, (c[0] + rise * 0.15 * (1 if n else -1), c[1] - rise * (0.8 if n else 1)))
                one.putalpha(one.getchannel("A").point(lambda a: round(a * seen)))
                f.alpha_composite(one)
            frames.append(f)
        return frames

    idle = bubble_idle() if spec["bubbles"] else []
    for i in range(len(idle), 8):
        j = nearest("idle", i)
        f = drawn["idle", i] if ("idle", i) in drawn else follow(drawn["idle", j], guides["idle"][j], guides["idle"][i], still=spec["still"])
        idle.append(sway(f, i / 8))

    def charge():
        """The head-down charge: parts of the idle drawing posed, then moved as fit() moved idle 0."""
        sys.path.insert(0, str(Path(__file__).parent))
        from charge_poses import charge_frames
        raw = cut(d / "idle-0.png")
        b, g = box(raw), box(guides["idle"][0])
        k = min(1.15, max(0.87, math.sqrt((g[2] - g[0]) * (g[3] - g[1]) / ((b[2] - b[0]) * (b[3] - b[1])))))
        ox, oy = (g[0] + g[2]) / 2 - k * (b[0] + b[2]) / 2, g[3] - k * b[3]
        posed = charge_frames(name, cut(d / "idle-0.png", small=False))
        placed = {i: shrink(im).convert("RGBa").transform(
            (size, size), Image.AFFINE, (1 / k, 0, -ox / k, 0, 1 / k, -oy / k), Image.BICUBIC).convert("RGBA")
            for i, im in posed.items()}
        return [idle0, *(placed[i] for i in range(1, 7)), idle0], [placed[i] for i in range(8, 12)]

    # the rest of a charging foe's run goes in the four spare cells at the end of the hurt row
    attack, run = charge() if name in ("rock-rhino", "grain-scarab") else ([], [])
    for i in range(len(attack), 8):
        if ("attack", i) in drawn:
            attack.append(drawn["attack", i])
        elif i in (0, 7):                                              # at rest: the idle body
            attack.append(follow(idle0, guides["idle"][0], guides["attack"][i]))
        else:
            have = spec["frames"]["attack"]
            j = min(have, key=lambda j: (abs(j - i), j))
            attack.append(follow(drawn["attack", j], guides["attack"][j], guides["attack"][i]))

    if spec["frames"]["hurt"]:
        j = spec["frames"]["hurt"][0]
        base = drawn["hurt", j]
    else:
        base, j = idle0, None
    hurt = []
    for i, k in enumerate([0.85, 0.45, 0.12, 0.0]):
        src, gfrom = (idle0, guides["idle"][0]) if i == 3 else (base, guides["hurt"][j] if j is not None else guides["idle"][0])
        hurt.append(white(follow(src, gfrom, guides["hurt"][i], 0.08), k))

    hurt += run

    death = []
    own = spec["frames"]["death"]
    if own:
        area = lambda im: int((np.asarray(im)[..., 3] > 110).sum())
        whole = area(guides["idle"][0])
        for i in range(8):
            if ("death", i) in drawn:
                death.append(drawn["death", i])
            elif i < own[0]:
                death.append(white(follow(idle0, guides["idle"][0], guides["death"][i]), [0.7, 0.35, 0.12, 0, 0, 0][i]))
            elif area(guides["death"][i]) < 0.3 * whole:               # only puffs and bits left
                death.append(guides["death"][i])
            else:
                j = max(j for j in own if j < i)
                death.append(follow(drawn["death", j], guides["death"][j], guides["death"][i], 0.3))
    else:
        b = box(idle0)
        cx, bottom = (b[0] + b[2]) / 2, b[3]
        for sx, sy, k, gone in [(1.0, 1.0, 0.8, 0), (1.0, 1.0, 0.4, 0), (1.02, 0.85, 0.2, 0), (1.06, 0.65, 0, 0.15),
                                (1.12, 0.45, 0, 0.35), (1.18, 0.28, 0, 0.55), (1.22, 0.18, 0, 0.78), (1.25, 0.12, 0, 0.95)]:
            f = place(white(idle0, k), sx, sy, cx, bottom)
            death.append(dissolve(f, gone) if gone else f)

    if name == "gust":
        gust_blast([idle, attack, hurt, death])
        size, feet = size + 2 * GUST_PAD, (feet[0] + GUST_PAD // DETAIL, feet[1] + GUST_PAD // DETAIL)
        idle0 = idle[0]
    sheet = Image.new("RGBA", (size * 8, size * 4))
    for r, frames in enumerate([idle, attack, hurt, death]):
        for c, f in enumerate(frames):
            b = box(f)
            if b and (b[0] < 1 or b[1] < 1 or b[2] > size - 1 or b[3] > size - 1):
                print("touches the edge:", ROWS[r], c, b)
            sheet.paste(f, (c * size, r * size))
    sheet.save(FOE_DIR / f"{name}-smooth.png", optimize=True)
    prev = Image.new("RGBA", sheet.size, (96, 104, 120, 255))
    prev.alpha_composite(sheet)
    prev.convert("RGB").resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS).save(d / "sheet-preview.png")
    # the numbers FoeSprite.ts needs
    g = box(idle0)
    body = [box(f) for f in idle]
    print(name, "cell", size, "feet", (feet[0] * DETAIL, feet[1] * DETAIL),
          "idle top above feet", feet[1] * DETAIL - min(x[1] for x in body), "front", feet[0] * DETAIL - g[0])


if __name__ == "__main__":
    step, names = sys.argv[1], sys.argv[2:] or list(FOES)
    if step == "guide":
        for n in names:
            guide(n)
    elif step == "render":
        # every foe's look first (idle 0), so a bad prompt shows before hours of frames
        for n in names:
            d = work(n)
            saved = FOES[n]["frames"]["idle"]
            FOES[n]["frames"]["idle"] = (0,)
            render(n, ["idle"])
            FOES[n]["frames"]["idle"] = saved
        for n in names:
            render(n, ROWS)
    elif step == "build":
        for n in names:
            if n == "slime-lava":            # one body, animated in code
                sys.path.insert(0, str(Path(__file__).parent))
                from build_slime_lava import build as build_slime
                build_slime(work(n), FOE_DIR / f"{n}-smooth.png")
            else:
                build(n)
    else:
        sys.exit(__doc__)
