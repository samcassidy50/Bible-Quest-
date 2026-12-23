"""Qwen's mouth edit drew smiles on attacks 1, 6 and 8: flip each mouth so it frowns. It also left a
shadow under attack 6 and behind death 4: paint the shadow colour back to background.
Run from the repo root after render-mouth.sh (inputs are kept in try1/*-fix-in.png)."""
import shutil
from PIL import Image

d = "art/foe-wip/wind-wisp-qwen/"


def load(name):
    keep = f"{d}try1/{name}-fix-in.png"
    try:
        open(keep, "rb").close()
    except FileNotFoundError:
        shutil.copy(f"{d}{name}.png", keep)
    return Image.open(keep).convert("RGB")


def flip_mouth(name, cx, cy):
    im = load(name)
    px = im.load()
    dark = {(x, y) for x in range(cx - 45, cx + 46) for y in range(cy - 30, cy + 31) if sum(px[x, y]) < 260}
    # the mouth is the dark patch nearest the given point
    seed = min(dark, key=lambda p: (p[0] - cx) ** 2 + (p[1] - cy) ** 2)
    blob, stack = {seed}, [seed]
    while stack:
        x, y = stack.pop()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q in dark and q not in blob:
                blob.add(q)
                stack.append(q)
    box = (min(x for x, _ in blob) - 4, min(y for _, y in blob) - 4,
           max(x for x, _ in blob) + 5, max(y for _, y in blob) + 5)
    im.paste(im.crop(box).transpose(Image.FLIP_TOP_BOTTOM), box[:2])
    print(name, "mouth", box)
    im.save(f"{d}{name}.png")


def clear_shadow(name, top):
    im = Image.open(f"{d}{name}.png").convert("RGB") if name == "attack-5" else load(name)
    px = im.load()
    bg = px[8, 8]
    for y in range(top, im.height):
        for x in range(im.width):
            r, g, b = px[x, y]
            # grey or slate: darker than the background, far lighter than the navy outline
            if 70 < r < bg[0] - 6 and b - r < 55 and g - r < 30:
                px[x, y] = bg
    im.save(f"{d}{name}.png")


flip_mouth("attack-0", 448, 472)
flip_mouth("attack-5", 533, 509)
flip_mouth("attack-7", 469, 496)
clear_shadow("attack-5", 780)
clear_shadow("death-3", 0)
