# Hướng dẫn dùng UEF Pro Icons

Logo UEF và icon của 11 ứng dụng trong trường, có sẵn dạng font và SVG. Tài liệu này dành cho dev, designer và AI agent.

## Chọn nhanh

| Bạn cần | Dùng |
|---|---|
| Icon trong web, app | [uef-icons.css](../fonts/icons/uef-icons.css) và [file WOFF2](../fonts/icons/UEFProIcons-Regular.woff2) |
| Figma, slide, Word, email, favicon | SVG trong [icons/svg](../icons/svg) |
| Tra tên, class, mã ký tự, màu bằng máy | [icons.json](../icons/icons.json) |
| Xem tất cả bằng mắt | [Trang mẫu](https://uef-edu.github.io/UEFPro/icons/specimen.html) |

## Tên ứng dụng

| Ứng dụng | `<app>` trong class và tên file | Shortcode |
|---|---|---|
| UEF ID | `uef-id` | `:uefid:` |
| LMS | `lms` | `:lms:` |
| Workplace | `workplace` | `:workplace:` |
| WP | `wp` | `:wp:` |
| Đào tạo | `dao-tao` | `:daotao:` |
| LMS Sau đại học | `lms-sdh` | `:lmssdh:` |
| Thư viện | `thu-vien` | `:thuvien:` |
| Email | `email` | `:email:` |
| eOffice | `eoffice` | `:eoffice:` |
| SSO | `sso` | `:sso:` |
| Help | `help` | `:help:` |

LMS và LMS Sau đại học, Workplace và WP, UEF ID và SSO dùng chung hình. Vì vậy **luôn để tên cạnh icon**; nơi chỉ hiện icon thì thêm tooltip.

## Ba bảng màu

| Bảng màu | Icon | Class CSS | Thư mục SVG |
|---|---|---|---|
| **Theo nhóm** (mặc định) | <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-dao-tao.svg" height="32" alt="Đào tạo"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-lms.svg" height="32" alt="LMS"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-thu-vien.svg" height="32" alt="Thư viện"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-workplace.svg" height="32" alt="Workplace"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-email.svg" height="32" alt="Email"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-eoffice.svg" height="32" alt="eOffice"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-uef-id.svg" height="32" alt="UEF ID"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/app-help.svg" height="32" alt="Help"> | không cần | `icons/svg/` |
| **Tông lạnh**, mỗi app một màu | <img src="https://uef-edu.github.io/UEFPro/icons/svg/cool/app-dao-tao.svg" height="32" alt="Đào tạo"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/cool/app-lms.svg" height="32" alt="LMS"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/cool/app-thu-vien.svg" height="32" alt="Thư viện"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/cool/app-workplace.svg" height="32" alt="Workplace"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/cool/app-email.svg" height="32" alt="Email"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/cool/app-eoffice.svg" height="32" alt="eOffice"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/cool/app-uef-id.svg" height="32" alt="UEF ID"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/cool/app-help.svg" height="32" alt="Help"> | `uef-icons-cool` | `icons/svg/cool/` |
| **Nhiều sắc**, mỗi app một màu | <img src="https://uef-edu.github.io/UEFPro/icons/svg/vivid/app-dao-tao.svg" height="32" alt="Đào tạo"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/vivid/app-lms.svg" height="32" alt="LMS"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/vivid/app-thu-vien.svg" height="32" alt="Thư viện"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/vivid/app-workplace.svg" height="32" alt="Workplace"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/vivid/app-email.svg" height="32" alt="Email"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/vivid/app-eoffice.svg" height="32" alt="eOffice"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/vivid/app-uef-id.svg" height="32" alt="UEF ID"> <img src="https://uef-edu.github.io/UEFPro/icons/svg/vivid/app-help.svg" height="32" alt="Help"> | `uef-icons-vivid` | `icons/svg/vivid/` |

Dùng bảng **theo nhóm** nếu không có lý do khác: xanh UEF cho học tập, teal của Workplace cho công việc, xanh đậm cho tài khoản và hỗ trợ. Bảng **tông lạnh** hợp với trang có nhiều ứng dụng đặt cạnh nhau. Bảng **nhiều sắc** dễ phân biệt nhất nhưng xa nhận diện UEF nhất. Trong một hệ thống chỉ dùng một bảng màu.

## Cho dev

**1. Cài.** Chép `uef-icons.css` và `UEFProIcons-Regular.woff2` từ [fonts/icons](../fonts/icons) vào cùng một thư mục trong dự án, rồi nạp file CSS. Ghi lại phiên bản hoặc commit đã lấy để sau này cập nhật.

```html
<link rel="stylesheet" href="/fonts/uef-icons.css">
```

**2. Đặt icon.** Thay `lms` bằng tên trong bảng ở trên.

```html
<!-- Có tên bên cạnh: ẩn icon với trình đọc màn hình -->
<a href="#"><span class="uef-icon uef-app-lms" aria-hidden="true"></span> LMS</a>

<!-- Icon đứng một mình: phải có nhãn -->
<a href="#" title="LMS"><span class="uef-icon uef-app-lms" role="img" aria-label="LMS"></span></a>

<!-- Icon kèm tên, badge, icon đơn sắc theo màu chữ -->
<span class="uef-icon uef-lockup-lms" role="img" aria-label="LMS"></span>
<span class="uef-icon uef-badge-lms" role="img" aria-label="LMS"></span>
<span class="uef-icon uef-mono uef-app-lms" role="img" aria-label="LMS"></span>
```

React:

```tsx
export function UefIcon({ app, label }: { app: string; label?: string }) {
  return (
    <span
      className={`uef-icon uef-app-${app}`}
      {...(label ? { role: 'img', 'aria-label': label } : { 'aria-hidden': true })}
    />
  )
}
```

**3. Cỡ.** Ô icon cao bằng 80% `font-size`. Muốn ô 24 px thì đặt `font-size: calc(24px / 0.8)`. Không dùng ô nhỏ hơn 16 px.

**4. Đổi bảng màu.** Thêm class vào thẻ cha bất kỳ, kể cả `body`:

```html
<body class="uef-icons-cool">
```

Muốn một ứng dụng lấy màu từ bảng khác thì dùng số trong `paletteEntries` của `icons.json`. Ví dụ Đào tạo theo bảng tông lạnh, các icon còn lại giữ mặc định:

```css
@font-palette-values --rieng {
  font-family: "UEF Pro Icons";
  override-colors: 9 #5553B8, 10 #8A88CE; /* nền ô, chi tiết */
}
body { font-palette: --rieng; }
```

Đổi bảng màu cần Chrome/Edge 101, Firefox 107 hoặc Safari 15.4 trở lên. Trình duyệt cũ hơn vẫn hiện icon, nhưng theo bảng mặc định.

**5. Nền tối.** Tên trong icon kèm tên theo `color` của trang nên tự đọc được. Với SVG, dùng `lockup-<app>-white.svg`. Logo UEF trên nền tối phải dùng bản có khung trắng: `uef-vi-panel.svg`, `uef-en-panel.svg`.

**6. Shortcode.** Trong phần tử có class `uef-icon`, gõ `:lms:` sẽ ra icon. Chỉ dùng chữ thường. Hợp với nội dung soạn tay; trong mã nguồn nên dùng class.

## Cho designer

Dùng SVG, vì chưa thử font này trong Figma, Adobe và Office. Phần mềm không hỗ trợ font màu sẽ chỉ hiện bản một màu.

| File | Nội dung |
|---|---|
| `app-<app>.svg` | Icon |
| `lockup-<app>.svg` | Icon kèm tên, nền sáng |
| `lockup-<app>-white.svg` | Icon kèm tên, nền tối |
| `badge-<app>.svg` | Nhãn tên |
| `uef-vi-color.svg`, `uef-en-color.svg` | Logo UEF tiếng Việt, tiếng Anh |
| `uef-vi-panel.svg`, `uef-en-panel.svg` | Logo trong khung trắng, cho nền tối hoặc hoa văn |
| `uef-vi-white.svg`, `uef-en-white.svg` | Logo trắng, cho nền đỏ |

Ba bảng màu có cùng tên file ở ba thư mục, nên đổi bảng chỉ là đổi thư mục (logo chỉ có trong `icons/svg/`).

Màu nền ô icon; hình luôn màu trắng:

| Ứng dụng | Theo nhóm | Tông lạnh | Nhiều sắc |
|---|---|---|---|
| Đào tạo | `#0077C0` | `#5553B8` | `#6C4AB3` |
| LMS, LMS Sau đại học | `#0077C0` | `#0077C0` | `#0077C0` |
| Thư viện | `#0077C0` | `#7A46A5` | `#A65C12` |
| Workplace, WP | `#0E7C86` | `#0E7C86` | `#0E7C86` |
| Email | `#0E7C86` | `#0A7DA1` | `#B2385F` |
| eOffice | `#0E7C86` | `#277A55` | `#2C7F44` |
| UEF ID, SSO | `#0A3D73` | `#0A3D73` | `#0A3D73` |
| Help | `#0A3D73` | `#4F5F74` | `#4F5F74` |

## Quy tắc chung

> [!WARNING]
> Logo không kèm tên trường (`uef-mark-color.svg`, class `uef-mark`) chưa được phòng Truyền thông xác nhận. Quy chuẩn nhận diện (trang 9–10) yêu cầu giữ đủ chi tiết của logo và xếp việc tự bỏ chi tiết vào các trường hợp dùng sai. Khi dùng mới, hãy chọn bản có tên trường: `uef-vi-color.svg` hoặc `uef-en-color.svg`.

- Icon chỉ dùng màu có trong ba bảng trên; logo chỉ dùng các bản có sẵn.
- Không xoay, thêm bóng, thêm viền hoặc cắt ghép icon và logo.
- Không dùng đỏ của logo cho icon ứng dụng: đỏ và xanh UEF sáng ngang nhau nên đặt cạnh nhau bị chói.
- Không dùng icon ứng dụng thay cho logo UEF, và không dùng logo chữ UEF trên văn bản hành chính, bằng cấp, giấy tờ pháp lý.
- Bộ icon, teal và các màu ngoài xanh UEF là đề xuất thiết kế, chưa thuộc bộ nhận diện chính thức. Ấn phẩm chính thức cần hỏi phòng Truyền thông trước.

## Cho AI agent

Đọc [icons.json](../icons/icons.json) trước khi viết mã: file này có đủ tên, class, mã ký tự, file SVG và màu của từng ứng dụng. Không đoán tên class hay mã ký tự.

Dự án nào dùng icon này thì chép đoạn dưới vào `AGENTS.md` hoặc `CLAUDE.md` của dự án đó:

```markdown
## Icon ứng dụng UEF

- Khi cần icon cho UEF ID, SSO, LMS, LMS Sau đại học, Workplace, WP, Đào tạo, Thư viện, Email, eOffice, Help: dùng UEF Pro Icons (repo uef-edu/UEFPro). Không tự vẽ, không dùng emoji hay icon thư viện khác thay thế.
- Tra tên, class, mã ký tự, SVG trong https://github.com/uef-edu/UEFPro/blob/main/icons/icons.json. Không đoán.
- Web: `<span class="uef-icon uef-app-<app>" aria-hidden="true"></span>` đặt cạnh tên ứng dụng. Icon đứng một mình thì đổi `aria-hidden` thành `role="img"` và `aria-label`.
- LMS và LMS Sau đại học, Workplace và WP, UEF ID và SSO dùng chung hình: luôn hiện tên hoặc tooltip.
- Giữ bảng màu dự án đang dùng. Chưa có thì dùng bảng mặc định, không thêm class màu.
- Cỡ ô icon = 0,8 × `font-size`, nhỏ nhất 16 px.
- Không vẽ lại icon và logo, không dùng màu ngoài các bảng màu của bộ icon. Logo UEF trên nền tối dùng `uef-vi-panel.svg` hoặc `uef-en-panel.svg`.
- Khi thêm logo UEF mới, dùng bản có tên trường. Không dùng `uef-mark` hay `uef-mark-color.svg` khi phòng Truyền thông chưa xác nhận.
```

Cần sửa chính bộ icon thì đọc [AGENTS.md](../AGENTS.md).
