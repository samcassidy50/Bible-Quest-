"""Paint each passage's smooth background with local Qwen-Image-Edit, and build it for the game.

    PY=C:/ComfyUI/ComfyUI_windows_portable/python_embeded/python.exe
    $PY scripts/art/comfy/paint_scenes.py --paint gen-001 gen-002 [--seed 41]   # paint some (or `all`, or `missing`)
    $PY scripts/art/comfy/paint_scenes.py --edit gen-001 "Remove the ..."       # change a painted one
    $PY scripts/art/comfy/paint_scenes.py [--sheet out.jpg]                     # only build the game files

--paint lays the passage's pixel-art environment (its `setting`, src/assets/backdrops/) out as a
guide, has Qwen repaint it as art/scenes-painted/scenes.json describes, and keeps the picture as
art/scenes-painted/<id>.webp (needs ComfyUI running, see gen_qwen_edit.py). It then has
Qwen paint the sky, or indoors the wall behind the columns, over in flat magenta (<id>-land.webp),
which says where the front ends. Every run
then cuts each painting whose game files are out of date into parallax layers in src/assets/scenes/:
<id>-sky.webp (half size, the land painted out), <id>-land.webp and <id>-ground.webp.

The guide repeats itself over its last OVERLAP pixels, so a painting's two ends show the same place;
the build cuts them together along the line where they differ least, and the picture tiles. GROUND_Y
is the line the hero stands on: keep the sizes in sync with src/scenes/backdrop/sceneArt.ts."""

from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from paint_storybook import qwen  # noqa: E402

ROOT = HERE.parents[2]
LAYERS = ROOT / 'src' / 'assets' / 'backdrops'
PAINTED = ROOT / 'art' / 'scenes-painted'
SCENES = PAINTED / 'scenes.json'
GAME = ROOT / 'src' / 'assets' / 'scenes'
ENCOUNTERS = ROOT / 'content' / 'encounters'

TILE_W, H, GROUND_Y = 1856, 720, 504
OVERLAP = 192
FULL_W = TILE_W + OVERLAP
RISE, FADE = 15, 14  # the ground layer starts this far above the ground line and fades in over FADE rows
LAND_H = GROUND_Y + 30  # the land carries on a little way behind the ground
GEN = (1728, 608)  # about a megapixel, the size Qwen edits without shifting the picture

# Where each landmark stands: x across the tile, y of its foot from the ground line (as in Backdrop.ts).
LANDMARK_DY = {'flood-storm': -48, 'flood-clearing': -48, 'babel': -6, 'grove': -27, 'fields': -30, 'shipyard': -30,
               'sodom': -24, 'canaan': -24, 'dothan': -22, 'caravan': -24, 'estate': -30, 'palace': -10,
               'granary': -28, 'goshen': -26}
LANDMARK_X = 0.66

SHARED = ("Repaint this blocky pixel art as a beautiful hand-painted children's storybook background: soft painterly "
          'brushwork, smooth surfaces, depth and atmosphere, distant things softer and paler. No pixels, no jagged '
          'steps, no black outlines. Keep the same wide composition and the same horizon. Water only where the '
          'description names it. The lowest third of the picture is one unbroken, flat, open, level stretch of ground '
          'with only small low details, where game characters will stand; it reaches right up to the foot of the '
          'scenery, with no river, water or bank across it. No people, no figures, no faces, no text, no border. ')
OUTSIDE = ('Clouds are few and small and keep clear of buildings, trees and hills; the sun has a soft round glow without '
           'rays. ')
INSIDE = ('This is indoors: no clouds, no smoke, no weather, and no beams of light across the walls, only a soft glow at '
          'windows and lamps. ')
MAGENTA = ('Replace the whole sky, with its clouds, sun, moon, stars, light rays, rain and birds, by one perfectly flat '
           'plain bright magenta colour, RGB 255 0 255. Everything on the land and water stays exactly the same, in '
           'exactly the same place: hills, mountains, trees, buildings, sea and ground. Clean sharp edges against the '
           'magenta. Add nothing: no new hills, buildings or trees on the horizon. No gradient, no glow.')
