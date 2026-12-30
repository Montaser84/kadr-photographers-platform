#!/usr/bin/env python3
"""Regenerate every Kadr brand icon from the original geometric-K design.

The mark (see web-backend/assets/kadr-logo.svg) is an original Kadr logo:
a soft rounded "K" (thick strokes, fully rounded caps, no sharp points)
in a sky-to-navy blue gradient on a white rounded tile, with gold
viewfinder corners (the website accent) and a big camera lens at its heart. It is drawn here with
Pillow so CI/server deploys can rebuild the binary PNGs, which the GitHub
connector used for code pushes cannot upload.

Usage:  python3 tools/generate_brand_icons.py
Requires: Pillow (pip install Pillow)
"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SS = 4  # supersampling factor for smooth edges
STOPS = [(0.0, (94, 208, 245)), (0.48, (29, 127, 224)), (1.0, (10, 46, 110))]


def _lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _gradient(size):
    small = 64
    img = Image.new("RGB", (small, small))
    px = img.load()
    for y in range(small):
        for x in range(small):
            t = (x + y) / (2 * (small - 1))
            for (t0, c0), (t1, c1) in zip(STOPS, STOPS[1:]):
                if t0 <= t <= t1:
                    px[x, y] = _lerp(c0, c1, (t - t0) / (t1 - t0))
                    break
    return img.resize((size, size), Image.BILINEAR)


def draw_mark(size, tile=True, pad_ratio=0.0):
    """Draw the Kadr mark at `size` px. pad_ratio shrinks the mark inside
    the canvas (used for Android adaptive-icon safe zone)."""
    big = size * SS
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if tile:
        d.rounded_rectangle([8 * SS * size / 512, 8 * SS * size / 512,
                             big - 8 * SS * size / 512, big - 8 * SS * size / 512],
                            radius=128 * SS * size / 512, fill=(255, 255, 255, 255),
                            outline=(232, 223, 206, 255), width=max(1, round(4 * SS * size / 512)))
    # Mark mask in 512-space, optionally padded toward the centre.
    mask = Image.new("L", (big, big), 0)
    md = ImageDraw.Draw(mask)
    scale = (1 - 2 * pad_ratio) * big / 512
    off = pad_ratio * big

    def pts(coords):
        return [(off + x * scale, off + y * scale) for x, y in coords]

    # Soft K: thick rounded-cap strokes instead of sharp polygons.
    def stroke(p1, p2, width):
        a, b = pts([p1, p2])
        md.line([a, b], fill=255, width=max(1, round(width * scale)))
        for cx, cy in (a, b):
            r = width * scale / 2
            md.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)

    stroke((168, 150), (150, 362), 62)
    stroke((205, 240), (394, 150), 58)
    stroke((215, 272), (394, 362), 58)
    img.paste(_gradient(big), (0, 0), mask)
    # Viewfinder corners (photography touch), drawn over the tile.
    if tile:
        w = max(1, round(18 * scale))
        col = (184, 124, 50, 255)  # website gold accent
        def corner(points):
            xy = [(off + x * scale, off + y * scale) for x, y in points]
            d.line(xy, fill=col, width=w, joint="curve")
            for cx, cy in (xy[0], xy[-1]):  # rounded line caps
                r = w / 2
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
        corner([(62, 138), (62, 104), (64, 86), (76, 72), (88, 64), (104, 62), (138, 62)])
        corner([(374, 62), (408, 62), (424, 64), (438, 74), (448, 88), (450, 104), (450, 138)])
        corner([(450, 374), (450, 408), (448, 424), (438, 438), (424, 448), (408, 450), (374, 450)])
        corner([(138, 450), (104, 450), (88, 448), (74, 438), (64, 424), (62, 408), (62, 374)])
    # Big camera lens at the heart of the K: white halo, navy ring,
    # gradient glass (concentric lerp), dark aperture, highlight.
    cx, cy = off + 272 * scale, off + 256 * scale
    def disc(r, color, x=None, y=None):
        rr = r * scale
        x = cx if x is None else off + x * scale
        y = cy if y is None else off + y * scale
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=color)
    disc(114, (255, 255, 255, 255))
    disc(104, (10, 46, 110, 255))
    glass = [(0.0, (189, 235, 255)), (0.35, (63, 169, 232)),
             (0.72, (20, 86, 184)), (1.0, (7, 31, 77))]
    steps = 42
    for i in range(steps, -1, -1):
        t = i / steps
        for (t0, c0), (t1, c1) in zip(glass, glass[1:]):
            if t0 <= t <= t1:
                col = _lerp(c0, c1, (t - t0) / (t1 - t0))
                break
        disc(84 * t if t else 2, col + (255,))
    disc(44, (4, 20, 47, 255))
    rr = 44 * scale
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
              outline=(94, 208, 245, 140), width=max(1, round(5 * scale)))
    # Highlight: soft white ellipse, upper-left of the glass.
    hx, hy = off + 238 * scale, off + 218 * scale
    hl = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse(
        [hx - 30 * scale, hy - 15 * scale, hx + 30 * scale, hy + 15 * scale],
        fill=(255, 255, 255, 217))
    img.alpha_composite(hl.rotate(32, resample=Image.BICUBIC, center=(hx, hy)))
    disc(9, (159, 227, 255, 204), x=306, y=300)
    return img.resize((size, size), Image.LANCZOS)


def save(img, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)
    print("wrote", path.relative_to(ROOT), img.size)


def main():
    # Website / PWA
    for px in (192, 512):
        save(draw_mark(px), ROOT / f"web-backend/assets/icon-{px}.png")
    # Android launcher (legacy mipmaps)
    for density, px in [("mdpi", 48), ("hdpi", 72), ("xhdpi", 96),
                        ("xxhdpi", 144), ("xxxhdpi", 192)]:
        res = ROOT / f"mobile-flutter/android/app/src/main/res/mipmap-{density}"
        save(draw_mark(px), res / "ic_launcher.png")
        # Adaptive-icon foreground: transparent, mark inside safe zone.
        save(draw_mark(round(px * 2.25), tile=False, pad_ratio=0.16),
             res / "ic_launcher_foreground.png")
    # iOS AppIcon set (also regenerable on macOS via ios/generate_app_icons.sh)
    ios = ROOT / "mobile-flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset"
    for name, px in [("Icon-App-20x20@1x.png", 20), ("Icon-App-20x20@2x.png", 40),
                     ("Icon-App-20x20@3x.png", 60), ("Icon-App-29x29@1x.png", 29),
                     ("Icon-App-29x29@2x.png", 58), ("Icon-App-29x29@3x.png", 87),
                     ("Icon-App-40x40@1x.png", 40), ("Icon-App-40x40@2x.png", 80),
                     ("Icon-App-40x40@3x.png", 120), ("Icon-App-60x60@2x.png", 120),
                     ("Icon-App-60x60@3x.png", 180), ("Icon-App-76x76@1x.png", 76),
                     ("Icon-App-76x76@2x.png", 152), ("Icon-App-83.5x83.5@2x.png", 167),
                     ("Icon-App-1024x1024@1x.png", 1024)]:
        # iOS icons must be opaque: flatten onto white.
        icon = draw_mark(px)
        flat = Image.new("RGB", (px, px), (255, 255, 255))
        flat.paste(icon, (0, 0), icon)
        save(flat, ios / name)


if __name__ == "__main__":
    main()
