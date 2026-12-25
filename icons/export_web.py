#!/usr/bin/env python3
"""Write the ready-made stylesheet (fonts/icons/uef-icons.css), the machine-readable catalogue
(icons/icons.json) and the preview page (icons/specimen.html) from the tables in build_icons.py."""
import json
from pathlib import Path

from build_icons import APPS, FAMILIES, PALETTES, PALETTE_INDEX, VERSION, tile_entry

ROOT = Path(__file__).resolve().parent.parent
LOGOS = [
    ("logo-vi", "Logo UEF kèm tên trường tiếng Việt", "uef-vi-color"),
    ("logo-en", "Logo UEF kèm tên trường tiếng Anh", "uef-en-color"),
    ("mark", "Biểu tượng và chữ UEF, không kèm tên trường", "uef-mark-color"),
    ("wordmark-round", "Logo chữ UEF, bo góc", "uef-wordmark-round"),
    ("wordmark-sharp", "Logo chữ UEF, góc vuông", "uef-wordmark-sharp"),
]
FAMILY_NAMES = {"study": "Học tập", "work": "Công việc", "account": "Tài khoản, hỗ trợ"}
SCHEME_NAMES = {"group": "Theo nhóm (mặc định)", "cool": "Mỗi app một màu, tông lạnh", "vivid": "Mỗi app một màu, nhiều sắc"}


def folder(scheme):
    return "icons/svg/" if scheme == "group" else f"icons/svg/{scheme}/"


# ---------- stylesheet ----------
rule = lambda cls, cp: f'.{cls}::before {{ content: "\\{cp:X}"; }}'
css = [f"""/* UEF Pro Icons {VERSION}. Sinh tự động bởi icons/export_web.py, đừng sửa tay.
   Hướng dẫn: documentation/UEF-ICONS-GUIDE.md */
@font-face {{
  font-family: "UEF Pro Icons";
  src: url("UEFProIcons-Regular.woff2") format("woff2");
  font-display: block;
}}

/* Bảng màu: thêm class vào icon hoặc vào thẻ cha bất kỳ (kể cả body). Không thêm gì là theo nhóm. */
@font-palette-values --uef-cool {{ font-family: "UEF Pro Icons"; base-palette: {PALETTE_INDEX["cool"]}; }}
@font-palette-values --uef-vivid {{ font-family: "UEF Pro Icons"; base-palette: {PALETTE_INDEX["vivid"]}; }}
.uef-icons-group {{ font-palette: normal; }}
.uef-icons-cool {{ font-palette: --uef-cool; }}
.uef-icons-vivid {{ font-palette: --uef-vivid; }}

/* Shortcode như :lms: cần ligature, nên không giãn chữ và không đổi hoa thường. */
.uef-icon {{
  font-family: "UEF Pro Icons";
  font-style: normal;
  font-weight: 400;
  line-height: 1;
  letter-spacing: normal;
  text-transform: none;
  white-space: nowrap;
}}

/* Logo màu; thêm uef-mono để logo theo màu chữ */"""]
for i, (slug, _, _) in enumerate(LOGOS):
    css += [rule(f"uef-{slug}", 0xE100 + i), rule(f"uef-mono.uef-{slug}", 0xE000 + i)]
css.append("\n/* Ứng dụng: icon, icon đơn sắc, icon kèm tên, badge */")
for i, (slug, *_) in enumerate(APPS):
    css += [rule(f"uef-app-{slug}", 0xE120 + i), rule(f"uef-mono.uef-app-{slug}", 0xE020 + i),
            rule(f"uef-lockup-{slug}", 0xE130 + i), rule(f"uef-badge-{slug}", 0xE010 + i)]
(ROOT / "fonts/icons/uef-icons.css").write_text("\n".join(css) + "\n")

