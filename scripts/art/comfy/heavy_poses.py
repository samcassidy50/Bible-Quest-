"""Draw the key poses for foes' charging turns and heavy attacks with Qwen-Image-Edit.

    python heavy_poses.py render [name…]     (ComfyUI's embedded Python, with ComfyUI on :8188;
                                              skips poses already drawn)

Each pose is a frame of the foe's own game sheet, blown up to 1024px, with only its face and inner
light changed, so it lines up with the sheet it came from. The foes that charge head down (CHARGERS in
charge_poses.py) need only one, `glow`, their big idle drawing lit up: build_heavy.py poses it in code.
For those, run render, build_heavy.py, then render and build_heavy.py again: the struck face is drawn on
the posed charge that the first build saves. build_heavy.py turns the poses into
src/assets/foes/<name>-heavy.webp. Work files are in art/foe-wip/<name>-heavy/ (WIP=<dir> puts them
elsewhere): src-<pose>.png, <pose>.png. Delete a pose to draw it again, with SEED=<n>."""
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
WIP = Path(os.environ.get("WIP", ROOT / "art/foe-wip"))
GREY, PINK = (180, 179, 182), (206, 140, 186)

ROCK = "every stone block of its back and sides, from top to bottom, has a big bright patch of glowing yellow-orange molten lava in its middle, its round knee stones have small glowing orange spots, its eye blazes bright orange-yellow, its brow is pressed down in anger, and its whole horn is red-hot, glowing bright orange and yellow, with no flames on it"
WATER = "its eyes blaze bright glowing yellow-white, its brows press down in rage, its dark mouth is open wide in a roar, bright glowing turquoise light swirls through the water from inside, and its foam is brilliant white"
SCARAB = "the seams between the golden kernels of its shell glow bright orange-gold from inside, and its eye blazes bright yellow in anger"

