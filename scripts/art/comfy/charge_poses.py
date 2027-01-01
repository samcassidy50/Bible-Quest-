"""Head-down charge attack frames for a side-on beast, posed in code from its one drawn idle frame
(used by smooth_redraw.py build, and by build_heavy.py for the glowing drawing). Redrawing each pose
with Qwen changes the shape from frame to frame; moving one drawing cannot. The head turns with a neck
that bends: the turn fades out across the neck, so head and body never come apart. Each leg below its
round joint is one solid piece turned about that joint's centre; the joint stays on the body over the
top of the leg.

Frames: 1 head dipping, 2 head down and braced, 3, 4 and 8 to 11 the run (six steps the game loops
while the foe crosses the field), 5 the blow, 6 the horn tossed up. Every number is in the 1024px
drawing, facing left; re-measure them if idle-0.png is drawn again."""
import math
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from scipy import ndimage as ndi

SS = 4  # masks are drawn this much larger, for smooth edges

CHARGERS = {
    "rock-rhino": dict(
        head=[(115, 600), (215, 590), (258, 532), (306, 532), (322, 590), (345, 620), (352, 690), (348, 762),
              (326, 802), (292, 826), (255, 852), (188, 868), (140, 800), (115, 700)],
        neck=(372, 770),             # the head turns about this point
        # the part that never turns: between it and the head, the neck bends
        still=[(384, 520), (420, 640), (414, 700), (414, 1024), (1024, 1024), (1024, 0), (384, 0)],
        down=26,                     # degrees the head drops
        stride=30, step=26,          # the run: degrees each leg swings either way, px a foot lifts
        # (outline of the leg below its joint, turning point, front leg?, the round joint stone or None,
        # where in the run's cycle it is); legs further away come first
        legs=[([(318, 820), (420, 820), (412, 900), (437, 962), (316, 962), (340, 890)], (378, 836), True, None, 0.12),
              ([(428, 820), (545, 820), (522, 878), (558, 972), (438, 972), (438, 930), (468, 882)], (481, 817), True,
               (415, 772, 547, 862), 0.0),
              ([(602, 832), (700, 832), (690, 885), (704, 946), (598, 946), (625, 885)], (652, 836), False, None, 0.62),
              ([(742, 820), (848, 820), (828, 878), (850, 968), (732, 968), (760, 882)], (790, 806), False,
               (727, 760, 853, 852), 0.5)],
        dark=(44, 43, 52, 255),      # its far side: rounds off a hip that has no joint stone
        hips=46,                     # how wide
        floor=836,                   # the belly line: only legs and joints are below it
        rear=(800, 950),             # where the dust rises from
        ground=950,
    ),
    "grain-scarab": dict(
        head=[(115, 570), (262, 560), (272, 650), (312, 636), (350, 622), (394, 630), (412, 700), (414, 792),
              (400, 850), (332, 858), (292, 892), (228, 906), (186, 874), (146, 842), (115, 750)],
        neck=(330, 850),
        still=[(400, 560), (412, 660), (420, 760), (408, 850), (408, 1024), (1024, 1024), (1024, 0), (400, 0)],
        down=15,
        stride=24, step=16,
        lift=22,                     # the lowered head is raised this much, to stay off the ground
        dark=(60, 34, 18, 255),
        # the belly, filled in where the legs are taken off it
        belly=[(270, 840), (275, 868), (300, 884), (345, 898), (440, 886), (490, 890), (560, 900), (640, 900),
               (690, 885), (750, 875), (800, 862), (800, 840)],
        legs=[([(812, 820), (830, 820), (854, 842), (860, 862), (892, 878), (894, 908), (850, 908), (836, 880),
                (812, 852)], (818, 838), False, None, 0.35),
              ([(282, 852), (325, 858), (300, 908), (262, 948), (202, 955), (202, 922), (255, 910)], (305, 872), True, None, 0.5),
              ([(368, 862), (425, 862), (432, 898), (482, 938), (482, 958), (428, 958), (388, 922)], (398, 880), True,
               (370, 855, 428, 904), 0.0),
              ([(528, 862), (584, 862), (588, 915), (624, 938), (624, 970), (572, 970), (556, 920)], (554, 884), True,
               (525, 856, 583, 912), 0.5),
              ([(692, 862), (746, 862), (764, 906), (810, 940), (804, 970), (748, 960), (702, 908)], (720, 882), False,
               (691, 855, 747, 906), 0.0),
              ([(792, 855), (848, 868), (904, 930), (898, 954), (846, 952), (814, 906)], (814, 874), False, None, 0.5)],
        rear=(800, 940),
        ground=955,
    ),
}

