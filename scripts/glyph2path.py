"""Extract the treble-clef glyph outline from the Bravura WOFF2 embedded in
index.html and write it as an SVG <path> `d` attribute (plus a metadata line).

Usage: fc-venv/bin/python scripts/glyph2path.py <index.html> <out.json>
"""
import base64
import io
import json
import re
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

TREBLE_CLEF = 0x1D11E  # SMuFL "clefSignG"


def main() -> None:
    html_path, out_path = sys.argv[1], sys.argv[2]
    src = open(html_path, encoding="utf8").read()

    # The bundle inlines fonts as data:font/woff2;charset=utf-8;base64,<data>
    uris = re.findall(r"data:font/woff2;charset=utf-8;base64,([A-Za-z0-9+/=]+)", src)
    print(f"found {len(uris)} embedded woff2 fonts")

    clef_path = None
    for i, b64 in enumerate(uris):
        data = base64.b64decode(b64)
        try:
            font = TTFont(io.BytesIO(data), fontNumber=0)
        except Exception as e:  # noqa: BLE001
            print(f"  font {i}: not parseable ({e})")
            continue
        name = ""
        try:
            name = font["name"].getDebugName(4) or ""
        except Exception:  # noqa: BLE001
            pass
        cmap = font.getBestCmap()
        has_clef = TREBLE_CLEF in cmap
        print(f"  font {i}: name={name!r} glyphs={len(font.getGlyphOrder())} clef={has_clef}")
        if not has_clef:
            continue
        glyph_name = cmap[TREBLE_CLEF]
        gs = font.getGlyphSet()
        pen = SVGPathPen(gs)
        bp = BoundsPen(gs)
        gs[glyph_name].draw(pen)
        gs[glyph_name].draw(bp)
        clef_path = {
            "glyphName": glyph_name,
            "fontName": name,
            "d": pen.getCommands(),
            "bounds": {"xMin": bp.bounds[0], "yMin": bp.bounds[1], "xMax": bp.bounds[2], "yMax": bp.bounds[3]},
            "unitsPerEm": font["head"].unitsPerEm,
            "ascender": font["hhea"].ascent,
            "descender": font["hhea"].descent,
        }
        print(f"  -> glyph {glyph_name}: d length {len(clef_path['d'])}, bounds {clef_path['bounds']}")

    if clef_path is None:
        print("ERROR: no embedded font contains U+1D11E", file=sys.stderr)
        sys.exit(1)

    with open(out_path, "w", encoding="utf8") as f:
        json.dump(clef_path, f)
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