COLUMNS = ('Replace everything behind the front row of columns or pillars by one perfectly flat plain bright magenta colour, '
           'RGB 255 0 255: the back wall, its windows, doors and arches, the sky and any view outside. The columns or '
           'pillars themselves, the beams on top of them, the throne, furniture, jars, hanging banners, lamps, fires and '
           'the whole floor stay exactly the same, in exactly the same place. Clean sharp edges against the magenta. No '
           'gradient, no glow.')
INDOORS = {'palace', 'prison'}
KEEP = ' Keep everything else exactly the same, including the painting style.'


def encounter(id_: str) -> dict:
    return json.loads(next(ENCOUNTERS.glob(f'*/{id_}.json')).read_text(encoding='utf-8'))


def environment(id_: str) -> str:
    e = encounter(id_)
    return f'flood-{e.get("weather", "storm")}' if e['setting'] == 'flood' else e['setting']


def base(id_: str, scene: dict) -> str:
    return scene.get('guide') or environment(id_)


def mark_words(id_: str, scene: dict) -> str | None:
    """How to mark what lies behind the land: the sky outdoors, the back wall in a hall of columns."""
    if scene.get('sky') is False:
        return None
    return scene.get('mark') or (COLUMNS if base(id_, scene) in INDOORS else MAGENTA)


def tiled(im: Image.Image, width: int, height: int) -> Image.Image:
    """One strip stretched to the tile's width and repeated to `width`."""
    im = im.resize((TILE_W, height), Image.NEAREST)
    out = Image.new('RGBA', (width, height))
    for x in range(0, width, TILE_W):
        out.paste(im, (x, 0))
    return out


def guide(env: str, sky_env: str | None = None) -> Image.Image:
    """The environment's layers put together, with another one's sky if `sky_env` names it."""
    def layer(name: str) -> Image.Image | None:
        path = LAYERS / f'{sky_env if sky_env and name == "sky" else env}-{name}.png'
        return Image.open(path).convert('RGBA') if path.exists() else None

    out = Image.new('RGBA', (FULL_W, H))
    sky = layer('sky')
    k = (GROUND_Y + 12) / sky.height
    sky = sky.resize((FULL_W, round(sky.height * k)), Image.NEAREST)
    # The sky does not repeat by itself: fade its right end into its left.
    a = np.asarray(sky).astype(float)
    t = np.linspace(0, 1, OVERLAP)[None, :, None]
    a[:, TILE_W:] = a[:, TILE_W:] * (1 - t) + a[:, :OVERLAP] * t
    a[:, :OVERLAP] = a[:, TILE_W:]
    out.alpha_composite(Image.fromarray(a.astype(np.uint8), 'RGBA'), (0, 0))

    def strip(name: str, bottom: int) -> None:
        im = layer(name)
        if im:
            h = im.height * 2
            out.alpha_composite(tiled(im, FULL_W, h), (0, bottom - h))

    strip('far', GROUND_Y - 9)
    mark = layer('landmark')
    if mark:
        mark = mark.resize((mark.width * 2, mark.height * 2), Image.NEAREST)
        out.alpha_composite(mark, (round(TILE_W * LANDMARK_X - mark.width / 2),
                                   max(0, GROUND_Y + LANDMARK_DY.get(env, 0) - mark.height)))
    strip('mid', GROUND_Y + 21)
    g = layer('ground')
    out.alpha_composite(tiled(g, FULL_W, g.height * 2).crop((0, 0, FULL_W, H - GROUND_Y + 15)), (0, GROUND_Y - 15))
    return out.convert('RGB')


def ask(source: Image.Image, prompt: str, seed: int, name: str) -> Image.Image:
    q = qwen()
    q['SEED'] = seed
    source.save(q['COMFY'] + f'input/scene_{name}.png')
    made = q['run'](q['workflow'](f'scene_{name}.png', None, f'scene_{name}', prompt))
    return Image.open(Path(q['COMFY']) / 'output' / made.get('subfolder', '') / made['filename']).convert('RGB')


