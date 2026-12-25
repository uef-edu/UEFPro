#!/usr/bin/env python3
"""Build "UEF Pro Icons": UEF logos (2025+ identity), product badges and app icons.

Private Use Area map (mono -> +0x100 = colour, COLRv0):
  U+E000 logo VI   U+E001 logo EN   U+E002 mark (no tagline)
  U+E003 wordmark, rounded          U+E004 wordmark, sharp
  U+E010..E01A  text badge  (mono only)
  U+E020..E02A  app icon    U+E120..E12A colour
  U+E030..E03A  app lockup (icon + name)  U+E130..E13A colour
Shortcodes such as ":lms:" become the colour app icon through `liga`.

Usage (from repo root, venv with fonttools + brotli + skia-pathops):
  python icons/build_icons.py && python icons/export_svgs.py
"""
import math
import xml.etree.ElementTree as ET
from pathlib import Path

import pathops
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.ttProgram import Program

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "icons" / "svg"
OUT = ROOT / "fonts" / "icons"
VERSION = "1.100"
UPM, GRID = 4000, 4  # drawn on 1000 units, stored x4 so the fine logo lines survive rounding
NS = "{http://www.w3.org/2000/svg}"

# Palette entries. Palette 0 follows the logo artwork files; palette 1 uses the
# red printed in the brand guideline (#EA0000). Switch with CSS `font-palette`.
RED, BLUE, WHITE = 0, 1, 2
PALETTES = [["ED1C24", "0077C0", "FFFFFF"], ["EA0000", "0077C0", "FFFFFF"]]

# slug, display name, tile family, shortcode. Order fixes the code points: append only.
APPS = [
    ("uef-id", "UEF ID", "red", "uefid"),
    ("lms", "LMS", "blue", "lms"),
    ("workplace", "Workplace", "white", "workplace"),
    ("wp", "WP", "white", "wp"),
    ("dao-tao", "Đào tạo", "blue", "daotao"),
    ("lms-sdh", "LMS Sau đại học", "blue", "lmssdh"),
    ("thu-vien", "Thư viện", "blue", "thuvien"),
    ("email", "Email", "white", "email"),
    ("eoffice", "eOffice", "white", "eoffice"),
    ("sso", "SSO", "red", "sso"),
    ("help", "Help", "red", "help"),
]


# ---------- path helpers ----------
def transform(path, t):
    out = pathops.Path()
    path.draw(TransformPen(out.getPen(), t))
    return out


def op(a, b, kind):
    return pathops.op(a, b, kind, fix_winding=True)


def union(*paths):
    out = pathops.Path()
    for p in paths:
        out = op(out, p, pathops.PathOp.UNION)
    return out


def minus(a, *bs):
    for b in bs:
        a = op(a, b, pathops.PathOp.DIFFERENCE)
    return a


def rrect(x, y, w, h, r):
    p = pathops.Path()
    pen = p.getPen()
    k = 0.4477 * r
    pen.moveTo((x + r, y)); pen.lineTo((x + w - r, y))
    pen.curveTo((x + w - k, y), (x + w, y + k), (x + w, y + r)); pen.lineTo((x + w, y + h - r))
    pen.curveTo((x + w, y + h - k), (x + w - k, y + h), (x + w - r, y + h)); pen.lineTo((x + r, y + h))
    pen.curveTo((x + k, y + h), (x, y + h - k), (x, y + h - r)); pen.lineTo((x, y + r))
    pen.curveTo((x, y + k), (x + k, y), (x + r, y)); pen.closePath()
    return p


def circle(cx, cy, r):
    return rrect(cx - r, cy - r, 2 * r, 2 * r, r)


