"""Head-down charge attack frames for a side-on beast, posed in code from its one drawn idle frame
(used by smooth_redraw.py build). Redrawing each pose with Qwen changes the shape from frame to
frame; moving one drawing cannot. The head is a cut-out turned about the neck. Each leg below its round
joint is one solid piece turned about that joint's centre; the joint stays on the body over the top of
the leg, so nothing stretches and no gap opens.

Frames: 1 head dipping, 2 head down and braced, 3 and 4 the gallop (the game loops them while the
foe crosses the field), 5 the blow, 6 the horn tossed up. Every number is in the 1024px drawing,
facing left; re-measure them if idle-0.png is drawn again."""
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from scipy import ndimage as ndi

SS = 4  # masks are drawn this much larger, for smooth edges
INK = (30, 22, 40, 255)

CHARGERS = {
    "rock-rhino": dict(
        head=[(115, 600), (215, 590), (258, 532), (306, 532), (322, 590), (345, 620), (352, 690), (348, 762),
              (326, 802), (292, 826), (255, 852), (188, 868), (140, 800), (115, 700)],
        neck=(335, 725),             # the head turns about this point
        fill=(285, 645, 425, 835), fill_colour=(62, 60, 68, 255),
        down=34,                     # degrees the head drops
        # (outline of the leg below its joint, turning point, front leg?, the round joint stone or None)
        legs=[([(318, 820), (420, 820), (412, 900), (437, 962), (316, 962), (340, 890)], (378, 836), True, None),
              ([(428, 820), (545, 820), (522, 878), (558, 972), (438, 972), (438, 930), (468, 882)], (481, 817), True,
               (415, 772, 547, 862)),
              ([(602, 832), (700, 832), (690, 885), (704, 946), (598, 946), (625, 885)], (652, 836), False, None),
              ([(742, 820), (848, 820), (828, 878), (850, 968), (732, 968), (760, 882)], (790, 806), False,
               (727, 760, 853, 852))],
        floor=836,                   # the belly line: only legs and joints are below it
        rear=(800, 950),             # where the dust rises from
        ground=950,
    ),
    "grain-scarab": dict(
        head=[(115, 570), (262, 560), (272, 650), (312, 636), (350, 622), (394, 630), (412, 700), (414, 792),
              (400, 850), (332, 858), (292, 892), (228, 906), (186, 874), (146, 842), (115, 750)],
        neck=(390, 775),
        fill=(335, 645, 465, 870), fill_colour=(92, 56, 24, 255), ink=(38, 22, 14, 255),
        down=17,
        lift=22,                     # the lowered head is raised this much, to stay off the ground
        under=(850, 893, (60, 34, 18, 255)),
        belly=(275, 820, 440, 893),  # underside behind the head, seen when it is tossed up
        legs=[([(282, 852), (325, 858), (300, 908), (262, 948), (202, 955), (202, 922), (255, 910)], (305, 872), True, None),
              ([(368, 862), (425, 862), (432, 898), (482, 938), (482, 958), (428, 958), (388, 922)], (398, 880), True,
               (370, 855, 428, 904)),
              ([(528, 862), (584, 862), (588, 915), (624, 938), (624, 970), (572, 970), (556, 920)], (554, 884), True,
               (525, 856, 583, 912)),
              ([(692, 862), (746, 862), (764, 906), (810, 940), (804, 970), (748, 960), (702, 908)], (720, 882), False,
               (691, 855, 747, 906)),
              ([(792, 855), (848, 868), (904, 930), (898, 954), (846, 952), (814, 906)], (814, 874), False, None)],
        rear=(800, 940),
        ground=955,
    ),
}