def load() -> dict:
    return json.loads(SCENES.read_text(encoding='utf-8'))


def paint(id_: str, seed: int | None) -> None:
    scenes = load()
    scene = scenes[id_]
    if seed is not None:
        scene['seed'] = seed
        scene.pop('edits', None)
        save(scenes)
    start = time.time()
    # Shrunk smoothly and softened a little, so the model does not copy the pixel steps.
    laid = guide(base(id_, scene), scene.get('guideSky'))
    if scene.get('plainSky'):  # hides a sun, moon or clouds the passage must not have
        top = laid.crop((0, 0, FULL_W, GROUND_Y - 110))
        laid.paste(top.filter(ImageFilter.GaussianBlur(scene['plainSky'])), (0, 0))
    source = laid.filter(ImageFilter.GaussianBlur(3)).resize(GEN, Image.LANCZOS)
    inside = base(id_, scene) in INDOORS or scene.get('sky') is False
    im = ask(source, SHARED + scene.get('weather', INSIDE if inside else OUTSIDE) + scene['text'], scene.get('seed', 97), id_)
    im.save(PAINTED / f'{id_}.webp', quality=95, method=6)
    mark_sky(id_, im, scene)
    print(f'painted {id_}  {time.time() - start:.0f}s', flush=True)


def mark_sky(id_: str, im: Image.Image, scene: dict) -> None:
    path = PAINTED / f'{id_}-land.webp'
    words = mark_words(id_, scene)
    if words:
        ask(im, words, scene.get('markSeed', 97), f'{id_}-land').save(path, quality=95, method=6)
    else:
        path.unlink(missing_ok=True)


def edit(id_: str, text: str, seed: int) -> None:
    path = PAINTED / f'{id_}.webp'
    im = ask(Image.open(path).convert('RGB'), text + KEEP, seed, id_)
    im.save(path, quality=95, method=6)
    scenes = load()
    mark_sky(id_, im, scenes[id_])
    scenes[id_].setdefault('edits', []).append({'seed': seed, 'text': text})
    save(scenes)
    print(f'changed {id_}', flush=True)


