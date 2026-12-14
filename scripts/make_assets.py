#!/usr/bin/env python3
"""Generate TerraPulse icons, Open Graph image and README screenshots.

Optional developer tooling — the site itself has no build step and does not
depend on Python. Requires Pillow.

    python scripts/make_assets.py
    python scripts/make_assets.py --og shot.png --shots desktop.png mobile.png tour.png
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"

INK = (233, 242, 255, 255)
MUTED = (150, 175, 200, 255)
FAINT = (91, 110, 136, 255)


def vertical_gradient(size, top, bottom, gamma=1.0):
    w, h = size
    grad = Image.linear_gradient("L").resize((w, h), Image.LANCZOS)
    if gamma != 1.0:
        grad = grad.point(lambda v: int(255 * ((v / 255.0) ** gamma)))
    top_img = Image.new("RGBA", size, top)
    bottom_img = Image.new("RGBA", size, bottom)
    return Image.composite(bottom_img, top_img, grad)


def disc(size, r, inner, outer, center):
    """A soft radial disc of radius r, composited on a transparent size canvas."""
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = 2 * r
    grad = Image.radial_gradient("L").resize((d, d), Image.LANCZOS)
    inner_img = Image.new("RGBA", (d, d), inner)
    outer_img = Image.new("RGBA", (d, d), outer)
    ball = Image.composite(outer_img, inner_img, grad)
    mask = Image.new("L", (d, d), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, d - 1, d - 1), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(0.7))
    from PIL import ImageChops
    ball.putalpha(ImageChops.multiply(ball.getchannel("A"), mask))
    layer.alpha_composite(ball, (center[0] - r, center[1] - r))
    return layer


def make_icon(size=512, maskable=False):
    s = size / 512.0
    cx = cy = size // 2

    base = vertical_gradient((size, size), (8, 21, 36, 255), (2, 4, 10, 255))

    # Outer cyan halo
    halo = disc(size, int(210 * s), (60, 190, 255, 70), (60, 190, 255, 0), (cx, cy))
    halo = halo.filter(ImageFilter.GaussianBlur(int(20 * s)))
    base.alpha_composite(halo)

    # Planet: lit from above, deep blue at the bottom
    r = int(150 * s)
    ball = vertical_gradient((2 * r, 2 * r), (120, 232, 255, 255), (3, 12, 28, 255), gamma=0.55)
    mask = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(max(0.6, 1.2 * s)))
    ball.putalpha(mask)
    base.alpha_composite(ball, (cx - r, cy - r))

    # Specular highlight
    spec = disc(size, int(44 * s), (255, 255, 255, 135), (255, 255, 255, 0),
                (int(cx - 46 * s), int(cy - 50 * s)))
    spec = spec.filter(ImageFilter.GaussianBlur(int(9 * s)))
    base.alpha_composite(spec)

    # Orbital ring
    ring = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse(
        (int(cx - 214 * s), int(cy - 62 * s), int(cx + 214 * s), int(cy + 62 * s)),
        outline=(169, 236, 255, 170), width=max(2, int(6 * s))
    )
    ring = ring.rotate(-12, resample=Image.BICUBIC)
    glow = ring.filter(ImageFilter.GaussianBlur(int(4 * s)))
    base.alpha_composite(glow)
    base.alpha_composite(ring)

    # Rim light
    rim = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(rim).ellipse(
        (int(cx - 150 * s), int(cy - 150 * s), int(cx + 150 * s), int(cy + 150 * s)),
        outline=(190, 245, 255, 90), width=max(1, int(2 * s))
    )
    base.alpha_composite(rim)

    if maskable:
        # Keep the artwork inside the 80% safe zone on a full-bleed background.
        full = vertical_gradient((size, size), (8, 21, 36, 255), (2, 4, 10, 255))
        inner = base.resize((int(size * 0.8), int(size * 0.8)), Image.LANCZOS)
        full.alpha_composite(inner, ((size - inner.width) // 2, (size - inner.height) // 2))
        base = full

    return base


def draw_tracked(draw, xy, text, font, fill, tracking=0):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + tracking


def make_og(shot_path, out_path):
    shot = Image.open(shot_path).convert("RGB")
    W, H = 1200, 630

    # Globe anchored to the right so the type has a clean field on the left.
    card = vertical_gradient((W, H), (7, 14, 26, 255), (2, 4, 10, 255))
    scale = H / shot.height
    sw = int(shot.width * scale)
    globe = shot.resize((sw, H), Image.LANCZOS).convert("RGBA")
    card.alpha_composite(globe, (W - sw + 70, 0))

    # Darken the left half for the type, and the bottom for the footer.
    left = Image.new("L", (W, H), 0)
    ld = ImageDraw.Draw(left)
    for x in range(W):
        a = int(245 * max(0.0, 1.0 - x / (W * 0.72)))
        ld.line([(x, 0), (x, H)], fill=a)
    shade = Image.new("RGBA", (W, H), (3, 7, 14, 255))
    shade.putalpha(left)
    card.alpha_composite(shade)

    bottom = Image.new("L", (W, H), 0)
    bd = ImageDraw.Draw(bottom)
    for y in range(H):
        bd.line([(0, y), (W, y)], fill=int(180 * max(0.0, (y - H * 0.62) / (H * 0.38))))
    bshade = Image.new("RGBA", (W, H), (2, 4, 10, 255))
    bshade.putalpha(bottom)
    card.alpha_composite(bshade)

    d = ImageDraw.Draw(card)
    bold = ImageFont.truetype(FONT_BOLD, 54)
    reg = ImageFont.truetype(FONT_REG, 21)
    small = ImageFont.truetype(FONT_REG, 15)
    mono = ImageFont.truetype(FONT_MONO, 14)
    word = ImageFont.truetype(FONT_BOLD, 18)
    value_font = ImageFont.truetype(FONT_BOLD, 30)
    label_font = ImageFont.truetype(FONT_REG, 12)

    # Brand mark (masked to a badge so the icon tile does not show as a square)
    mark_size = 72
    mark = make_icon(mark_size)
    mark_mask = Image.new("L", (mark_size, mark_size), 0)
    ImageDraw.Draw(mark_mask).ellipse((0, 0, mark_size - 1, mark_size - 1), fill=255)
    mark_mask = mark_mask.filter(ImageFilter.GaussianBlur(0.6))
    mark.putalpha(mark_mask)
    card.alpha_composite(mark, (64, 56))
    draw_tracked(d, (150, 76), "TERRAPULSE", word, INK, 5)

    d.text((64, 170), "Seventy-four years,", font=bold, fill=INK)
    d.text((64, 232), "one planet.", font=bold, fill=(170, 226, 255))
    d.text((66, 312), "Four climate indicators on a living globe, 1950–2024.", font=reg, fill=MUTED)

    d.line((66, 368, 520, 368), fill=(92, 225, 255, 90), width=1)

    metrics = [
        ("CO₂", "424.9", "ppm"),
        ("TEMP", "+1.28", "°C"),
        ("SEA ICE", "4.28", "Mkm²"),
        ("FOREST", "40.4", "Mkm²"),
    ]
    for i, (label, value, unit) in enumerate(metrics):
        x = 66 + (i % 2) * 236
        y = 400 + (i // 2) * 92
        d.text((x, y), label, font=label_font, fill=FAINT)
        d.text((x, y + 20), value, font=value_font, fill=INK)
        vw = d.textlength(value, font=value_font)
        d.text((x + vw + 6, y + 36), unit, font=small, fill=MUTED)

    d.text((66, 584), "Illustrative reconstruction · NOAA · NASA · NSIDC · FAO", font=mono, fill=FAINT)

    card.convert("RGB").save(out_path, "JPEG", quality=88, optimize=True, progressive=True)


def to_webp(src, dst, width=None, quality=82):
    img = Image.open(src).convert("RGB")
    if width and img.width > width:
        img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
    img.save(dst, "WEBP", quality=quality, method=6)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--og", help="screenshot used as the OG background")
    ap.add_argument("--shots", nargs=3, metavar=("DESKTOP", "MOBILE", "TOUR"))
    args = ap.parse_args()

    ASSETS.mkdir(exist_ok=True)
    for size, name in ((192, "icon-192.png"), (512, "icon-512.png"), (180, "icon-180.png")):
        make_icon(size).save(ASSETS / name, "PNG", optimize=True)
    make_icon(512, maskable=True).save(ASSETS / "icon-maskable-512.png", "PNG", optimize=True)
    print("icons written to", ASSETS)

    if args.og:
        make_og(args.og, ASSETS / "og.jpg")
        print("og.jpg written")

    if args.shots:
        desktop, mobile, tour = args.shots
        to_webp(desktop, ASSETS / "screenshot-desktop.webp", width=1440)
        to_webp(mobile, ASSETS / "screenshot-mobile.webp", width=780)
        to_webp(tour, ASSETS / "screenshot-tour.webp", width=1440)
        print("screenshots written")


if __name__ == "__main__":
    main()
