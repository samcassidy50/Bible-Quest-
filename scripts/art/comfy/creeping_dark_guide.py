"""Paint the guide poses of Creeping Dark (John's darkness foe) for Qwen-Image-Edit to redraw.

    python scripts/art/comfy/creeping_dark_guide.py <out.png>

A tall wave of living night, facing left, with two pale eyes under its curling crest. One row of three
1024px cells: rest, rear up, crash down. Read it with gen_qwen_edit.py and CELL=1024. Needs Pillow."""
import math
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

N = 1024
EDGE, DARK, BODY, LIT, RIM = (12, 8, 30), (24, 18, 58), (38, 30, 84), (62, 52, 124), (104, 92, 176)


def spline(pts, closed=True, steps=14):
    n, out = len(pts), []
    for i in range(n if closed else n - 1):
        at = (lambda k: pts[k % n]) if closed else (lambda k: pts[max(0, min(n - 1, k))])
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for s in range(steps):
            t = s / steps
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                                    + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return out


def tendril(pts, w):
    """A smoky lick: a tapering ribbon along a curve."""
    p, left, right = spline(pts, False), [], []
    for i, (x, y) in enumerate(p):
        x1, y1 = p[min(i + 1, len(p) - 1)]
        x0, y0 = p[max(i - 1, 0)]
        a, r = math.atan2(y1 - y0, x1 - x0) + math.pi / 2, w * (1 - i / len(p)) ** 0.8
        left.append((x + math.cos(a) * r, y + math.sin(a) * r))
        right.append((x - math.cos(a) * r, y - math.sin(a) * r))
    return left + right[::-1]


def pose(body, licks, folds, eyes, stars, wide=1.0):
    mask = Image.new("L", (N, N))
    d = ImageDraw.Draw(mask)
    d.polygon(spline(body), fill=255)
    for pts, w in licks:
        d.polygon(tendril(pts, w), fill=255)
    outer = mask.filter(ImageFilter.MaxFilter(13))
    out = Image.new("RGBA", (N, N))
    out.paste(EDGE + (255,), (0, 0), outer)
    tone = Image.new("RGBA", (N, N), BODY + (255,))
    # Darker toward the front hollow and the ground, lit along the back.
    for dx, dy, col, blur in ((-70, 40, DARK, 40), (46, -30, LIT, 22), (16, -10, RIM, 6)):
        moved = ImageChops.offset(mask, -dx, -dy)
        part = ImageChops.subtract(mask, moved).filter(ImageFilter.GaussianBlur(blur))
        tone.paste(col + (255,), (0, 0), part)
    t = ImageDraw.Draw(tone)
    for pts, w, col in folds:
        t.polygon(tendril(pts, w), fill=col + (255,))
    for x, y, r in stars:
        t.ellipse((x - r, y - r, x + r, y + r), fill=(226, 226, 255, 255))
    out.paste(tone, (0, 0), mask)
    glow = Image.new("RGBA", (N, N))
    g = ImageDraw.Draw(glow)
    for x, y, w, h, tilt in eyes:
        g.ellipse((x - w * 1.5, y - h * 1.6, x + w * 1.5, y + h * 1.6), fill=(150, 160, 255, 150))
    out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    e = ImageDraw.Draw(out)
    for x, y, w, h, tilt in eyes:
        e.polygon(spline([(x - w, y + tilt * 0.3), (x - w * 0.2, y - h * 0.5 - tilt * 0.2), (x + w, y - tilt),
                          (x + w * 0.5, y + h * 0.8), (x - w * 0.4, y + h)]), fill=(240, 244, 255, 255), outline=EDGE + (255,))
    return out


REST = pose(
    [(170, 905), (270, 850), (372, 770), (420, 670), (410, 580), (350, 535), (285, 560), (262, 625), (222, 560),
     (222, 440), (290, 310), (420, 205), (580, 175), (720, 245), (800, 380), (836, 560), (870, 740), (930, 860), (960, 905), (560, 922)],
    [([(470, 220), (500, 130), (590, 95), (640, 120)], 40), ([(640, 215), (720, 120), (810, 130)], 40),
     ([(760, 330), (850, 260), (910, 300)], 34), ([(826, 540), (900, 480), (950, 520)], 30),
     ([(260, 870), (150, 860), (80, 895)], 30), ([(850, 720), (930, 690), (968, 730)], 24)],
    [([(700, 270), (760, 480), (740, 700), (800, 880)], 26, LIT), ([(560, 560), (600, 700), (570, 800), (640, 900)], 22, LIT),
     ([(470, 700), (440, 800), (350, 880)], 20, DARK), ([(330, 330), (440, 250), (560, 235)], 18, RIM)],
    [(372, 432, 48, 40, -26), (540, 420, 54, 44, 26)],
    [(660, 520, 7), (700, 640, 5), (610, 640, 6), (520, 790, 5), (680, 790, 7), (780, 800, 5)],
)
REAR = pose(
    [(330, 905), (400, 840), (450, 740), (470, 620), (440, 500), (370, 440), (310, 450), (280, 500), (262, 410),
     (290, 290), (380, 170), (520, 110), (670, 140), (780, 260), (840, 430), (870, 620), (900, 780), (950, 905), (640, 922)],
    [([(520, 150), (560, 60), (650, 40)], 38), ([(680, 180), (770, 80), (860, 95)], 40), ([(800, 330), (890, 250), (950, 290)], 34),
     ([(850, 520), (930, 470), (970, 510)], 28), ([(420, 870), (300, 850), (230, 895)], 28), ([(540, 640), (400, 640), (300, 700), (300, 770)], 34)],
    [([(720, 230), (790, 440), (770, 680), (840, 880)], 26, LIT), ([(590, 520), (640, 680), (610, 790), (680, 900)], 22, LIT),
     ([(380, 240), (470, 170), (590, 170)], 18, RIM)],
    [(420, 330, 50, 44, -30), (590, 320, 56, 48, 30)],
    [(690, 430, 7), (730, 570, 5), (640, 580, 6), (560, 760, 5), (720, 740, 7), (830, 780, 5)],
)
CRASH = pose(
    [(60, 850), (50, 740), (100, 610), (210, 500), (360, 440), (520, 430), (670, 480), (790, 580), (880, 710), (950, 830), (980, 905),
     (640, 920), (440, 905), (390, 830), (320, 770), (240, 770), (190, 830), (170, 905), (110, 915)],
    [([(330, 470), (350, 370), (440, 330)], 38), ([(520, 460), (580, 360), (680, 360)], 40), ([(680, 510), (770, 430), (850, 460)], 36),
     ([(820, 640), (900, 590), (960, 630)], 28), ([(100, 640), (60, 560), (90, 500)], 26)],
    [([(620, 500), (740, 620), (800, 760), (900, 880)], 26, LIT), ([(480, 640), (560, 740), (580, 830), (660, 900)], 22, LIT),
     ([(130, 610), (240, 520), (380, 470)], 18, RIM)],
    [(250, 640, 50, 44, -30), (420, 612, 56, 48, 30)],
    [(560, 600, 7), (640, 700, 6), (500, 780, 5), (720, 780, 7), (820, 830, 5)],
)
sheet = Image.new("RGBA", (N * 3, N))
for i, p in enumerate((REST, REAR, CRASH)):
    sheet.paste(p, (i * N, 0))
sheet.save(sys.argv[1])
