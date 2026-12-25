#!/usr/bin/env python3
"""Export the mark, badges, app icons and lockups from UEFProIcons-Regular.ttf as SVG.

The default colour scheme goes to icons/svg, the others to icons/svg/<scheme> under the same
file names. Lockups come twice: the name in the app colour for light pages (lockup-*.svg)
and in white for dark pages (lockup-*-white.svg). Badges carry a white name on both.
"""
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from build_icons import APPS, FOREGROUND, PALETTE_INDEX, tile_entry

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "icons" / "svg"
f = TTFont(ROOT / "fonts/icons/UEFProIcons-Regular.ttf")
gs, glyf = f.getGlyphSet(), f["glyf"]


def export(path, glyph, palette, text_colour=None):
    layers = f["COLR"].ColorLayers.get(glyph)
    parts = [(l.name, l.colorID) for l in layers] if layers else [(glyph, FOREGROUND)]
    g, body = glyf[glyph], ""
    if not layers:  # badge: back the cut-out name with white, or it vanishes on dark pages
        i = 160  # stay inside the pill so no white edge shows
        body = (f'<rect fill="#FFFFFF" x="{g.xMin + i}" y="{i - g.yMax}" width="{g.xMax - g.xMin - 2 * i}"'
                f' height="{g.yMax - g.yMin - 2 * i}" rx="360"/>')
    for name, index in parts:
        pen = SVGPathPen(gs, ntos=lambda v: str(round(v)))
        gs[name].draw(TransformPen(pen, (1, 0, 0, -1, 0, 0)))
        body += f'<path fill="{text_colour if index == FOREGROUND else palette[index]}" d="{pen.getCommands()}"/>'
    box = f"{g.xMin} {-g.yMax} {g.xMax - g.xMin} {g.yMax - g.yMin}"
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}">{body}</svg>\n')


for scheme, index in PALETTE_INDEX.items():
    folder = SVG if scheme == "group" else SVG / scheme
    folder.mkdir(exist_ok=True)
    palette = ["#%02X%02X%02X" % (c.red, c.green, c.blue) for c in f["CPAL"].palettes[index]]
    if scheme == "group":
        export(folder / "uef-mark-color.svg", "uef_mark.color", palette)
    for slug, _, _, _, drawing in APPS:
        key, colour = slug.replace("-", "_"), palette[tile_entry(drawing)]
        export(folder / f"badge-{slug}.svg", f"badge_{key}", palette, colour)
        export(folder / f"app-{slug}.svg", f"app_{key}.color", palette)
        export(folder / f"lockup-{slug}.svg", f"lockup_{key}.color", palette, colour)
        export(folder / f"lockup-{slug}-white.svg", f"lockup_{key}.color", palette, "#FFFFFF")