# ---------- catalogue ----------
cp = lambda base, i: f"U+{base + i:04X}"
apps = []
for i, (slug, name, family, code, drawing) in enumerate(APPS):
    apps.append({
        "id": slug, "name": name, "group": family,
        "sameDrawingAs": [a[0] for a in APPS if a[4] == drawing and a[0] != slug],
        "shortcode": f":{code}:",
        "codepoints": {"icon": cp(0xE120, i), "iconMono": cp(0xE020, i), "lockup": cp(0xE130, i),
                       "lockupMono": cp(0xE030, i), "badge": cp(0xE010, i)},
        "classes": {"icon": f"uef-icon uef-app-{slug}", "iconMono": f"uef-icon uef-mono uef-app-{slug}",
                    "lockup": f"uef-icon uef-lockup-{slug}", "badge": f"uef-icon uef-badge-{slug}"},
        "svg": {"icon": f"app-{slug}.svg", "lockup": f"lockup-{slug}.svg",
                "lockupOnDark": f"lockup-{slug}-white.svg", "badge": f"badge-{slug}.svg"},
        "tileColor": {s: f"#{PALETTES[p][tile_entry(drawing)]}" for s, p in PALETTE_INDEX.items()},
        "paletteEntries": {"tile": tile_entry(drawing), "detail": tile_entry(drawing) + 1},
    })
catalogue = {
    "name": "UEF Pro Icons", "version": VERSION, "guide": "documentation/UEF-ICONS-GUIDE.md",
    "files": {"woff2": "fonts/icons/UEFProIcons-Regular.woff2", "ttf": "fonts/icons/UEFProIcons-Regular.ttf",
              "css": "fonts/icons/uef-icons.css"},
    "palettes": [{"id": s, "name": SCHEME_NAMES[s], "index": p, "class": f"uef-icons-{s}", "svgFolder": folder(s),
                  "default": p == 0} for s, p in PALETTE_INDEX.items()],
    "groups": [{"id": g, "name": FAMILY_NAMES[g], "color": f"#{FAMILIES[g][0]}"} for g in FAMILIES],
    "logos": [{"id": s, "name": n, "codepoints": {"color": cp(0xE100, i), "mono": cp(0xE000, i)},
               "class": f"uef-icon uef-{s}", "svg": f"icons/svg/{v}.svg"} for i, (s, n, v) in enumerate(LOGOS)],
    "logoShortcode": ":uef:",
    "apps": apps,
}
(ROOT / "icons/icons.json").write_text(json.dumps(catalogue, ensure_ascii=False, indent=2) + "\n")

# ---------- preview page ----------
icon = lambda cls, label="": f'<span class="uef-icon {cls}"' + (f' role="img" aria-label="{label}"' if label else ' aria-hidden="true"') + "></span>"
row = lambda kind="uef-app-", only=range(len(APPS)): " ".join(icon(f"{kind}{APPS[i][0]}", APPS[i][1]) for i in only)
code = lambda *cps: " ".join(f"<code>{c[2:]}</code>" for c in cps)
one_per_drawing = [i for i, a in enumerate(APPS) if a[4] not in [b[4] for b in APPS[:i]]]
logos = "".join(f'<figure>{icon(f"uef-{s}", n)}<figcaption>{n}<br>{code(cp(0xE100, i), cp(0xE000, i))}</figcaption></figure>'
                for i, (s, n, _) in enumerate(LOGOS))
grid = "".join(f'<figure>{icon("uef-app-" + a["id"])}<figcaption>{a["name"]}<br>{code(a["codepoints"]["icon"])} <code>{a["shortcode"]}</code></figcaption></figure>'
               for a in apps)
schemes = "".join(f'<div class="scheme uef-icons-{s}"><b>{SCHEME_NAMES[s]}</b><div class="big">{row(only=one_per_drawing)}</div>'
                  f'<div class="mid">{row("uef-lockup-", [1, 4, 6, 7])}</div></div>' for s in PALETTE_INDEX)
table = "".join(f'<tr><td>{a["name"]}<td>{icon("uef-mono uef-app-" + a["id"])}<td>{icon("uef-app-" + a["id"])}<td>{icon("uef-lockup-" + a["id"])}'
                f'<td>{icon("uef-badge-" + a["id"])}<td>{code(*(a["codepoints"][k] for k in ("iconMono", "icon", "lockup", "badge")))}</tr>' for a in apps)