# name -> (background, what it is, {pose: (sheet row, frame, what to change), or for `glow` just what to change})
FOES = {
    "rock-rhino": (PINK, "rhinoceros made of grey stone blocks", {"glow": ROCK}),
    "wave": (GREY, "small ocean wave monster made of blue water", {"charge": (1, 2, WATER), "mid": (1, 3, WATER), "roar": (1, 4, WATER)}),
    "deluge": (GREY, "giant ocean wave monster made of blue water", {"charge": (1, 2, WATER), "mid": (1, 3, WATER), "roar": (1, 4, WATER)}),
    "whirlwind": (PINK, "dark blue-purple tornado monster with a storm cloud on top", {
        "charge": (0, 0, "its eyes blaze bright white-yellow, its brows press down hard, its mouth shows gritted teeth, and golden light glows in the folds of its whirling body from inside"),
        "roar": (0, 0, "its eyes blaze bright white-yellow, its brows press down hard, its mouth is wide open in a huge roar with a bright golden glow deep inside, and golden light glows in the folds of its whirling body")}),
    "squall": (PINK, "pale blue wind cloud monster with trailing wisps", {
        "charge": (0, 0, "its cheeks are puffed out very full and round as it holds a huge breath, its lips pressed tight shut, its brows pressed down hard, its eyes glowing bright icy blue-white"),
        "roar": (0, 0, "its mouth is a big wide open round hole blowing as hard as it can, its brows pressed down hard, its eyes glowing bright icy blue-white")}),
    "gust": (PINK, "little pale blue-white whirlwind monster with a grumpy face", {
        "charge": (0, 0, "its eyes glow bright icy cyan, its brows press down hard, its cheeks are puffed out full of air with its lips pressed tight, and soft bright cyan light glows in the folds of its body"),
        "roar": (0, 0, "its eyes glow bright icy cyan, its brows press down hard, its mouth is a big wide open round hole blowing as hard as it can, and soft bright cyan light glows in the folds of its body")}),
    "wind-wisp": (PINK, "white cloud spirit monster with green eyes", {
        "charge": (0, 0, "its eyes blaze bright glowing green-white, its brows press down hard, its mouth shows clenched teeth, and soft bright aqua light glows inside its body and in its fists"),
        "roar": (0, 0, "its eyes blaze bright glowing green-white, its brows press down hard, its mouth is wide open in a huge roar, and soft bright aqua light glows inside its body and in its fists")}),
    "storm-wisp": (GREY, "dark purple storm spirit monster", {
        "charge": (0, 0, "its eyes blaze bright white-yellow, it shows a mouth of gritted teeth, and bright golden lightning light glows inside its chest and fists"),
        "roar": (0, 0, "its eyes blaze bright white-yellow, its mouth is wide open in a huge roar with a bright golden glow deep inside, and bright golden light glows inside its chest and fists")}),
    "surf-wisp": (GREY, "blue sea serpent monster made of curling water", {
        "charge": (0, 0, "its eyes blaze bright glowing cyan-white, its brow presses down in rage, and bright turquoise light swirls through its body from inside"),
        "roar": (0, 0, "its eyes blaze bright glowing cyan-white, its brow presses down in rage, its mouth is wide open in a roar with a bright cyan glow deep inside, and bright turquoise light swirls through its body")}),
    "fire-spirit": (GREY, "little living flame monster with a jagged grin", {
        "charge": (0, 0, "its eyes blaze white-hot, its jagged mouth is clenched tight, its middle burns white-hot, and its flame burns brighter and fiercer"),
        "roar": (1, 4, "its eye blazes white-hot, its middle burns white-hot, and its flame burns brighter and fiercer")}),
    "slime-lava": (GREY, "round ball monster of dark cracked rock with lava inside", {
        "charge": (0, 0, "the lava in its cracks glows blinding white-yellow, the cracks are wider, and its two eyes blaze white-hot in anger"),
        "roar": (0, 0, "the lava in its cracks glows blinding white-yellow, the cracks are much wider, its two eyes blaze white-hot in anger, and a big jagged mouth full of glowing lava is wide open")}),
    "shade-wisp": (GREY, "dark purple shadow spirit monster", {
        "charge": (0, 0, "its eyes blaze bright white-violet, bright violet light glows inside its chest and in its hands, and glowing violet streaks run through its dark body"),
        "roar": (1, 5, "its eyes blaze bright white-violet, its mouth is wide open in a roar with a violet glow inside, and glowing violet streaks run through its dark body")}),
    "grain-scarab": (GREY, "big golden beetle monster", {"glow": SCARAB}),
    "viper": (GREY, "coiled green cobra monster with a golden belly", {
        "charge": (0, 0, "its eye blazes bright glowing red-orange, its mouth is closed in a tight snarl with fangs showing, and its dark red bands glow bright ember-red from inside"),
        "roar": (1, 4, "its eye blazes bright glowing red-orange, its mouth is open very wide with long fangs, and its dark red bands glow bright ember-red from inside")}),
}


# Struck while charged: drawn from the foe's own charging pose, so its light and outline carry over.
SHUT = "its eyes are squeezed tightly shut in pain, as thick dark slanted creases, "
HURT = {name: SHUT + "and its mouth is open in a pained yelp, showing teeth" for name in FOES}
HURT.update({
    "thunder-cloud": SHUT + "and its mouth is a wide pained grimace of gritted teeth",
    "rock-rhino": "its eye is squeezed tightly shut in pain, as a thick dark crease, and its mouth is a small pained grimace of clenched teeth. Keep its long curved horn on its nose, glowing hot orange, exactly as it is",
    "grain-scarab": "its big eye is squeezed tightly shut in pain, as a thick dark slanted crease with no yellow showing",
    "viper": "its eye is squeezed tightly shut in pain, as a thick dark crease, and its mouth is open in a pained hiss",
    "surf-wisp": SHUT + "and its mouth is open in a pained cry",
    "slime-lava": "its two eyes are squeezed tightly shut in pain, as thick slanted glowing creases, and it has a small wobbly mouth of gritted teeth",
})
CLOUD = (GREY, "grumpy dark storm cloud monster")         # its other poses: build_heavy_cloud.py


