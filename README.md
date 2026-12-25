<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://uef-edu.github.io/UEFPro/icons/svg/uef-vi-panel.svg">
    <img src="https://uef-edu.github.io/UEFPro/icons/svg/uef-vi-color.svg" alt="UEF - Đại học Kinh tế - Tài chính TP.HCM" width="220">
  </picture>
</p>

# UEF Pro Font

**UEF Pro** là bộ font chữ nhận diện của UEF (Trường Đại học Kinh tế - Tài chính TP.HCM), dùng cho website, ứng dụng, tài liệu và ấn phẩm của trường. Font hỗ trợ đầy đủ tiếng Việt với dấu thanh được thiết kế riêng, gồm 9 weight (Thin đến Black) kèm bản nghiêng, cùng 2 variable font.

![UEF Pro](https://uef-edu.github.io/UEFPro/documentation/samples/1.png)
![Weights](https://uef-edu.github.io/UEFPro/documentation/samples/2.png)
![Tiếng Việt](https://uef-edu.github.io/UEFPro/documentation/samples/3.png)

## Tải font

| Định dạng | Thư mục | Dùng cho |
|---|---|---|
| TTF | [fonts/ttf](fonts/ttf) | Cài lên máy, Office, thiết kế |
| OTF | [fonts/otf](fonts/otf) | Cài lên máy, in ấn |
| Variable TTF | [fonts/variable](fonts/variable) | Web/app cần weight linh hoạt |
| WOFF2 | [fonts/webfonts](fonts/webfonts) | Web |

Dùng trên web:

```css
@font-face {
  font-family: "UEF Pro";
  src: url("UEFPro[wght].woff2") format("woff2");
  font-weight: 100 900;
  font-style: normal;
}
body { font-family: "UEF Pro", system-ui, sans-serif; }
```

## Tính năng OpenType

| Tính năng | CSS | Tác dụng |
|---|---|---|
| `tnum` | `font-variant-numeric: tabular-nums` | Chữ số cùng độ rộng, thẳng cột trong bảng học bổng, điểm, báo cáo tài chính |
| `zero` | `font-variant-numeric: slashed-zero` | Số 0 gạch chéo, phân biệt với chữ O (mã sinh viên, mã môn học) |
| `ss01` | `font-feature-settings: "ss01"` | Chữ a một tầng |
| `frac`, `sups`, `subs`, `numr`, `dnom`, `ordn`, `case` | `font-variant-numeric`, `font-variant-caps`... | Phân số, chỉ số trên/dưới, số thứ tự, dấu theo chữ hoa |

```css
table td.so { font-variant-numeric: tabular-nums slashed-zero; }
```

![Tính năng OpenType](https://uef-edu.github.io/UEFPro/documentation/samples/4.png)

Ký tự bổ sung so với Be Vietnam Pro: mũi tên ← ↑ → ↓ ↔ ↕, dấu ✓, №, μ (U+03BC) và dấu nối không ngắt dòng (U+2011).

## Build font

1. Cài ttfautohint: `brew install ttfautohint`
2. Tạo môi trường và cài gftools:
   ```
   python3 -m venv env
   source env/bin/activate
   pip install gftools
   ```
3. Build:
   ```
   cd sources
   gftools builder config.yaml
   ```

Nguồn font nằm ở [sources/](sources): `UEFPro.glyphs` và `UEFPro-Italic.glyphs`.

CI (GitHub Actions) tự build và chạy Fontbakery mỗi khi push hoặc mở pull request, xem [.github/workflows/build.yaml](.github/workflows/build.yaml).

## UEF Pro Icons (logo và icon ứng dụng)

Font phụ [UEFProIcons-Regular](fonts/icons) chứa logo UEF mới, icon ứng dụng và badge, dùng chung với UEF Pro. Xem thử tại [trang mẫu](https://uef-edu.github.io/UEFPro/icons/specimen.html). Ảnh dưới đây là bản SVG của cùng các glyph (GitHub không hiển thị font tuỳ biến nên README dùng SVG).

### Logo

| Hiển thị | Màu / đơn sắc | Nội dung |
|---|---|---|
| <img src="https://uef-edu.github.io/UEFPro/icons/svg/uef-vi-color.svg" height="56" alt="Logo UEF tiếng Việt"> | U+E100 / U+E000 | Logo kèm tên trường tiếng Việt |
| <img src="https://uef-edu.github.io/UEFPro/icons/svg/uef-en-color.svg" height="56" alt="Logo UEF tiếng Anh"> | U+E101 / U+E001 | Logo kèm tên trường tiếng Anh |
| <img src="https://uef-edu.github.io/UEFPro/icons/svg/uef-mark-color.svg" height="48" alt="UEF mark"> | U+E102 / U+E002 | Biểu tượng + chữ UEF, không kèm tên trường |
| <img src="https://uef-edu.github.io/UEFPro/icons/svg/uef-wordmark-round.svg" height="32" alt="Chữ UEF bo góc"> | U+E103 / U+E003 | Logo chữ UEF, bo góc |
| <img src="https://uef-edu.github.io/UEFPro/icons/svg/uef-wordmark-sharp.svg" height="32" alt="Chữ UEF góc vuông"> | U+E104 / U+E004 | Logo chữ UEF, góc vuông |

Theo quy chuẩn nhận diện, trên nền tối hoặc hoa văn cần đặt logo trong khung trắng bo góc: dùng [uef-vi-panel.svg](icons/svg/uef-vi-panel.svg), [uef-en-panel.svg](icons/svg/uef-en-panel.svg). Bản trắng ([Việt](icons/svg/uef-vi-white.svg), [Anh](icons/svg/uef-en-white.svg)) dùng trên nền đỏ. Logo chữ UEF không thay logo chính trên văn bản hành chính, bằng cấp, giấy tờ pháp lý.

> [!WARNING]
> Bản không kèm tên trường (U+E102 / U+E002, `uef-mark-color.svg`) chưa được phòng Truyền thông xác nhận. Quy chuẩn nhận diện (trang 9–10) yêu cầu giữ đủ chi tiết của logo và xếp việc tự bỏ chi tiết vào các trường hợp dùng sai. Khi dùng mới, hãy chọn bản có tên trường.

### Icon ứng dụng

| Ứng dụng | Icon | Icon kèm tên | Badge | Mã icon (màu / đơn sắc) | Mã icon kèm tên | Mã badge | Shortcode |
|---|---|---|---|---|---|---|---|
| UEF ID | <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-uef-id.svg" height="40" alt="UEF ID"> | <picture><source media="(prefers-color-scheme: dark)" srcset="https://uef-edu.github.io/UEFPro/icons/svg/lockup-uef-id-white.svg"><img src="https://uef-edu.github.io/UEFPro/icons/svg/lockup-uef-id.svg" height="32" alt="UEF ID"></picture> | <img src="https://uef-edu.github.io/UEFPro/icons/svg/badge-uef-id.svg" height="26" alt="UEF ID"> | U+E120 / U+E020 | U+E130 / U+E030 | U+E010 | `:uefid:` |
| LMS | <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-lms.svg" height="40" alt="LMS"> | <picture><source media="(prefers-color-scheme: dark)" srcset="https://uef-edu.github.io/UEFPro/icons/svg/lockup-lms-white.svg"><img src="https://uef-edu.github.io/UEFPro/icons/svg/lockup-lms.svg" height="32" alt="LMS"></picture> | <img src="https://uef-edu.github.io/UEFPro/icons/svg/badge-lms.svg" height="26" alt="LMS"> | U+E121 / U+E021 | U+E131 / U+E031 | U+E011 | `:lms:` |
| Workplace | <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-workplace.svg" height="40" alt="Workplace"> | <picture><source media="(prefers-color-scheme: dark)" srcset="https://uef-edu.github.io/UEFPro/icons/svg/lockup-workplace-white.svg"><img src="https://uef-edu.github.io/UEFPro/icons/svg/lockup-workplace.svg" height="32" alt="Workplace"></picture> | <img src="https://uef-edu.github.io/UEFPro/icons/svg/badge-workplace.svg" height="26" alt="Workplace"> | U+E122 / U+E022 | U+E132 / U+E032 | U+E012 | `:workplace:` |
| WP | <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-wp.svg" height="40" alt="WP"> | <picture><source media="(prefers-color-scheme: dark)" srcset="https://uef-edu.github.io/UEFPro/icons/svg/lockup-wp-white.svg"><img src="https://uef-edu.github.io/UEFPro/icons/svg/lockup-wp.svg" height="32" alt="WP"></picture> | <img src="https://uef-edu.github.io/UEFPro/icons/svg/badge-wp.svg" height="26" alt="WP"> | U+E123 / U+E023 | U+E133 / U+E033 | U+E013 | `:wp:` |
| Đào tạo | <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-dao-tao.svg" height="40" alt="Đào tạo"> | <picture><source media="(prefers-color-scheme: dark)" srcset="https://uef-edu.github.io/UEFPro/icons/svg/lockup-dao-tao-white.svg"><img src="https://uef-edu.github.io/UEFPro/icons/svg/lockup-dao-tao.svg" height="32" alt="Đào tạo"></picture> | <img src="https://uef-edu.github.io/UEFPro/icons/svg/badge-dao-tao.svg" height="26" alt="Đào tạo"> | U+E124 / U+E024 | U+E134 / U+E034 | U+E014 | `:daotao:` |
| LMS Sau đại học | <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-lms-sdh.svg" height="40" alt="LMS Sau đại học"> | <picture><source media="(prefers-color-scheme: dark)" srcset="https://uef-edu.github.io/UEFPro/icons/svg/lockup-lms-sdh-white.svg"><img src="https://uef-edu.github.io/UEFPro/icons/svg/lockup-lms-sdh.svg" height="32" alt="LMS Sau đại học"></picture> | <img src="https://uef-edu.github.io/UEFPro/icons/svg/badge-lms-sdh.svg" height="26" alt="LMS Sau đại học"> | U+E125 / U+E025 | U+E135 / U+E035 | U+E015 | `:lmssdh:` |
| Thư viện | <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-thu-vien.svg" height="40" alt="Thư viện"> | <picture><source media="(prefers-color-scheme: dark)" srcset="https://uef-edu.github.io/UEFPro/icons/svg/lockup-thu-vien-white.svg"><img src="https://uef-edu.github.io/UEFPro/icons/svg/lockup-thu-vien.svg" height="32" alt="Thư viện"></picture> | <img src="https://uef-edu.github.io/UEFPro/icons/svg/badge-thu-vien.svg" height="26" alt="Thư viện"> | U+E126 / U+E026 | U+E136 / U+E036 | U+E016 | `:thuvien:` |
| Email | <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-email.svg" height="40" alt="Email"> | <picture><source media="(prefers-color-scheme: dark)" srcset="https://uef-edu.github.io/UEFPro/icons/svg/lockup-email-white.svg"><img src="https://uef-edu.github.io/UEFPro/icons/svg/lockup-email.svg" height="32" alt="Email"></picture> | <img src="https://uef-edu.github.io/UEFPro/icons/svg/badge-email.svg" height="26" alt="Email"> | U+E127 / U+E027 | U+E137 / U+E037 | U+E017 | `:email:` |
| eOffice | <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-eoffice.svg" height="40" alt="eOffice"> | <picture><source media="(prefers-color-scheme: dark)" srcset="https://uef-edu.github.io/UEFPro/icons/svg/lockup-eoffice-white.svg"><img src="https://uef-edu.github.io/UEFPro/icons/svg/lockup-eoffice.svg" height="32" alt="eOffice"></picture> | <img src="https://uef-edu.github.io/UEFPro/icons/svg/badge-eoffice.svg" height="26" alt="eOffice"> | U+E128 / U+E028 | U+E138 / U+E038 | U+E018 | `:eoffice:` |
| SSO | <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-sso.svg" height="40" alt="SSO"> | <picture><source media="(prefers-color-scheme: dark)" srcset="https://uef-edu.github.io/UEFPro/icons/svg/lockup-sso-white.svg"><img src="https://uef-edu.github.io/UEFPro/icons/svg/lockup-sso.svg" height="32" alt="SSO"></picture> | <img src="https://uef-edu.github.io/UEFPro/icons/svg/badge-sso.svg" height="26" alt="SSO"> | U+E129 / U+E029 | U+E139 / U+E039 | U+E019 | `:sso:` |
| Help | <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-help.svg" height="40" alt="Help"> | <picture><source media="(prefers-color-scheme: dark)" srcset="https://uef-edu.github.io/UEFPro/icons/svg/lockup-help-white.svg"><img src="https://uef-edu.github.io/UEFPro/icons/svg/lockup-help.svg" height="32" alt="Help"></picture> | <img src="https://uef-edu.github.io/UEFPro/icons/svg/badge-help.svg" height="26" alt="Help"> | U+E12A / U+E02A | U+E13A / U+E03A | U+E01A | `:help:` |

### Ba bảng màu

| Bảng màu | Icon | Class CSS | Thư mục SVG |
|---|---|---|---|
| **Theo nhóm** (mặc định) | <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-dao-tao.svg" height="36" alt="Đào tạo"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-lms.svg" height="36" alt="LMS"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-thu-vien.svg" height="36" alt="Thư viện"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-workplace.svg" height="36" alt="Workplace"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-email.svg" height="36" alt="Email"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-eoffice.svg" height="36" alt="eOffice"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-uef-id.svg" height="36" alt="UEF ID"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-help.svg" height="36" alt="Help"> | không cần | `icons/svg/` |
| **Tông lạnh**, mỗi app một màu | <img src="https://uef-edu.github.io/UEFPro/icons/svg/cool/app-dao-tao.svg" height="36" alt="Đào tạo"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/cool/app-lms.svg" height="36" alt="LMS"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/cool/app-thu-vien.svg" height="36" alt="Thư viện"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/cool/app-workplace.svg" height="36" alt="Workplace"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/cool/app-email.svg" height="36" alt="Email"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/cool/app-eoffice.svg" height="36" alt="eOffice"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/cool/app-uef-id.svg" height="36" alt="UEF ID"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/cool/app-help.svg" height="36" alt="Help"> | `uef-icons-cool` | `icons/svg/cool/` |
| **Nhiều sắc**, mỗi app một màu | <img src="https://uef-edu.github.io/UEFPro/icons/svg/vivid/app-dao-tao.svg" height="36" alt="Đào tạo"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/vivid/app-lms.svg" height="36" alt="LMS"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/vivid/app-thu-vien.svg" height="36" alt="Thư viện"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/vivid/app-workplace.svg" height="36" alt="Workplace"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/vivid/app-email.svg" height="36" alt="Email"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/vivid/app-eoffice.svg" height="36" alt="eOffice"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/vivid/app-uef-id.svg" height="36" alt="UEF ID"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/vivid/app-help.svg" height="36" alt="Help"> | `uef-icons-vivid` | `icons/svg/vivid/` |

Mặc định màu chia theo nhóm: xanh UEF cho học tập, teal của Workplace cho công việc, xanh đậm cho tài khoản và hỗ trợ. Ba cặp dùng chung một hình: LMS và LMS Sau đại học, Workplace và WP, UEF ID và SSO; vì vậy luôn để tên cạnh icon.

Bộ icon và các màu ngoài xanh UEF là đề xuất thiết kế, chưa thuộc bộ nhận diện chính thức của trường.

### Cách dùng

Chép `uef-icons.css` và `UEFProIcons-Regular.woff2` từ [fonts/icons](fonts/icons) vào dự án, rồi:

```html
<link rel="stylesheet" href="uef-icons.css">
<span class="uef-icon uef-app-lms" aria-hidden="true"></span> LMS
```

**[Hướng dẫn đầy đủ cho dev, designer và AI agent](documentation/UEF-ICONS-GUIDE.md)**. Dữ liệu cho máy đọc: [icons/icons.json](icons/icons.json).

Logo mặc định dùng đỏ `#ED1C24` theo file logo gốc. Muốn dùng đỏ `#EA0000` ghi trong tài liệu quy chuẩn:

```css
@font-palette-values --uef-guideline { font-family: "UEF Pro Icons"; override-colors: 0 #EA0000; }
.logo { font-palette: --uef-guideline; }
```

Build lại: chạy lần lượt `icons/build_icons.py`, `icons/export_svgs.py`, `icons/export_web.py` (cần `fonttools`, `brotli` và `skia-pathops`); chi tiết trong [AGENTS.md](AGENTS.md). Nguồn logo ở [icons/svg](icons/svg). Logo UEF là nhãn hiệu của UEF; chỉ dùng theo quy định nhận diện thương hiệu của trường.

## Tài liệu

- [Hướng dẫn dùng UEF Pro Icons cho dev, designer và AI agent](documentation/UEF-ICONS-GUIDE.md)
- [AGENTS.md: cách sửa bộ icon và quy tắc cho AI agent](AGENTS.md)
- [Đánh giá đưa logo UEF và icon sản phẩm (UEF ID, LMS, Workplace) vào font](documentation/UEF-ICONS-FEASIBILITY.md)

## Giấy phép

Phát hành theo [SIL Open Font License 1.1](OFL.txt).

---

UEF Pro là bản fork từ [Be Vietnam Pro](https://github.com/bettergui/BeVietnamPro) của Be Vietnam Pro Project Authors (Lam Bao, Tony Le, Vietanh Nguyen; Yellow Type Foundry), theo giấy phép OFL 1.1.