# frame: head (share of `down`), shift (x, y), legs swung (front, hind; degrees, + is toe forward), legs
# lifted (front, hind; px), dust (share of full size)
POSES = {
    1: (0.45, (10, 0), (0, 0), (0, 0), 0.0),
    2: (1.0, (24, 0), (-9, 8), (0, 0), 0.35),
    5: (1.1, (-22, 0), (10, -8), (0, 0), 0.6),
    6: (-0.45, (-4, 0), (3, -3), (0, 0), 0.0),
}
RUN = (3, 4, 8, 9, 10, 11)          # the run's frames, in order


def stride(spec, t):
    """Where a leg is at time t (0 to 1) of the run: (degrees swung, + is toe forward; px lifted)."""
    a = math.tau * t
    return spec["stride"] * math.cos(a), spec["step"] * max(0.0, -math.sin(a))


def mask(size, poly):
    m = Image.new("L", (size[0] * SS, size[1] * SS))
    ImageDraw.Draw(m).polygon([(x * SS, y * SS) for x, y in poly], fill=255)
    return m.resize(size, Image.LANCZOS)


def only(im, m, keep=True):
    """im inside the mask (or outside it)."""
    empty = Image.new("RGBA", im.size)
    return Image.composite(im, empty, m) if keep else Image.composite(empty, im, m)


def turn(im, angle, about, shift=(0, 0)):
    """im turned anticlockwise about a point, then moved (premultiplied, so edges stay clean)."""
    return (im.convert("RGBa").rotate(angle, Image.BICUBIC, center=about, translate=shift)
            .convert("RGBA"))


def unspecked(im):
    """im without the crumbs of outline left where the head was cut out."""
    a = np.asarray(im).copy()
    lab, n = ndi.label(a[..., 3] > 20)
    sizes = ndi.sum(np.ones_like(lab), lab, np.arange(1, n + 1))
    a[np.isin(lab, 1 + np.flatnonzero(sizes < 1500)), 3] = 0
    return Image.fromarray(a, "RGBA")


def disc(size, box):
    m = Image.new("L", (size[0] * SS, size[1] * SS))
    ImageDraw.Draw(m).ellipse([v * SS for v in box], fill=255)
    return m.resize(size, Image.LANCZOS)


def jointed(body, spec):
    """The drawing -> (the body with its legs taken off below the joints, [leg, pivot, front, phase])."""
    size = body.size
    legs, gone = [], Image.new("L", size)
    # with its whole outline
    outlines = [mask(size, leg[0]).filter(ImageFilter.MaxFilter(11)) for leg in spec["legs"]]
    for i, (_, pivot, front, _, phase) in enumerate(spec["legs"]):
        own = outlines[i]
        for other in outlines[i + 1:]:       # a nearer leg covers part of it
            own = ImageChops.subtract(own, other)
        leg = Image.new("RGBA", size)
        covered = ImageChops.subtract(mask(size, spec["legs"][i][0]), own)
        if np.asarray(covered).sum() > 255 * 400:    # (not the few pixels where two outlines touch)
            leg.paste(spec["dark"], mask=covered)
        leg.alpha_composite(only(body, own))
        if spec.get("hips") and not spec["legs"][i][3]:
            (x, y), r = pivot, spec["hips"]
            hip = Image.new("RGBA", size)
            hip.paste(spec["dark"], mask=disc(size, (x - r, y - r + 6, x + r, y + r + 6)))
            hip.alpha_composite(leg)
            leg = hip
        legs.append((leg, pivot, front, phase))
        if "floor" not in spec:
            gone = ImageChops.lighter(gone, own)
    if "floor" in spec:          # a level belly: everything below it comes off, nothing above
        ImageDraw.Draw(gone).rectangle([0, spec["floor"], size[0], size[1]], fill=255)
        gone = ImageChops.subtract(gone, mask(size, spec["head"]))
    for leg in spec["legs"]:
        if leg[3]:
            gone = ImageChops.subtract(gone, disc(size, leg[3]))
    bare = unspecked(only(body, gone, keep=False))
    if "belly" in spec:
        filled = Image.new("RGBA", size)
        filled.paste(spec["dark"], mask=ImageChops.multiply(gone, mask(size, spec["belly"])))
        filled.alpha_composite(bare)
        bare = filled
    return bare, legs