def prompt(name, change):
    bg, what = (FOES.get(name) or CLOUD)[:2]
    return (f"This is a {what}, a creature in a children's fantasy game. Keep the same creature: same pose, same outline, same "
            "size, same position, same colours, same painterly cartoon style with a clean dark outline. Change only this: "
            f"{change}. Draw it crisp and clean. Do not add anything around it. Plain flat {'grey' if bg == GREY else 'pink'} "
            "background. No text.")


def source(name, row, frame, dest):
    """One frame of the game sheet on a flat 1024px square, without loose effects (an orb, dust, rain)."""
    import numpy as np
    sheet = Image.open(ROOT / f"src/assets/foes/{name}-smooth.png").convert("RGBA")
    w = sheet.height // 4
    cell = sheet.crop((frame * w, row * w, (frame + 1) * w, (row + 1) * w))
    a = np.asarray(cell).copy()
    on, best = a[..., 3] > 90, None
    seen = np.zeros_like(on)
    for y, x in zip(*np.nonzero(on)):                       # the largest joined-up shape is the body
        if seen[y, x]:
            continue
        stack, part = [(y, x)], []
        seen[y, x] = True
        while stack:
            p, q = stack.pop()
            part.append((p, q))
            for r, s in ((p + 1, q), (p - 1, q), (p, q + 1), (p, q - 1)):
                if 0 <= r < w and 0 <= s < w and on[r, s] and not seen[r, s]:
                    seen[r, s] = True
                    stack.append((r, s))
        if best is None or len(part) > len(best):
            best = part
    keep = np.zeros_like(on)
    keep[tuple(np.array(best).T)] = True
    for _ in range(2):                                      # and its soft edge
        g = keep.copy()
        g[1:] |= keep[:-1]; g[:-1] |= keep[1:]; g[:, 1:] |= keep[:, :-1]; g[:, :-1] |= keep[:, 1:]
        keep = g
    a[~keep] = 0
    out = Image.new("RGBA", (w, w), FOES[name][0] + (255,))
    out.alpha_composite(Image.fromarray(a, "RGBA"))
    out.convert("RGB").resize((1024, 1024), Image.LANCZOS).save(dest)


def draw(d, src, pose, text):
    subprocess.run([sys.executable, str(Path(__file__).with_name("gen_qwen_edit.py")), str(src), str(d / "tmp"), "0", "1",
                    os.environ.get("SEED", "7"), text], env=dict(os.environ, CELL="1024"), check=True)
    (d / "tmp/idle-0.png").replace(d / f"{pose}.png")


def render(name):
    d = WIP / f"{name}-heavy"
    d.mkdir(parents=True, exist_ok=True)
    for pose, how in FOES[name][2].items() if name in FOES else ():
        if (d / f"{pose}.png").exists():
            continue
        if pose == "glow":
            draw(d, ROOT / f"art/foe-wip/{name}-qwen/idle-0.png", pose, prompt(name, how))
            continue
        row, frame, change = how
        src = d / f"src-{pose}.png"
        source(name, row, frame, src)
        draw(d, src, pose, prompt(name, change))
    if not (d / "hurt.png").exists():
        charged = d / ("charge.png" if name in FOES else "charge/idle-0.png")
        if "glow" in FOES.get(name, (0, 0, ()))[2]:
            charged = d / "src-hurt.png"
            if not charged.exists():
                return print(f"{name}: run build_heavy.py, then render again for its struck face", flush=True)
        draw(d, charged, "hurt", prompt(name, HURT[name] + ". Keep all of its glowing light exactly as it is"))


if __name__ == "__main__":
    assert sys.argv[1] == "render", __doc__
    for foe in sys.argv[2:] or HURT:
        render(foe)