sizes = "".join(f'<div style="font-size:{px / 0.8:g}px">{row(only=one_per_drawing)}</div>' for px in (16, 20, 24, 32, 48))
(ROOT / "icons/specimen.html").write_text(f"""<!doctype html>
<!-- Sinh tự động bởi icons/export_web.py, đừng sửa tay. -->
<html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>UEF Pro Icons</title>
<link rel="stylesheet" href="../fonts/icons/uef-icons.css">
<style>
@font-face {{ font-family: "UEF Pro"; src: url("../fonts/webfonts/UEFPro[wght].woff2") format("woff2"); font-weight: 100 900; }}
@font-palette-values --logo-guideline {{ font-family: "UEF Pro Icons"; override-colors: 0 #EA0000; }}
body {{ font-family: "UEF Pro", system-ui, sans-serif; margin: 40px auto; max-width: 1100px; padding: 0 20px; color: #12263a; }}
h1, h2 {{ color: #0077c0; }} h2 {{ margin-top: 48px; }}
.set {{ display: flex; flex-wrap: wrap; gap: 20px 28px; }}
figure {{ margin: 0; text-align: center; font-size: 14px; }} figcaption {{ line-height: 1.7; }}
.apps .uef-icon {{ font-size: 88px; }} .logos .uef-icon {{ font-size: 110px; }}
.scheme {{ margin-bottom: 22px; }} .big {{ font-size: 72px; margin-top: 8px; }} .mid {{ font-size: 40px; margin-top: 8px; }}
table {{ border-collapse: collapse; }} td, th {{ padding: 8px 18px 8px 0; text-align: left; border-bottom: 1px solid #d5e3ee; }}
td .uef-icon {{ font-size: 38px; color: #0a3d73; }}
code {{ font-size: 12px; background: #e8f3fa; padding: 1px 5px; border-radius: 4px; }}
.dark {{ background: #0f1319; color: #fff; padding: 20px 24px; border-radius: 12px; font-size: 44px; }}
.red {{ background: #ed1c24; color: #fff; padding: 12px 24px; border-radius: 12px; display: inline-block; font-size: 110px; margin-top: 18px; }}
</style>
<h1>UEF Pro Icons {VERSION}</h1>
<p>Cách dùng: <a href="../documentation/UEF-ICONS-GUIDE.md">hướng dẫn cho dev, designer và AI agent</a>.</p>
<h2>Logo</h2><div class="set logos">{logos}</div>
<h2>Icon ứng dụng</h2><div class="set apps">{grid}</div>
<h2>Ba bảng màu</h2>{schemes}
<h2>Đủ các dạng</h2><div style="overflow-x:auto"><table><tr><th>Ứng dụng<th>Đơn sắc<th>Màu<th>Icon kèm tên<th>Badge<th>Mã</tr>{table}</table></div>
<h2>Cỡ 16, 20, 24, 32, 48 px</h2>{sizes}
<h2>Nền tối và nền đỏ</h2>
<div class="dark">{row(only=one_per_drawing)}<br>{row("uef-mono uef-app-", one_per_drawing)}<br>{row("uef-lockup-", [1, 2, 4, 6])}</div>
<div class="red">{icon("uef-mono uef-logo-vi", "Logo UEF")}</div>
<h2>Cùng dòng với chữ</h2>
<p style="font-size:24px">Đăng nhập {icon("uef-app-uef-id")} UEF ID để vào {icon("uef-app-lms")} LMS hoặc {icon("uef-app-workplace")} Workplace, gặp lỗi thì hỏi {icon("uef-app-help")} Help.</p>
<h2>Shortcode</h2>
<p class="uef-icon" style="font-size:40px">:lms: :thuvien: :email: :sso: :uef:</p>
<h2>Logo với đỏ theo quy chuẩn (#EA0000)</h2>
<p style="font-size:64px;font-palette:--logo-guideline">{icon("uef-mark", "UEF")} {icon("uef-wordmark-round", "UEF")} {icon("uef-wordmark-sharp", "UEF")}</p>
</html>
""")
