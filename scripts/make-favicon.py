"""Build the favicon SVGs: the real Bravura treble-clef glyph (extracted from
the engine-embedded font) on a rounded square, in light and dark variants.

The page is black-on-white in light mode and white-on-black in dark mode, so
the favicon mirrors it: a white tile with ink clef, and a black tile with a
white clef. index.html links both, selected by the <link media> attribute.

Usage: fc-venv/bin/python scripts/make-favicon.py <clef.json> <out-dir>
"""
import json
import os
import sys

SIZE = 64.0  # canvas units
PAD = 6.0    # vertical padding around the glyph
RADIUS = 14.0

VARIANTS = {
    # name: (tile fill, glyph fill)
    "light": ("#ffffff", "#111111"),
    "dark": ("#000000", "#ffffff"),
}


def main() -> None:
    clef_path, out_dir = sys.argv[1], sys.argv[2]
    g = json.load(open(clef_path, encoding="utf8"))
    b = g["bounds"]

    # Glyph box in font units (y-up). Fit it into the canvas with vertical
    # padding; SVG y is down, so flip vertically via scale(s, -s).
    gw = b["xMax"] - b["xMin"]
    gh = b["yMax"] - b["yMin"]
    s = (SIZE - 2 * PAD) / gh
    tx = (SIZE - gw * s) / 2 - b["xMin"] * s
    ty = PAD + b["yMax"] * s  # glyph top (yMax) lands at PAD after the flip
    transform = f"translate({tx:.3f} {ty:.3f}) scale({s:.6f} {-s:.6f})"

    os.makedirs(out_dir, exist_ok=True)
    for name, (bg, fg) in VARIANTS.items():
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
  <rect fill="{bg}" width="64" height="64" rx="{RADIUS:g}" />
  <path fill="{fg}" d="{g['d']}" transform="{transform}" />
</svg>
"""
        out = os.path.join(out_dir, f"favicon-{name}.svg")
        with open(out, "w", encoding="utf8") as f:
            f.write(svg)
        print(f"wrote {out} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
