#!/usr/bin/env python3
"""Regenerate every Kadr brand icon from the golden-frame design.

The mark (see web-backend/assets/kadr-logo.svg) is an original Kadr logo:
a golden photography frame with thick viewfinder corners (the "kadr")
and a big camera lens dead centre, on the site's dark charcoal tile.
Soft rounded shapes only, no letter and no stripes. It is drawn here
with Pillow so CI/server deploys can rebuild the binary PNGs, which the
GitHub connector used for code pushes cannot upload.

Usage:  python3 tools/generate_brand_icons.py
Requires: Pillow (pip install Pillow)
"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SS = 4  # supersampling factor for smooth edges
GOLD_STOPS = [(0.0, (246, 220, 172)), (0.38, (217, 160, 86)),
              (0.72, (184, 124, 50)), (1.0, (233, 192, 122))]
TILE = (24, 24, 22)  # site theme colour #181816


def _lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _stops_color(stops, t):
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t0 <= t <= t1:
            return _lerp(c0, c1, (t - t0) / (t1 - t0))
    return stops[-1][1]


def _gold_gradient(size):
    small = 64
    img = Image.new("RGB", (small, small))
    px = img.load()
    for y in range(small):
        for x in range(small):
            px[x, y] = _stops_color(GOLD_STOPS, (x + y) / (2 * (small - 1)))
    return img.resize((size, size), Image.BILINEAR)


def draw_mark(size, tile=True, pad_ratio=0.0):
    """Draw the Kadr mark at `size` px. pad_ratio shrinks the mark inside
    the canvas (used for Android adaptive-icon safe zone)."""
    big = size * SS
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    scale = (1 - 2 * pad_ratio) * big / 512
    off = pad_ratio * big

    def xy(x, y):
        return (off + x * scale, off + y * scale)

    def box(x0, y0, x1, y1):
        return [off + x0 * scale, off + y0 * scale,
                off + x1 * scale, off + y1 * scale]

    if tile:
        # Dark charcoal tile with a soft radial lift toward the centre.
        tile_mask = Image.new("L", (big, big), 0)
        ImageDraw.Draw(tile_mask).rounded_rectangle(
            box(8, 8, 504, 504), radius=128 * scale, fill=255)
        lift = Image.new("RGB", (big, big), TILE)
        ld = ImageDraw.Draw(lift)
        for i in range(48, -1, -1):
            t = i / 48
            col = _lerp((42, 39, 33), (18, 17, 16), t)
            r = 360 * t
            ld.ellipse(box(256 - r, 215 - r, 256 + r, 215 + r), fill=col)
        img.paste(lift, (0, 0), tile_mask)

    gold = _gold_gradient(big)

    def paste_masked(mask):
        img.paste(gold, (0, 0), mask)

    # Thin golden frame + thick viewfinder corners, as one gold mask.
    frame = Image.new("L", (big, big), 0)
    fd = ImageDraw.Draw(frame)
    fd.rounded_rectangle(box(58, 58, 454, 454), radius=76 * scale,
                         outline=235, width=max(1, round(13 * scale)))
    w = max(1, round(27 * scale))

    def corner(cx, cy, start, end, tail_a, tail_b):
        # Rounded arc at the frame corner plus short straight tails.
        fd.arc(box(cx - 76, cy - 76, cx + 76, cy + 76), start=start, end=end,
               fill=255, width=w)
        for p1, p2 in (tail_a, tail_b):
            a, b = xy(*p1), xy(*p2)
            fd.line([a, b], fill=255, width=w)
            # Rounded cap only at the free end (p2), like the SVG stroke.
            r = w / 2
            fd.ellipse([b[0] - r, b[1] - r, b[0] + r, b[1] + r], fill=255)

    corner(134, 134, 180, 270, ((58, 134), (58, 182)), ((134, 58), (182, 58)))
    corner(378, 134, 270, 360, ((378, 58), (330, 58)), ((454, 134), (454, 182)))
    corner(378, 378, 0, 90, ((454, 378), (454, 330)), ((378, 454), (330, 454)))
    corner(134, 378, 90, 180, ((134, 454), (182, 454)), ((58, 378), (58, 330)))
    paste_masked(frame)
    d = ImageDraw.Draw(img)

    # The lens, dead centre: gold ring, dark barrel, gradient glass,
    # aperture, highlight.
    def disc(r, color, x=256, y=256):
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=color)

    ring = Image.new("L", (big, big), 0)
    ImageDraw.Draw(ring).ellipse(box(134, 134, 378, 378), fill=255)
    paste_masked(ring)
    d = ImageDraw.Draw(img)
    disc(106, (13, 12, 10, 255))
    d.ellipse(box(150, 150, 362, 362), outline=(246, 220, 172, 128),
              width=max(1, round(4 * scale)))
    glass = [(0.0, (255, 233, 190)), (0.3, (201, 143, 61)),
             (0.62, (92, 61, 22)), (1.0, (22, 14, 4))]
    steps = 42
    for i in range(steps, -1, -1):
        t = i / steps
        # Offset the bright core toward the upper-left like the SVG.
        disc(90 * t if t else 2, _stops_color(glass, t) + (255,),
             x=256 - 26 * (1 - t), y=256 - 30 * (1 - t))
    # Aperture-blade arcs inside the glass.
    for start, end in ((270, 330), (30, 90), (150, 210)):
        d.arc(box(196, 196, 316, 316), start=start, end=end,
              fill=(255, 233, 190, 90), width=max(1, round(6 * scale)))
    disc(44, (7, 5, 3, 255))
    d.ellipse(box(212, 212, 300, 300), outline=(233, 192, 122, 166),
              width=max(1, round(5 * scale)))
    # Highlight: soft white ellipse, upper-left of the glass.
    hx, hy = xy(222, 216)
    hl = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse(
        [hx - 31 * scale, hy - 16 * scale, hx + 31 * scale, hy + 16 * scale],
        fill=(255, 255, 255, 224))
    img.alpha_composite(hl.rotate(32, resample=Image.BICUBIC, center=(hx, hy)))
    d = ImageDraw.Draw(img)
    disc(9, (255, 233, 190, 217), x=292, y=302)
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
        # iOS icons must be opaque: flatten onto the dark tile colour.
        icon = draw_mark(px)
        flat = Image.new("RGB", (px, px), TILE)
        flat.paste(icon, (0, 0), icon)
        save(flat, ios / name)


if __name__ == "__main__":
    main()