def stroke(path, width):
    out = pathops.Path(path)
    out.stroke(width, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
    out.convertConicsToQuads()
    out.simplify(fix_winding=True)
    return out


def line(width, *pts):
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo(pts[0])
    for q in pts[1:]:
        pen.lineTo(q)
    pen.endPath()
    return stroke(p, width)


def poly(r, *pts):
    """Filled polygon with corners rounded by r (grows outwards by r)."""
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo(pts[0])
    for q in pts[1:]:
        pen.lineTo(q)
    pen.closePath()
    return union(p, stroke(p, 2 * r))


def grow(path, d):
    return union(path, stroke(path, 2 * d))


def round_corners(path, r):
    """Round the outer corners like the letters of the new UEF logo."""
    core = minus(path, stroke(path, 2 * r))
    return grow(core, r)


def rotate(path, deg, cx, cy):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return transform(path, (c, s, -s, c, cx - c * cx + s * cy, cy - s * cx - c * cy))


def text(font, string, cap, tracking=0.0, corner=0.0):
    """Text outline (y up, baseline 0) -> (path, width between ink edges)."""
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    s, x = cap / font["OS/2"].sCapHeight, 0
    parts = []
    for ch in string:
        g, p = cmap[ord(ch)], pathops.Path()
        gs[g].draw(TransformPen(p.getPen(glyphSet=gs), (s, 0, 0, s, x, 0)))
        p.simplify(fix_winding=True)
        if not p.bounds or ch == " ":
            x += gs[g].width * s
            continue
        parts.append(round_corners(p, corner) if corner else p)
        x += gs[g].width * s + tracking
    out = union(*parts)
    x0, _, x1, _ = out.bounds
    return transform(out, (1, 0, 0, 1, -x0, 0)), x1 - x0


# ---------- logos ----------
def load_svg(name):
    items = []
    for el in ET.parse(SVG / f"{name}.svg").iter(NS + "path"):
        p = pathops.Path()
        parse_path(el.get("d"), p.getPen())
        items.append((el.get("class"), p))
    return items


def logo(name, height, mark_only=False):
    """-> red path, blue path, width; bottom at y=0, left at x=0."""
    items = load_svg(name)
    if mark_only:  # keep what sits above the bottom of the red UEF letters
        limit = max(p.bounds[3] for c, p in items if c == "d")
        items = [(c, p) for c, p in items if p.bounds[3] <= limit + 0.1]
    b = [p.bounds for _, p in items]
    x0, y0 = min(q[0] for q in b), min(q[1] for q in b)
    x1, y1 = max(q[2] for q in b), max(q[3] for q in b)
    s = height / (y1 - y0)
    t = (s, 0, 0, -s, -x0 * s, y1 * s)
    pick = lambda cls: union(*[transform(p, t) for c, p in items if c == cls])
    return pick("d"), pick("e"), (x1 - x0) * s


# ---------- app pictograms: 24x24 grid, y down -> (body, accent) ----------
def pictograms(font):
    def label(s, cap, cx, base):
        p, w = text(font, s, cap, tracking=0.25, corner=0.22)
        return transform(p, (1, 0, 0, -1, cx - w / 2, base))

    def cap(k=1.0, dx=0.0, dy=0.0):
        board = poly(0.7, (12, 6.6), (20.4, 10.4), (12, 14.2), (3.6, 10.4))
        base = pathops.Path()
        pen = base.getPen()
        pen.moveTo((6.6, 13.9)); pen.lineTo((12, 16.35)); pen.lineTo((17.4, 13.9)); pen.lineTo((17.4, 16.6))
        pen.curveTo((15.2, 19.2), (8.8, 19.2), (6.6, 16.6)); pen.closePath()
        tassel = line(1.3, (20.5, 10.6), (20.5, 16.2))
        return transform(union(board, base, tassel), (k, 0, 0, k, 12 - 12 * k + dx, 12 - 12 * k + dy))

    laptop = union(rrect(4.4, 4.9, 15.2, 11.2, 2), rrect(2.8, 17.2, 18.4, 2.2, 1.1))
    books = [rrect(4.3, 5, 4.2, 14.2, 1), rrect(9.3, 7, 4.2, 12.2, 1),
             rotate(rrect(16, 6.6, 4, 12.6, 1), -11, 18, 19.2)]
    bands = [rrect(4.3, 7.6, 4.2, 2, 0.01), rrect(9.3, 14.6, 4.2, 2, 0.01)]
    person = union(circle(8.3, 10.4, 1.9), op(circle(8.3, 16.4, 3.3), rrect(4, 13.1, 9, 2.7, 0.3), pathops.PathOp.INTERSECTION))
    key = rotate(union(circle(7.4, 12, 4.7), line(2.7, (11, 12), (20.6, 12)), line(2.3, (16.3, 12), (16.3, 15.4)),
                       line(2.3, (20.4, 12), (20.4, 15.4))), -45, 12, 12)
    bubble = union(circle(12, 11.4, 7.9), poly(0.8, (5.6, 14.5), (5.1, 19.4), (11, 18.2)))
    seal = minus(circle(16.9, 16.7, 3.7), line(1.15, (15.3, 16.8), (16.5, 18), (18.6, 15.6)))
    page = minus(poly(1.2, (6.4, 4.6), (13, 4.6), (16.6, 8.2), (16.6, 19.4), (6.4, 19.4)),
                 line(1.4, (8.3, 9.2), (12.4, 9.2)), line(1.4, (8.3, 12.4), (12.6, 12.4)), line(1.4, (8.3, 15.6), (10.6, 15.6)))
    envelope = minus(rrect(3.4, 6, 17.2, 12.8, 2.2), line(1.5, (3.2, 8.4), (12, 14.2), (20.8, 8.4)))
    return {
        "dao-tao": (cap(), circle(12, 10.4, 1.5)),
        "lms": (laptop, poly(0.6, (10.4, 8), (10.4, 13), (14.6, 10.5))),
        "lms-sdh": (laptop, cap(0.62, 0, -1.7)),
        "thu-vien": (union(*books), union(*bands)),
        "workplace": (union(rrect(4.4, 4.4, 6.9, 6.9, 1.6), rrect(4.4, 12.7, 6.9, 6.9, 1.6), rrect(12.7, 12.7, 6.9, 6.9, 1.6)),
                      rrect(12.7, 4.4, 6.9, 6.9, 1.6)),
        "wp": (label("WP", 7.4, 12, 14.2), rrect(4.2, 16.6, 15.6, 2.2, 1.1)),
        "email": (envelope, circle(19.2, 6.8, 2.7)),
        "eoffice": (page, seal),
        "uef-id": (rrect(3, 5.8, 18, 12.4, 2.2),
                   union(person, line(1.5, (14, 10.2), (18.2, 10.2)), line(1.5, (14, 13.8), (16.8, 13.8)))),
        "sso": (key, rotate(circle(6.4, 12, 1.6), -45, 12, 12)),
        "help": (bubble, label("?", 8.6, 12, 15.7)),
    }


TILE, TILE_Y = 800, -50  # 800-unit tile centred on the cap height of UEF Pro (740)


def app_icon(body, accent, family):
    """-> colour layers [(path, palette index)], mono path; font units, y up."""
    k = TILE / 24
    t = (k, 0, 0, -k, 0, TILE_Y + TILE)
    body, accent = transform(body, t), transform(accent, t)
    tile = rrect(0, TILE_Y, TILE, TILE, 190)
    if family == "white":  # blue frame, blue drawing, red accent with a white gap around it
        inner = rrect(34, TILE_Y + 34, TILE - 68, TILE - 68, 156)
        solid = pathops.Path(accent)
        halo = pathops.Path()  # fill holes (e.g. the tick in the seal) before growing
        for c in solid.contours:
            halo = union(halo, c)
        body = minus(body, grow(halo, 26))
        mono = union(minus(tile, inner), body, accent)
        return [(tile, BLUE), (inner, WHITE), (body, BLUE), (accent, RED)], mono
    bg, fg = (BLUE, RED) if family == "blue" else (RED, BLUE)
    # red/blue accents only ever sit on white, never directly on the other brand colour
    return [(tile, bg), (body, WHITE), (accent, fg)], union(minus(tile, body), accent)


def badge(font, string, cap=330, pad=150, h=640, radius=130):
    t, w = text(font, string, cap, tracking=14, corner=11)
    box = rrect(0, 0, w + 2 * pad, h, radius)
    return minus(box, transform(t, (1, 0, 0, 1, pad, (h - cap) / 2))), w + 2 * pad


# ---------- font ----------
def main():
    bold = TTFont(ROOT / "fonts" / "ttf" / "UEFPro-Bold.ttf")
    heavy = TTFont(ROOT / "fonts" / "ttf" / "UEFPro-ExtraBold.ttf")
    medium = TTFont(ROOT / "fonts" / "ttf" / "UEFPro-Medium.ttf")
    glyphs, cmap, colr = {}, {0x20: "space", 0xA0: "uni00A0"}, {}

    def add(name, path, width, pad, cp=None):
        glyphs[name] = (transform(path, (GRID, 0, 0, GRID, pad * GRID, 0)), round((width + 2 * pad) * GRID))
        if cp:
            cmap[cp] = name

    def add_pair(name, mono, layers, width, pad, cp):
        add(name, mono, width, pad, cp)
        add(name + ".color", mono, width, pad, cp + 0x100)  # fallback outline = mono
        colr[name + ".color"] = []
        for i, (path, colour) in enumerate(layers):
            add(f"{name}.color.{i}", path, width, pad)
            colr[name + ".color"].append((f"{name}.color.{i}", colour))

    for cp, name, svg, mark, h in [
        (0xE000, "uef_logo_vi", "uef-vi-color", False, 780), (0xE001, "uef_logo_en", "uef-en-color", False, 780),
        (0xE002, "uef_mark", "uef-vi-color", True, 740), (0xE003, "uef_wordmark_round", "uef-wordmark-round", False, 740),
        (0xE004, "uef_wordmark_sharp", "uef-wordmark-sharp", False, 740),
    ]:
        red, blue, w = logo(svg, h, mark)
        layers = [(p, c) for p, c in ((blue, BLUE), (red, RED)) if p.bounds and list(p.contours)]
        add_pair(name, union(*[p for p, _ in layers]), layers, w, 40, cp)

    pics = pictograms(heavy)
    for i, (slug, label, family, _) in enumerate(APPS):
        key = slug.replace("-", "_")  # glyph names may not contain hyphens
        p, w = badge(bold, label)
        add(f"badge_{key}", p, w, 60, 0xE010 + i)
        layers, mono = app_icon(*pics[slug], family)
        add_pair(f"app_{key}", mono, layers, TILE, 40, 0xE020 + i)
        t, tw = text(heavy, label, 440, tracking=4, corner=13)
        t = transform(t, (1, 0, 0, 1, TILE + 170, TILE_Y + (TILE - 440) / 2))
        add_pair(f"lockup_{key}", union(mono, t), layers + [(t, BLUE)], TILE + 170 + tw, 40, 0xE030 + i)

    # letters for shortcodes, so half-typed text stays readable
    gs, src = medium.getGlyphSet(), medium.getBestCmap()
    for ch in ":abcdefghijklmnopqrstuvwxyz":
        p = pathops.Path()
        gs[src[ord(ch)]].draw(p.getPen(glyphSet=gs))
        p.simplify(fix_winding=True)
        name = "colon" if ch == ":" else ch
        add(name, p, gs[src[ord(ch)]].width, 0, ord(ch))

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder([".notdef", "space", "uni00A0", *glyphs])
    fb.setupCharacterMap(cmap)
    empty = TTGlyphPen(None).glyph()
    box = TTGlyphPen(None)  # visible .notdef: hollow box
    minus(rrect(200, 0, 1600, 2800, 1), rrect(360, 160, 1280, 2480, 1)).draw(Cu2QuPen(box, max_err=1, reverse_direction=True))
    gl = {".notdef": box.glyph(), "space": empty, "uni00A0": empty}
    hm = {".notdef": (2000, 200), "space": (1200, 0), "uni00A0": (1200, 0)}
    for name, (path, adv) in glyphs.items():
        pen = TTGlyphPen(None)
        path.draw(Cu2QuPen(pen, max_err=0.6, reverse_direction=True))
        gl[name] = pen.glyph()
        # lsb must equal the real xMin, otherwise renderers shift each colour layer differently
        hm[name] = (adv, min(c[0] for c in gl[name].coordinates))
    fb.setupGlyf(gl)
    fb.setupHorizontalMetrics(hm)
    fb.setupHorizontalHeader(ascent=800 * GRID, descent=-200 * GRID)
    fb.setupNameTable({
        "familyName": "UEF Pro Icons", "styleName": "Regular",
        "copyright": bold["name"].getDebugName(0),
        "uniqueFontIdentifier": f"{VERSION};UEFProIcons-Regular",
        "version": f"Version {VERSION}",
        "fullName": "UEF Pro Icons Regular", "psName": "UEFProIcons-Regular",
        "licenseDescription": "SIL Open Font License 1.1 (font software). UEF logos are trademarks of UEF.",
        "licenseInfoURL": "https://openfontlicense.org",
    }, mac=False)
    fb.setupOS2(sTypoAscender=800 * GRID, sTypoDescender=-200 * GRID, sTypoLineGap=0,
                usWinAscent=880 * GRID, usWinDescent=260 * GRID, sCapHeight=740 * GRID, sxHeight=500 * GRID,
                achVendID="UEF ", fsType=0, fsSelection=0x40, ulCodePageRange1=1)
    fb.setupPost()
    fb.font["head"].fontRevision = float(VERSION)

    prep = fb.font["prep"] = newTable("prep")  # smart dropout control for unhinted outlines
    prep.program = Program()
    prep.program.fromBytecode(b"\xb8\x01\xff\x85\xb0\x04\x8d")

    rgba = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (1.0,)
    fb.font["CPAL"] = buildCPAL([[rgba(c) for c in p] for p in PALETTES])
    # flat layers only, so COLRv0 is enough and has wider support than COLRv1
    fb.font["COLR"] = buildCOLR(colr, version=0, glyphMap=fb.font.getReverseGlyphMap())

    codes = [(code, f"app_{slug.replace('-', '_')}.color") for slug, _, _, code in APPS] + [("uef", "uef_mark.color")]
    rules = "\n".join(f"  sub colon {' '.join(c)} colon by {g};" for c, g in codes)
    addOpenTypeFeaturesFromString(fb.font, f"languagesystem DFLT dflt;\nlanguagesystem latn dflt;\nfeature liga {{\n{rules}\n}} liga;\n")

    OUT.mkdir(parents=True, exist_ok=True)
    fb.save(OUT / "UEFProIcons-Regular.ttf")
    f = TTFont(OUT / "UEFProIcons-Regular.ttf")
    f.flavor = "woff2"
    f.save(OUT / "UEFProIcons-Regular.woff2")
    print("built", OUT, len(glyphs), "glyphs")


if __name__ == "__main__":
    main()
