#!/usr/bin/env python3
"""
Fits the chosen app icon (art/app-icon/heroes-bible.webp, drafted in ChatGPT) to iOS and Android.

    python3 scripts/art/install_app_icon.py            # writes the native icons and
                                                       # art/app-icon/installed-preview.png

iOS takes the picture as it is and rounds the corners. Android launchers cut a circle or squircle
out of the middle 72 of 108dp, so there its edges are carried on outward, softly blurred, with the
sword tip and both faces clear of the mask and the Bible still running off the bottom. Needs Pillow.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'art' / 'app-icon' / 'heroes-bible.webp'
PREVIEW = ROOT / 'art' / 'app-icon' / 'installed-preview.png'
IOS_ICON = ROOT / 'ios/App/App/Assets.xcassets/AppIcon.appiconset/AppIcon-512@2x.png'
ANDROID_RES = ROOT / 'android/app/src/main/res'
DENSITIES = {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}

# Share of the canvas width the picture fills, and where its bottom edge sits (share of height).
SQUARE = (1.0, 1.0)
ADAPTIVE = (70 / 108, 90 / 108)  # the visible 72dp window ends at 90dp


def fitted(art: Image.Image, share: float, bottom: float) -> Image.Image:
    """The picture on a larger square canvas, its edges carried outward and blurred."""
    w = art.width
    size = round(w / share)
    left = (size - w) // 2
    top = round(size * bottom) - w
    canvas = Image.new('RGB', (size, size))
    # Stretch the outermost rows and columns to the canvas edge: sides first, then full-width
    # strips above and below, which fill the corners too.
    canvas.paste(art, (left, top))
    right, below = left + w, top + w
    for edge, near, far in ((left, 0, left), (right - 1, right, size)):
        if far > near:
            strip = canvas.crop((edge, top, edge + 1, below))
            canvas.paste(strip.resize((far - near, w)), (near, top))
    for edge, near, far in ((top, 0, top), (below - 1, below, size)):
        if far > near:
            strip = canvas.crop((0, edge, size, edge + 1))
            canvas.paste(strip.resize((size, far - near)), (0, near))
    # Blur only what was added, so the stretched rows do not show as streaks.
    soft = canvas.filter(ImageFilter.GaussianBlur(w * 0.03))
    soft.paste(art, (left, top))
    return soft


def masked(im: Image.Image, radius: float) -> Image.Image:
    """`im` with rounded corners (`radius` as a share of its width; 0.5 is a circle)."""
    big = Image.new('L', (im.width * 4, im.height * 4), 0)
    ImageDraw.Draw(big).rounded_rectangle(
        (0, 0, big.width - 1, big.height - 1), radius=big.width * radius, fill=255
    )
    out = im.convert('RGBA')
    out.putalpha(big.resize(im.size, Image.LANCZOS))
    return out


def main() -> None:
    art = Image.open(SOURCE).convert('RGB')
    square = fitted(art, *SQUARE)
    adaptive = fitted(art, *ADAPTIVE)
    backing = adaptive.filter(ImageFilter.GaussianBlur(adaptive.width * 0.08))

    # App Store icon: exactly 1024x1024 with no alpha, or the build drops it.
    square.resize((1024, 1024), Image.LANCZOS).save(IOS_ICON)
    for name, k in DENSITIES.items():
        folder = ANDROID_RES / f'mipmap-{name}'
        legacy = (round(48 * k),) * 2
        layer = (round(108 * k),) * 2
        edge = round(adaptive.width * 18 / 108)
        window = adaptive.crop((edge, edge, adaptive.width - edge, adaptive.width - edge))
        square.resize(legacy, Image.LANCZOS).convert('RGBA').save(folder / 'ic_launcher.png')
        masked(window.resize(legacy, Image.LANCZOS), 0.5).save(folder / 'ic_launcher_round.png')
        adaptive.resize(layer, Image.LANCZOS).convert('RGBA').save(
            folder / 'ic_launcher_foreground.png'
        )
        backing.resize(layer, Image.LANCZOS).convert('RGBA').save(
            folder / 'ic_launcher_background.png'
        )

    sheet = Image.new('RGB', (1040, 320), (32, 34, 42))
    x = 32
    for im, radius, size in (
        (square, 0.2237, 256),
        (window, 0.5, 256),
        (window, 0.3, 256),
        (square, 0.2237, 60),
        (window, 0.5, 48),
    ):
        tile = masked(im.resize((size, size), Image.LANCZOS), radius)
        sheet.paste(tile, (x, 32), tile)
        x += size + 32
    sheet.save(PREVIEW)
    print('installed', SOURCE.relative_to(ROOT), 'for iOS and Android; see', PREVIEW.relative_to(ROOT))


if __name__ == '__main__':
    main()