def bend(im, spec, angle, lift):
    """im with its head turned anticlockwise by `angle` degrees (and raised by `lift` px), the turn
    fading out smoothly between the head and the part that stays still."""
    whole, front = im, max(x for x, _ in spec["still"][:-3]) + 20
    im = im.crop((0, 0, front, im.height))           # nothing behind this moves
    size = im.size
    head, still = (np.asarray(mask(size, spec[k])) > 127 for k in ("head", "still"))
    to_head, to_still = ndi.distance_transform_edt(~head), ndi.distance_transform_edt(~still)
    share = to_still / np.maximum(to_head + to_still, 1e-6)
    share = ndi.gaussian_filter(share * share * (3 - 2 * share), 6)
    yy, xx = np.mgrid[0:size[1], 0:size[0]].astype(float)
    px, py = spec["neck"]
    sx, sy = xx.copy(), yy.copy()
    for _ in range(60):                      # find the point of the drawing that lands on each pixel
        w = ndi.map_coordinates(share, [sy, sx], order=1, mode="nearest")
        t = math.radians(angle) * w
        dx, dy = xx - px, yy + lift * w - py
        nx = px + dx * np.cos(t) - dy * np.sin(t)
        ny = py + dx * np.sin(t) + dy * np.cos(t)
        sx, sy = sx + 0.5 * (nx - sx), sy + 0.5 * (ny - sy)
    a = np.asarray(im.convert("RGBa")).astype(float)
    out = np.dstack([ndi.map_coordinates(a[..., c], [sy, sx], order=1) for c in range(4)])
    out = Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8), "RGBa").convert("RGBA")
    whole = whole.copy()
    whole.paste(out, (0, 0))
    return whole


def puffs(size, spec, amount, seed):
    """Round dust clouds kicked up behind the feet."""
    w, h = size
    layer = Image.new("RGBA", (w * SS, h * SS))
    d = ImageDraw.Draw(layer)
    x, y = spec["rear"][0] + 60, spec["ground"]
    blobs = [(0, -26, 34), (44, -40, 42), (92, -24, 30), (24, -74, 24), (128, -54, 18)]
    if seed:
        blobs = [(12, -32, 40), (66, -52, 34), (108, -28, 36), (50, -88, 18), (146, -40, 14)]
    shapes = [(x + dx * amount, y + dy * amount, r * amount) for dx, dy, r in blobs]
    for grow, colour in ((7, (74, 58, 52, 255)), (0, (214, 196, 168, 255))):
        for cx, cy, r in shapes:
            r += grow
            d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], fill=colour)
    for cx, cy, r in shapes:  # a light top on each puff
        d.ellipse([(cx - r * 0.6) * SS, (cy - r * 0.75) * SS, (cx + r * 0.35) * SS, (cy + r * 0.05) * SS],
                  fill=(236, 224, 200, 255))
    return layer.resize(size, Image.LANCZOS)


def charge_frames(name, drawing, dusty=True):
    """The cut-out idle drawing (RGBA, 1024px) -> {attack frame: posed drawing}, with its dust or without."""
    spec = CHARGERS[name]
    size = drawing.size
    body, legs = jointed(drawing, spec)

    def foot(im):
        return im.getchannel("A").point(lambda v: 255 if v > 110 else 0).getbbox()[3]

    # (head's share of `down`, shift, each leg's (swing, lift), dust, which puffs)
    poses = {i: (share, shift, [(swing[not leg[2]], lifted[not leg[2]]) for leg in legs], dust, i % 2)
             for i, (share, shift, swing, lifted, dust) in POSES.items()}
    for n, i in enumerate(RUN):
        t = n / len(RUN)
        bob = round(-7 + 6 * math.cos(2 * math.tau * t))
        poses[i] = (1.0, (-4, bob), [stride(spec, t + leg[3]) for leg in legs], 0.9 - 0.2 * (n % 2), n % 2)

    frames, bent = {}, {}
    for i, (share, shift, steps, dust, puff) in poses.items():
        out = Image.new("RGBA", size)
        if dust and dusty:
            out.alpha_composite(puffs(size, spec, dust, puff))
        for (leg, pivot, _, _), (swing, lifted) in zip(legs, steps):
            # (turning anticlockwise swings the toe, below the joint, toward the back: hence -swing)
            turned = turn(leg, -swing, pivot)
            dig = max(0, foot(turned) - foot(leg) + min(0, shift[1]))      # never below the ground
            out.alpha_composite(turn(turned, 0, (0, 0), (shift[0], shift[1] - round(dig + lifted))))
        if share not in bent:
            bent[share] = unspecked(bend(body, spec, share * spec["down"], round(spec.get("lift", 0) * max(0, share))))
        out.alpha_composite(turn(bent[share], 0, (0, 0), shift))
        frames[i] = out
    return frames
