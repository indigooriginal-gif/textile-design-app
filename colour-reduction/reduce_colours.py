"""Colour Reduction - Volume 1 of the Textile Design App.

Reduces a scanned or photographed textile design to a fixed number of
flat colours (for screen printing, weaving or colour separations), then
saves the reduced image, a palette swatch card and one separation per colour.

Usage:
    python reduce_colours.py design.jpg --colours 6
    python reduce_colours.py design.jpg --colours 4 --out results --no-dither
"""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw


def reduce_colours(image, n_colours, dither=False):
    """Return the image reduced to n_colours flat colours."""
    rgb = image.convert("RGB")
    dither_mode = Image.Dither.FLOYDSTEINBERG if dither else Image.Dither.NONE
    reduced = rgb.quantize(
        colors=n_colours,
        method=Image.Quantize.MEDIANCUT,
        dither=dither_mode,
    )
    return reduced


def get_palette(reduced):
    """Return [(r, g, b), pixel_count] for each colour, most used first."""
    palette = reduced.getpalette()
    counts = reduced.getcolors()
    colours = []
    for count, index in counts:
        r, g, b = palette[index * 3: index * 3 + 3]
        colours.append(((r, g, b), count, index))
    colours.sort(key=lambda c: c[1], reverse=True)
    return colours


def save_swatch_card(colours, total_pixels, path):
    """Save a swatch card showing each colour, its hex code and coverage."""
    sw, row_h = 120, 50
    card = Image.new("RGB", (sw + 260, row_h * len(colours) + 20), "white")
    draw = ImageDraw.Draw(card)
    for i, (rgb, count, _) in enumerate(colours):
        y = 10 + i * row_h
        draw.rectangle([10, y, 10 + sw, y + row_h - 10], fill=rgb, outline="black")
        hex_code = "#{:02X}{:02X}{:02X}".format(*rgb)
        share = 100 * count / total_pixels
        draw.text((sw + 25, y + 12), f"{hex_code}   {share:5.1f}%", fill="black")
    card.save(path)


def save_separations(reduced, colours, out_dir, stem):
    """Save one black-on-white separation per colour (for screens or plates)."""
    for n, (rgb, _, index) in enumerate(colours, start=1):
        mask = reduced.point(lambda p, i=index: 0 if p == i else 255, mode="L")
        hex_code = "{:02X}{:02X}{:02X}".format(*rgb)
        mask.save(out_dir / f"{stem}_sep{n:02d}_{hex_code}.png")


def main():
    parser = argparse.ArgumentParser(description="Reduce a textile design to N colours.")
    parser.add_argument("image", help="Path to the design image (jpg, png, tif)")
    parser.add_argument("--colours", type=int, default=6, help="Number of colours (2-256)")
    parser.add_argument("--out", default="output", help="Folder for the results")
    parser.add_argument("--dither", action="store_true", help="Use dithering (off by default)")
    parser.add_argument("--no-separations", action="store_true", help="Skip per-colour separations")
    args = parser.parse_args()

    if not 2 <= args.colours <= 256:
        parser.error("--colours must be between 2 and 256")

    src = Path(args.image)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    image = Image.open(src)
    reduced = reduce_colours(image, args.colours, args.dither)
    colours = get_palette(reduced)
    total = reduced.width * reduced.height

    reduced.convert("RGB").save(out_dir / f"{src.stem}_{args.colours}colours.png")
    save_swatch_card(colours, total, out_dir / f"{src.stem}_palette.png")
    if not args.no_separations:
        save_separations(reduced, colours, out_dir, src.stem)

    print(f"Reduced to {len(colours)} colours. Results saved in: {out_dir}/")
    for rgb, count, _ in colours:
        print("  #{:02X}{:02X}{:02X}".format(*rgb), f"{100 * count / total:5.1f}%")


if __name__ == "__main__":
    main()
