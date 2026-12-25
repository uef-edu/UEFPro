#!/usr/bin/env python3
"""Export the mark, badges, app icons and lockups from UEFProIcons-Regular.ttf as SVG."""
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
f = TTFont(ROOT / "fonts/icons/UEFProIcons-Regular.ttf")
gs, glyf = f.getGlyphSet(), f["glyf"]
PALETTE = ["#%02X%02X%02X" % (c.red, c.green, c.blue) for c in f["CPAL"].palettes[0]]
BLUE = PALETTE[1]


def export(filename, glyph):
    layers = f["COLR"].ColorLayers.get(glyph)
    parts = [(l.name, PALETTE[l.colorID]) for l in layers] if layers else [(glyph, BLUE)]
    g = glyf[glyph]
    body = ""
    for name, colour in parts:
        pen = SVGPathPen(gs, ntos=lambda v: str(round(v)))
        gs[name].draw(TransformPen(pen, (1, 0, 0, -1, 0, 0)))
        body += f'<path fill="{colour}" d="{pen.getCommands()}"/>'
    box = f"{g.xMin} {-g.yMax} {g.xMax - g.xMin} {g.yMax - g.yMin}"
    (ROOT / "icons/svg" / f"{filename}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}">{body}</svg>\n')


export("uef-mark-color", "uef_mark.color")
for name in f.getGlyphOrder():
    if name.startswith("badge_"):
        export(name.replace("_", "-"), name)
    elif name.startswith(("app_", "lockup_")) and name.endswith(".color"):
        export(name.removesuffix(".color").replace("_", "-"), name)
