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
  python icons/build_icons.py && python icons/export_svgs.py && python icons/export_web.py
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

FOREGROUND = 0xFFFF  # COLR: "use the current text colour"

# slug, display name, family, shortcode, drawing. Order fixes the code points: append only.
# Names of the same system share one drawing: LMS / LMS Sau đại học, Workplace / WP, UEF ID / SSO.
APPS = [
    ("uef-id", "UEF ID", "account", "uefid", "id-card"),
    ("lms", "LMS", "study", "lms", "laptop"),
    ("workplace", "Workplace", "work", "workplace", "blocks"),
    ("wp", "WP", "work", "wp", "blocks"),
    ("dao-tao", "Đào tạo", "study", "daotao", "timetable"),
    ("lms-sdh", "LMS Sau đại học", "study", "lmssdh", "laptop"),
    ("thu-vien", "Thư viện", "study", "thuvien", "books"),
    ("email", "Email", "work", "email", "envelope"),
    ("eoffice", "eOffice", "work", "eoffice", "document"),
    ("sso", "SSO", "account", "sso", "id-card"),
    ("help", "Help", "account", "help", "question"),
]

# family -> (tile, detail). Details keep 3:1 or more against what they sit on, white on a tile 4.5:1.
FAMILIES = {
    "study": ("0077C0", "2E96DC"),
    "work": ("0E7C86", "A3E0DE"),  # default primary colour of UEF Workplace
    "account": ("0A3D73", "0A3D73"),
}

# Colour schemes. "group" colours apps by family; the others give (almost) every app its own
# colour. Drawings missing from a scheme keep their family colour.
SCHEMES = {
    "group": {},
    "cool": {
        "timetable": ("5553B8", "8A88CE"), "books": ("7A46A5", "A581C2"), "envelope": ("0A7DA1", "C4E0E8"),
        "document": ("277A55", "BCD6CA"), "question": ("4F5F74", "4F5F74"),
    },
    "vivid": {
        "timetable": ("6C4AB3", "9B84CB"), "books": ("A65C12", "BB834B"), "envelope": ("B2385F", "E5BBC9"),
        "document": ("2C7F44", "C4DBCB"), "question": ("4F5F74", "4F5F74"),
    },
}

# Palette entries: 0-2 for the logos, then a tile and a detail entry per drawing, so that CSS
# `override-colors` can recolour a single app. Both lists are append only.
RED, BLUE, WHITE = range(3)
DRAWINGS = list(dict.fromkeys(app[4] for app in APPS))
DRAWING_FAMILY = {app[4]: app[2] for app in APPS}


def tile_entry(drawing):
    return 3 + 2 * DRAWINGS.index(drawing)


def palette(red, scheme):
    pairs = [SCHEMES[scheme].get(d, FAMILIES[DRAWING_FAMILY[d]]) for d in DRAWINGS]
    return [red, "0077C0", "FFFFFF", *(colour for pair in pairs for colour in pair)]