def save(scenes: dict) -> None:
    SCENES.write_text(json.dumps(scenes, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')


def full(path: Path, line: int | None) -> np.ndarray:
    """The painting at full size. `line` in scenes.json is the row where its ground really begins, for
    one that strayed from the guide: the picture is stretched to bring that row where the game needs it."""
    im = Image.open(path).convert('RGB').resize((FULL_W, H), Image.LANCZOS)
    top = GROUND_Y - RISE
    if line and line != top:
        up = im.crop((0, 0, FULL_W, line)).resize((FULL_W, top), Image.LANCZOS)
        im.paste(im.crop((0, line, FULL_W, H)).resize((FULL_W, H - top), Image.LANCZOS), (0, top))
        im.paste(up, (0, 0))
    return np.asarray(im).astype(float)


def join(a: np.ndarray) -> np.ndarray:
    """How much of the left end to show for each pixel of the overlap, 0 to 1.

    The picture's repeated ends are cut together along the path where they differ least: before it
    the right end carries on, after it the left end begins. A soft edge hides the cut."""
    cost = np.abs(a[:, :OVERLAP] - a[:, TILE_W:]).sum(axis=2)
    margin = 24
    cost[:, :margin] = cost[:, -margin:] = 1e6
    total = cost.copy()
    for y in range(1, H):
        up = np.pad(total[y - 1], 1, constant_values=1e9)
        total[y] += np.minimum(np.minimum(up[:-2], up[1:-1]), up[2:])
    path = np.empty(H, int)
    path[-1] = total[-1].argmin()
    for y in range(H - 2, -1, -1):
        lo = max(0, path[y + 1] - 1)
        path[y] = lo + total[y, lo:path[y + 1] + 2].argmin()
    return np.clip((np.arange(OVERLAP)[None, :] - path[:, None]) / (2 * margin) + 0.5, 0, 1)[..., None]


def joined(a: np.ndarray, t: np.ndarray) -> np.ndarray:
    out = a[:, :TILE_W].copy()
    out[:, :OVERLAP] = a[:, TILE_W:] * (1 - t) + a[:, :OVERLAP] * t
    return out


def land_matte(marked: np.ndarray) -> np.ndarray:
    """1 where the land is, 0 where the magenta sky is; loose bits such as birds stay in the sky."""
    def excess(c): return np.minimum(c[..., 0], c[..., 2]) - c[..., 1]
    # Indoors the top may be a beam, so look for the backdrop's colour anywhere above the ground.
    above = marked[:GROUND_Y - RISE].reshape(-1, 3)
    pink = above[excess(above) > 130]
    back = np.median(pink, axis=0) if len(pink) else above[0]
    if len(pink) < 0.04 * len(above):
        raise ValueError('the backdrop was not painted magenta')
    alpha = np.clip((1 - excess(marked) / excess(back) - 0.12) / 0.7, 0, 1)
    # Joined up across the tile's ends, so a hill cut by an end still counts as standing on the ground.
    wide = np.concatenate([alpha] * 3, axis=1)
    label, _ = ndimage.label(wide > 0.3)
    standing = np.isin(label, np.setdiff1d(np.unique(label[GROUND_Y]), [0]))
    holes, n = ndimage.label(~standing)
    sizes = ndimage.sum_labels(np.ones_like(holes), holes, np.arange(n + 1))
    keep = ndimage.binary_dilation(standing | (sizes[holes] < 60) & ~standing, iterations=2)
    out = np.where(keep, wide, 0)
    out = np.where((sizes[holes] < 60) & ~standing, 1, out)[:, TILE_W:2 * TILE_W]
    out[GROUND_Y - RISE:] = 1
    return out


def fill_sky(rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    """The sky with the land painted out: colours spread in from the sky around it, wrapping at the ends."""
    k = 4
    # Sky well clear of the land, and not the slivers seen through scaffolding or branches.
    land = np.concatenate([ndimage.maximum_filter(alpha, 21, mode='wrap')[::k, ::k] > 0.02] * 3, axis=1)
    known = ndimage.binary_opening(~land, np.ones((9, 9)), border_value=1)
    known[0] |= ~land[0]
    w3 = land.shape[1] // 3
    small = np.concatenate([rgb[::k, ::k]] * 3, axis=1) * known[..., None]
    fill = np.zeros_like(small)
    done = np.zeros(known.shape)
    # A sky is made of level bands, so colour spreads much further sideways than up or down.
    for sigma in (2, 4, 8, 16, 32, 64, 128):
        reach = (sigma / 5, sigma)
        w = ndimage.gaussian_filter(known.astype(float), reach)
        c = np.stack([ndimage.gaussian_filter(small[..., i], reach) for i in range(3)], axis=-1)
        take = np.clip(w / 0.15, 0, 1) * (1 - done)
        fill += c / np.maximum(w, 1e-6)[..., None] * take[..., None]
        done += take
    fill /= np.maximum(done, 1e-6)[..., None]
    # Rows wholly behind the land take the colour of the lowest sky above them.
    for y in range(1, len(fill)):
        weak = done[y] < 0.05
        fill[y][weak] = fill[y - 1][weak]
    size = (TILE_W, H)
    mid = [Image.fromarray(fill[:, w3:2 * w3, i].astype(np.float32)).resize(size, Image.BICUBIC) for i in range(3)]
    near = np.asarray(Image.fromarray(known[:, w3:2 * w3].astype(np.float32)).resize(size, Image.BILINEAR))
    soft = np.clip(ndimage.gaussian_filter(near, 5, mode='wrap') * 2 - 1, 0, 1)[..., None]
    return rgb * soft + np.stack([np.asarray(m) for m in mid], axis=-1) * (1 - soft)


def fill_wall(rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    """The back wall with what stands before it painted out: each gap takes the stretch of wall, slid
    sideways, that matches best around its edge, so bricks and arches stay sharp."""
    wide = 13
    hole = ndimage.maximum_filter(alpha, wide, mode='wrap') > 0.02
    hole[GROUND_Y:] = False
    out = np.where(hole[..., None], fill_sky(rgb, alpha), rgb)
    label, n = ndimage.label(hole)
    for i, box in enumerate(ndimage.find_objects(label), start=1):
        # A long beam is filled a piece at a time.
        for x0 in range(box[1].start, box[1].stop, 160):
            part = (box[0], slice(x0, min(x0 + 160, box[1].stop)))
            gap = label[part] == i
            if not gap.any():
                continue
            rows = np.arange(part[0].start, part[0].stop)[:, None]
            cols = np.arange(part[1].start - 24, part[1].stop + 24)[None, :]
            around = ~hole[rows, cols % TILE_W]
            here = rgb[rows, cols % TILE_W]
            inner = np.zeros_like(around)
            inner[:, 24:-24] = gap
            best, score = None, np.inf
            for shift in range(40, TILE_W - 40, 12):
                at = (cols + shift) % TILE_W
                free = ~hole[rows, at]
                missing = (inner & ~free).sum() / inner.sum()
                both = around & free
                if missing > 0.5 or both.sum() < 50:
                    continue
                cost = np.abs(here - rgb[rows, at])[both].mean() + 200 * missing
                if cost < score:
                    best, score = shift, cost
            if best is None:
                continue
            at = (cols + best) % TILE_W
            take = inner & ~hole[rows, at]
            out[rows, cols % TILE_W] = np.where(take[..., None], rgb[rows, at], out[rows, cols % TILE_W])
    edge = ndimage.gaussian_filter(hole.astype(float), 1.5)[..., None]
    return np.where(edge > 0.02, out * np.clip(edge * 2, 0, 1) + rgb * (1 - np.clip(edge * 2, 0, 1)), rgb)


def to_image(rgb: np.ndarray, alpha: np.ndarray | None = None) -> Image.Image:
    a = np.clip(rgb, 0, 255)
    if alpha is not None:
        a = np.dstack([a, alpha * 255])
    return Image.fromarray(a.round().astype(np.uint8))


def build_one(id_: str, scene: dict) -> int:
    line, indoors = scene.get('line'), base(id_, scene) in INDOORS
    a = full(PAINTED / f'{id_}.webp', line)
    t = join(a)
    rgb = joined(a, t)
    sky, alpha = GAME / f'{id_}-sky.webp', None
    marked = PAINTED / f'{id_}-land.webp'
    if marked.exists():
        mark = full(marked, line)
        alpha = land_matte(joined(mark, t))
        # The sky's ends are faded together, not cut: it is soft, and a cut would show in it.
        soft = joined(a, np.linspace(0, 1, OVERLAP)[None, :, None])
        # So land at either end shows through the fade: fill the sky in wherever one of them has any.
        ends = [land_matte(joined(mark, np.full((1, 1, 1), side))) for side in (0.0, 1.0)]
        fill = fill_wall if indoors else fill_sky
        for x0, y0, x1, y1 in scene.get('wall', []):  # boxes that belong to the wall, such as a window
            for matte in (alpha, *ends):
                matte[y0:y1, x0:x1] = 0
        covered = np.maximum(alpha, np.maximum(*ends))
        if indoors:  # hard edges: nothing in a room is misty
            alpha, covered = (np.clip((m - 0.25) / 0.4, 0, 1) for m in (alpha, covered))
        to_image(fill(soft, covered)[:GROUND_Y]).resize((TILE_W // 2, GROUND_Y // 2), Image.LANCZOS).save(
            sky, quality=88, method=6)
        alpha = alpha[:LAND_H]
    else:
        sky.unlink(missing_ok=True)
    land, ground = GAME / f'{id_}-land.webp', GAME / f'{id_}-ground.webp'
    to_image(rgb[:LAND_H], alpha).save(land, quality=86, method=6)
    fade = np.ones((H - GROUND_Y + RISE, TILE_W))
    fade[:FADE] = np.linspace(0, 1, FADE)[:, None]
    to_image(rgb[GROUND_Y - RISE:], fade).save(ground, quality=86, method=6)
    return sum(f.stat().st_size for f in (sky, land, ground) if f.exists())


def build_job(job: tuple[str, dict]) -> str:
    id_, scene = job
    try:
        return f'built {id_} ({build_one(id_, scene) // 1024} KB)'
    except ValueError as e:
        return f'NOT BUILT {id_}: {e}'


def build() -> None:
    GAME.mkdir(parents=True, exist_ok=True)
    jobs = []
    for id_, scene in load().items():
        sources = [f for f in (PAINTED / f'{id_}.webp', PAINTED / f'{id_}-land.webp') if f.exists()]
        dst = GAME / f'{id_}-ground.webp'  # written last
        if sources and not (dst.exists() and dst.stat().st_mtime >= max(f.stat().st_mtime for f in sources)):
            jobs.append((id_, scene))
    if len(jobs) == 1:
        print(build_job(jobs[0]), flush=True)
    elif jobs:
        with ProcessPoolExecutor(4) as pool:
            for done in pool.map(build_job, jobs):
                print(done, flush=True)


def view(id_: str, sky_x: int = 0, land_x: int = 0, ground_x: int = 0) -> Image.Image:
    """The layers put together, each slid left by its own distance."""
    out = Image.new('RGBA', (TILE_W, H))
    for name, x, y in (('sky', sky_x, 0), ('land', land_x, 0), ('ground', ground_x, GROUND_Y - RISE)):
        path = GAME / f'{id_}-{name}.webp'
        if not path.exists():
            continue
        im = Image.open(path).convert('RGBA')
        if name == 'sky':
            im = im.resize((TILE_W, GROUND_Y), Image.LANCZOS)
        for at in (-x % TILE_W, -x % TILE_W - TILE_W):
            layer = Image.new('RGBA', out.size)
            layer.paste(im, (at, y))
            out.alpha_composite(layer)
    return out.convert('RGB')


def sheet(out: Path, ids: list[str]) -> None:
    """Each scene as painted (left) and with its layers slid apart and its ends mid-screen (right)."""
    from PIL import ImageDraw
    w, h = 928, 360
    ids = ids or list(load())
    im = Image.new('RGB', (w * 2, (h + 22) * len(ids)), (20, 20, 20))
    for n, i in enumerate(ids):
        y = n * (h + 22)
        im.paste(view(i).resize((w, h), Image.LANCZOS), (0, y + 22))
        im.paste(view(i, 250, 928, 1100).resize((w, h), Image.LANCZOS), (w, y + 22))
        ImageDraw.Draw(im).text((6, y + 5), f'{i} {encounter(i)["title"]}', fill='white')
    im.save(out, quality=88)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--paint', nargs='+', default=[], metavar='ID')
    ap.add_argument('--edit', nargs=2, metavar=('ID', 'TEXT'))
    ap.add_argument('--mark', nargs='+', default=[], metavar='ID', help='mark the sky of these paintings again')
    ap.add_argument('--rebuild', nargs='+', default=[], metavar='ID', help='cut these again (`all` for every one), after changing `line` or this script')
    ap.add_argument('--seed', type=int)
    ap.add_argument('--sheet', nargs='+', metavar='OUT [ID]')
    args = ap.parse_args()
    ids = args.paint
    if ids == ['all']:
        ids = list(load())
    elif ids == ['missing']:
        ids = [i for i in load() if not (PAINTED / f'{i}.webp').exists()]
    for i in ids:
        paint(i, args.seed)
        build()
    for i in args.mark:
        mark_sky(i, Image.open(PAINTED / f'{i}.webp').convert('RGB'), load()[i])
    if args.edit:
        edit(*args.edit, args.seed or 97)
    for i in list(load()) if args.rebuild == ['all'] else args.rebuild:
        (GAME / f'{i}-ground.webp').unlink(missing_ok=True)
    build()
    if args.sheet:
        sheet(Path(args.sheet[0]), args.sheet[1:])


if __name__ == '__main__':
    main()