# frame: head (share of `down`), shift (x, y), legs swung (front, hind; degrees, + is toe forward), legs
# lifted (front, hind; px), dust (share of full size)
POSES = {
    1: (0.45, (10, 0), (0, 0), (0, 0), 0.0),
    2: (1.0, (24, 0), (-9, 8), (0, 0), 0.35),
    3: (1.0, (-6, -10), (16, -16), (10, 0), 0.8),
    4: (1.0, (-2, -4), (-14, 14), (0, 10), 1.0),
    5: (1.1, (-22, 0), (10, -8), (0, 0), 0.6),
    6: (-0.45, (-4, 0), (3, -3), (0, 0), 0.0),
}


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
    """The headless drawing -> (the body with its legs taken off below the joints, [leg, pivot, front])."""
    size = body.size
    outlines = [mask(size, poly) for poly, _, _, _ in spec["legs"]]
    legs, gone = [], Image.new("L", size)
    for i, (_, pivot, front, joint) in enumerate(spec["legs"]):
        own = outlines[i].filter(ImageFilter.MaxFilter(11))          # with its whole outline
        for j, other in enumerate(outlines):
            if j != i:
                own = ImageChops.subtract(own, other)
        legs.append((only(body, own), pivot, front))
        if "floor" not in spec:
            gone = ImageChops.lighter(gone, own)
    if "floor" in spec:          # a level belly: everything below it comes off, nothing above
        ImageDraw.Draw(gone).rectangle([0, spec["floor"], size[0], size[1]], fill=255)
    for *_, joint in spec["legs"]:
        if joint:
            gone = ImageChops.subtract(gone, disc(size, joint))
    body = only(body, gone, keep=False)
    return unspecked(body), legs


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


def charge_frames(name, drawing):
    """The cut-out idle drawing (RGBA, 1024px) -> {attack frame: posed drawing}."""
    spec = CHARGERS[name]
    size = drawing.size
    head_mask = mask(size, spec["head"])
    head = only(drawing, head_mask)
    for poly, *_ in spec["legs"]:            # a front leg stays out from under the chin
        head = only(head, mask(size, poly), keep=False)
    body, legs = jointed(only(drawing, head_mask, keep=False), spec)

    if "under" in spec:
        y0, y1, colour = spec["under"]
        band = mask(size, [(0, y0), (size[0], y0), (size[0], y1), (0, y1)])
        taken = ImageChops.subtract(only(drawing, head_mask, keep=False).getchannel("A"), body.getchannel("A"))
        backing = Image.new("RGBA", size, colour)
        backing.putalpha(ImageChops.multiply(taken, band))

    # a neck under the head, so turning it never opens a hole to the background
    neck = Image.new("RGBA", (size[0] * SS, size[1] * SS))
    d = ImageDraw.Draw(neck)
    x0, y0, x1, y1 = spec["fill"]
    d.ellipse([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=spec["fill_colour"], outline=spec.get("ink", INK), width=10 * SS)
    if "belly" in spec:
        x0, y0, x1, y1 = spec["belly"]
        d.ellipse([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=spec["fill_colour"], outline=spec["ink"], width=10 * SS)
    neck = neck.resize(size, Image.LANCZOS)

    frames = {}
    for i, (share, shift, swing, lifted, dust) in POSES.items():
        out = Image.new("RGBA", size)
        if dust:
            out.alpha_composite(puffs(size, spec, dust, i % 2))
        # (turning anticlockwise swings the toe, below the joint, toward the back: hence -swing)
        if "under" in spec:      # underside colour behind the leg tops, so no slit shows the sky
            out.alpha_composite(turn(backing, 0, (0, 0), shift))
        for leg, pivot, front in legs:
            side = 0 if front else 1
            out.alpha_composite(turn(leg, -swing[side], pivot, (shift[0], shift[1] - lifted[side])))
        upper = Image.new("RGBA", size)
        upper.alpha_composite(neck)
        upper.alpha_composite(body)
        lift = (0, -round(spec.get("lift", 0) * max(0, share)))
        upper.alpha_composite(turn(head, share * spec["down"], spec["neck"], lift))
        out.alpha_composite(turn(upper, 0, (0, 0), shift))
        frames[i] = out
    return frames
