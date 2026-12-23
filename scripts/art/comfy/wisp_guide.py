"""Cut a large, softened Qwen guide for a wisp from its original sheet in art/foe-raw/.

    python wisp_guide.py <name> <out.png>

The game's 128px wisp sheets hold little detail; the raw sheets hold about three times as much. Each frame
is placed as process_generated_foes.py places it, then cropped to the same 80x80 native window
(x 24..104, ending 8 below its feet) and blurred just enough to hide the pixel blocks. Cells are 512px, so render
with CELL=512. Rows idle, attack, hurt, death."""
import os
import sys
from pathlib import Path
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import process_generated_foes as pg

NAME, OUT = sys.argv[1:3]
CELL = 512
DEBUG = bool(os.environ.get("DEBUG"))   # list the light patches and how violet their surroundings are

# wisps with nothing white or grey-white on them: every such pixel is trapped checkerboard
NO_WHITE = {"flame-wisp"}


def clear_pale(im):
    """Clear every white or faintly tinted pixel: the checkerboard and its soft edge."""
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if p[3] and min(p[:3]) > 165 and max(p[:3]) - min(p[:3]) < 50:
                px[x, y] = (0, 0, 0, 0)


# white wisps: checkerboard can only be told apart by having no tint at all (the cloud is faintly blue)
WHITE_BODY = {"wind-wisp"}


def clear_checker(im):
    """Clear untinted white/grey patches that touch the outside or hold the grey checker squares."""
    w, h = im.size
    px = im.load()
    neutral = lambda p: p[3] and max(p[:3]) - min(p[:3]) < 7 and min(p[:3]) > 195
    seen = bytearray(w * h)
    for sy in range(h):
        for sx in range(w):
            if seen[sy * w + sx] or not neutral(px[sx, sy]):
                continue
            blob, stack, outside = [], [(sx, sy)], False
            seen[sy * w + sx] = 1
            while stack:
                x, y = stack.pop()
                blob.append((x, y))
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if not (0 <= nx < w and 0 <= ny < h) or not px[nx, ny][3]:
                        outside = True
                    elif neutral(px[nx, ny]) and not seen[ny * w + nx]:
                        seen[ny * w + nx] = 1
                        stack.append((nx, ny))
            grey = sum(1 for x, y in blob if min(px[x, y][:3]) < 244) / len(blob)
            if (outside and len(blob) < 12) or (len(blob) >= 12 and grey > 0.25):
                for x, y in blob:
                    px[x, y] = (0, 0, 0, 0)


def clear_trapped(im):
    """Clear checkerboard trapped between wisps in every row, but keep white that glows (eyes, orbs):
    a patch stays when most of the paint around it is bright violet rather than dark body."""
    w, h = im.size
    px = im.load()
    neutral = lambda p: p[3] and max(p[:3]) - min(p[:3]) < 10 and min(p[:3]) > 190
    seen = bytearray(w * h)
    for sy in range(h):
        for sx in range(w):
            if seen[sy * w + sx] or not neutral(px[sx, sy]):
                continue
            blob, rim, stack = [], set(), [(sx, sy)]
            seen[sy * w + sx] = 1
            while stack:
                x, y = stack.pop()
                blob.append((x, y))
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if not (0 <= nx < w and 0 <= ny < h):
                        continue
                    if neutral(px[nx, ny]):
                        if not seen[ny * w + nx]:
                            seen[ny * w + nx] = 1
                            stack.append((nx, ny))
                    else:
                        rim.add((nx, ny))
            if len(blob) < 6:
                continue
            # look 4px out from the patch: past the soft edge, at the paint itself
            near = set()
            for x, y in rim:
                for dx, dy in ((4, 0), (-4, 0), (0, 4), (0, -4), (3, 3), (-3, 3), (3, -3), (-3, -3)):
                    if 0 <= x + dx < w and 0 <= y + dy < h and not neutral(px[x + dx, y + dy]):
                        near.add((x + dx, y + dy))
            ring = [px[q] for q in near if px[q][3]]
            glow = sum(1 for p in ring if p[2] > 190 and p[2] - p[1] > 25) / max(1, len(ring))
            if DEBUG:
                print(sx, sy, len(blob), round(glow, 2))
            if glow < 0.37:
                for x, y in blob:
                    px[x, y] = (0, 0, 0, 0)


spec = pg.SHEETS[NAME]
# 80x80 native pixels, ending 8 below the feet (a hovering wisp: x 24..104, y 40..120)
WINDOW = (24, spec.feet[1] - 72, 104, spec.feet[1] + 8)
keyed = pg.key_background(Image.open(pg.RAW_DIR / f"{NAME}.png"))
if spec.clear_neutral_rows:
    clear_trapped(keyed)
if NAME in NO_WHITE:
    clear_pale(keyed)
if NAME in WHITE_BODY:
    clear_checker(keyed)
if spec.defringe:
    pg.peel_halo(keyed)
pg.drop_specks(keyed, 40)
cells = pg.split_cells(keyed, spec)
k = spec.shrink
sheet = Image.new("RGBA", (CELL * 8, CELL * 4))
for r, state in enumerate(pg.STATES):
    for c, key in enumerate(getattr(spec, state)):
        cell = cells[key]
        if spec.base_align:
            anchor = pg.base_of(cells[(spec.base_from or {}).get(key, key)])
        else:
            anchor = (spec.anchor[0] + pg.MARGIN, spec.anchor[1] + pg.MARGIN)
        big = Image.new("RGBA", (round(128 * k), round(128 * k)))
        ox, oy = round(spec.feet[0] * k - anchor[0]), round(spec.feet[1] * k - anchor[1])
        big.alpha_composite(cell, (max(ox, 0), max(oy, 0)), (max(-ox, 0), max(-oy, 0)))
        crop = big.crop(tuple(round(v * k) for v in WINDOW)).resize((CELL, CELL), Image.BICUBIC)
        crop = crop.filter(ImageFilter.GaussianBlur(2.5))
        box = crop.getchannel("A").point(lambda a: 255 if a > 60 else 0).getbbox()
        if box and (box[0] < 4 or box[1] < 4 or box[2] > CELL - 4 or box[3] > CELL - 4):
            print("touches the edge:", state, c, box)
        sheet.paste(crop, (c * CELL, r * CELL))
if NAME == "wind-wisp":
    # attack 5: checkerboard squares left inside the slash, too broken up to find by colour
    from PIL import ImageDraw
    patch = Image.new("L", sheet.size)
    ImageDraw.Draw(patch).polygon([(4 * CELL + x, CELL + y) for x, y in
                                   ((220, 282), (253, 286), (292, 340), (284, 352), (240, 342), (218, 300))], fill=255)
    px, inside = sheet.load(), patch.load()
    for y in range(CELL, 2 * CELL):
        for x in range(4 * CELL, 5 * CELL):
            p = px[x, y]
            if inside[x, y] and min(p[:3]) > 180 and max(p[:3]) - min(p[:3]) < 20:
                px[x, y] = (232, 250, 252, 255)
sheet.save(OUT)