# Logo red #ED1C24 follows the artwork files; palette 1 uses the red printed in the brand
# guideline. App icons never use the logo red: next to the logo blue it flickers (contrast 1.09:1).
PALETTES = [palette("ED1C24", "group"), palette("EA0000", "group"), palette("ED1C24", "cool"), palette("ED1C24", "vivid")]
PALETTE_INDEX = {"group": 0, "cool": 2, "vivid": 3}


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
    # Skia rounds to a fixed 0.25 unit, far too coarse on the 24-unit grid: round caps came out
    # visibly squarish. Work at about 4000 units, then scale back.
    x0, y0, x1, y1 = path.bounds
    k = 4000 / max(x1 - x0, y1 - y0, width)
    out = transform(path, (k, 0, 0, k, 0, 0))
    out.stroke(width * k, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
    out.convertConicsToQuads()
    out.simplify(fix_winding=True)
    return transform(out, (1 / k, 0, 0, 1 / k, 0, 0))


def line(width, *pts):
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo(pts[0])
    for q in pts[1:]:
        pen.lineTo(q)
    pen.endPath()
    return stroke(p, width)


def curve(width, start, *cubics):
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo(start)
    for c in cubics:
        pen.curveTo(*c)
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


def shrink(path, d):
    return minus(path, stroke(path, 2 * d))


def round_corners(path, r):
    """Round the outer corners like the letters of the new UEF logo."""
    return grow(shrink(path, r), r)


def fillet(path, r):
    """Round the inner corners, where two shapes meet."""
    return shrink(grow(path, r), r)


def filled(path):
    """Same outline without its holes."""
    return union(*path.contours)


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
        gs[g].draw(TransformPen(p.getPen(glyphSet=gs), (s, 0, 0, s, 0, 0)))
        p.simplify(fix_winding=True)
        if p.bounds and ch != " ":
            # round first, then move into place: Skia fails on some letters at some offsets
            p = round_corners(p, corner) if corner else p
            parts.append(transform(p, (1, 0, 0, 1, x, 0)))
            x += tracking
        x += gs[g].width * s
    out = union(*parts)
    x0, _, x1, _ = out.bounds
    return transform(out, (1, 0, 0, 1, -x0, 0)), x1 - x0


# ---------- logos ----------
def without_specks(path):
    """Drop contours under 1 square unit: invisible leftovers of the artwork that old rasterizers may turn into stray pixels."""
    out = pathops.Path()
    for contour in path.contours:
        piece = pathops.Path()
        contour.draw(piece.getPen())
        if abs(piece.area) >= 1:
            contour.draw(out.getPen())
    return out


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
    pick = lambda cls: without_specks(union(*[transform(p, t) for c, p in items if c == cls]))
    return pick("d"), pick("e"), (x1 - x0) * s


# ---------- app pictograms: 24x24 grid, y down -> (white body, detail) ----------
GAP = 0.9  # tile colour left between the body and a detail that sits beside it
BESIDE = {"blocks", "envelope", "document"}  # drawings whose detail sits on the tile


def pictograms():
    def person(cx, top):
        head = circle(cx, top + 1.9, 1.9)
        shoulders = op(circle(cx, top + 8, 3.4), rrect(cx - 5, top + 4.6, 10, 3, 0.01), pathops.PathOp.INTERSECTION)
        return union(head, round_corners(shoulders, 0.5))

    def beside(body, detail):
        return round_corners(minus(body, grow(filled(detail), GAP)), 0.45), detail

    # flat top, rounded bottom: a pill-shaped base read as the progress bar of a video player
    base = op(rrect(3.2, 14.4, 17.6, 5, 2.1), rrect(3, 17.2, 18, 3, 0.01), pathops.PathOp.INTERSECTION)
    laptop = union(rrect(4.8, 4.9, 14.4, 11.2, 2), round_corners(base, 0.3))
    play = poly(0.6, (9.9, 7.2), (9.9, 13.8), (15.4, 10.5))

    # calendar page whose rows hold lessons of different length
    calendar = union(rrect(3.7, 5.5, 16.6, 14.2, 2.4), rrect(7, 3.7, 2.4, 4, 1.2), rrect(14.6, 3.7, 2.4, 4, 1.2))
    calendar = minus(fillet(calendar, 0.5), rrect(3, 9.1, 18, 1.2, 0.01))
    lessons = union(rrect(6, 11.9, 5.2, 2.3, 0.7), rrect(13, 11.9, 5, 2.3, 0.7), rrect(6, 15.5, 8.6, 2.3, 0.7))

    # One label inside the widest spine: bands across the spines cut them apart below 20 px.
    books = union(rrect(3.9, 4.8, 5, 14.4, 1.1), rrect(10.1, 6.8, 3.4, 12.4, 1), rotate(rrect(16.5, 6.7, 3.9, 12.5, 1), -9, 18.6, 19.2))
    label = rrect(5.2, 7.6, 2.4, 3.6, 0.6)

    # columns are staggered on purpose: four equal squares read as the Microsoft logo
    blocks = union(rrect(4.3, 4.3, 7, 8.9, 1.6), rrect(4.3, 14.6, 7, 5.1, 1.6), rrect(12.7, 10.8, 7, 8.9, 1.6))
    block = rrect(12.7, 4.3, 7, 5.1, 1.6)

    envelope = rrect(3.4, 5.6, 17.2, 12.8, 2.2)
    # the fold leaves through the straight sides; cut through the round corners it left thin horns
    flap = poly(0.7, (-0.6, -2), (24.6, -2), (24.6, 3.4), (12, 11.7), (-0.6, 3.4))
    flap = round_corners(op(envelope, flap, pathops.PathOp.INTERSECTION), 0.4)

    page = minus(rrect(4, 3.9, 12, 15.1, 1.9), line(1.5, (7, 7.8), (13, 7.8)), line(1.5, (7, 11), (9.8, 11)))
    seal = minus(circle(15.6, 15.5, 4.6), line(1.85, (13.5, 15.6), (15, 17.2), (17.8, 14.1)))

    card = rrect(3.4, 5.8, 17.2, 12.4, 2.2)
    details = union(person(8.5, 8.5), line(1.5, (13.8, 10.2), (17.8, 10.2)), line(1.5, (13.8, 13.8), (16.4, 13.8)))

    # speech bubble: a circle with one square corner
    bubble = round_corners(union(circle(12.3, 11.7, 8.1), rrect(4.2, 11.7, 8.1, 8.1, 0.01)), 1.1)
    hook = curve(2, (9.65, 9.5), ((9.65, 7.95), (10.8, 6.9), (12.3, 6.9)), ((13.9, 6.9), (14.95, 7.95), (14.95, 9.35)),
                 ((14.95, 11.3), (12.3, 11.25), (12.3, 13.25)))
    mark = union(hook, circle(12.3, 16.3, 1.25))

    return {
        "id-card": (card, details), "laptop": (laptop, play), "timetable": (calendar, lessons), "books": (books, label),
        "blocks": (blocks, block), "envelope": beside(envelope, flap), "document": beside(page, seal),
        "question": (bubble, mark),
    }


TILE, TILE_Y = 800, -50  # tile centre at 350: just under mid cap height (370), level with mixed-case text


def app_icon(body, detail, drawing):
    """-> colour layers [(path, palette index)], mono path; font units, y up."""
    k = TILE / 24
    t = (k, 0, 0, -k, 0, TILE_Y + TILE)
    body, detail = transform(body, t), transform(detail, t)
    tile = rrect(0, TILE_Y, TILE, TILE, 190)
    entry = tile_entry(drawing)
    layers = [(tile, entry), (body, WHITE), (detail, entry + 1)]
    if drawing in BESIDE:
        return layers, minus(tile, body, detail)
    return layers, union(minus(tile, body), detail)  # detail lies on the white body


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
            assert cp not in cmap, f"U+{cp:04X} is already {cmap[cp]}: each block has room for 16 apps"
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

    pics = pictograms()
    for i, (slug, label, _, _, drawing) in enumerate(APPS):
        key = slug.replace("-", "_")  # glyph names may not contain hyphens
        p, w = badge(bold, label)
        add(f"badge_{key}", p, w, 60, 0xE010 + i)
        layers, mono = app_icon(*pics[drawing], drawing)
        add_pair(f"app_{key}", mono, layers, TILE, 40, 0xE020 + i)
        t, tw = text(heavy, label, 440, tracking=4, corner=13)
        t = transform(t, (1, 0, 0, 1, TILE + 170, TILE_Y + (TILE - 440) / 2))
        # the name follows the text colour, so it stays readable on dark pages
        add_pair(f"lockup_{key}", union(mono, t), layers + [(t, FOREGROUND)], TILE + 170 + tw, 40, 0xE030 + i)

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
    # line box centred on the tile (and on the capitals of UEF Pro), so icons sit level in flex rows and buttons
    ascent, descent = (TILE_Y + TILE / 2 + 500) * GRID, (TILE_Y + TILE / 2 - 500) * GRID
    fb.setupHorizontalHeader(ascent=round(ascent), descent=round(descent))
    fb.setupNameTable({
        "familyName": "UEF Pro Icons", "styleName": "Regular",
        "copyright": bold["name"].getDebugName(0),
        "uniqueFontIdentifier": f"{VERSION};UEFProIcons-Regular",
        "version": f"Version {VERSION}",
        "fullName": "UEF Pro Icons Regular", "psName": "UEFProIcons-Regular",
        "licenseDescription": "SIL Open Font License 1.1 (font software). UEF logos are trademarks of UEF.",
        "licenseInfoURL": "https://openfontlicense.org",
    }, mac=False)
    fb.setupOS2(sTypoAscender=round(ascent), sTypoDescender=round(descent), sTypoLineGap=0,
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

    codes = [(code, f"app_{slug.replace('-', '_')}.color") for slug, _, _, code, _ in APPS] + [("uef", "uef_mark.color")]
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
