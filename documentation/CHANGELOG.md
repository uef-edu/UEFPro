# Changelog

## 1.2.0

Cập nhật UEF Pro Icons lên 1.100. Font chữ UEF Pro không đổi so với 1.1.0.

- Thay logo cũ (chữ UEF có chân) bằng logo mới, lấy từ file vector gốc. Mã U+E000–E002 và U+E100–E102 giữ nguyên nhưng hiển thị logo mới.
- Thêm logo chữ UEF bo góc và góc vuông (U+E003, U+E004).
- Thêm icon, icon kèm tên và badge cho 11 ứng dụng: UEF ID, LMS, Workplace, WP, Đào tạo, LMS Sau đại học, Thư viện, Email, eOffice, SSO, Help.
- Ba bảng màu trong cùng một font: theo nhóm (mặc định), tông lạnh, nhiều sắc. Đổi bằng `font-palette` hoặc class trong `uef-icons.css`; SVG có thư mục riêng cho từng bảng.
- Ba cặp dùng chung một hình: LMS và LMS Sau đại học, Workplace và WP, UEF ID và SSO.
- Tên trong icon kèm tên theo màu chữ của trang; bản SVG có thêm `lockup-*-white.svg` cho nền tối.
- Thêm shortcode, ví dụ `:lms:`.
- Thêm `uef-icons.css` (class dùng ngay), `icons.json` (cho máy đọc), hướng dẫn sử dụng và `AGENTS.md`.
- Dòng chữ của font căn giữa theo icon, nên icon không còn nằm cao hơn chữ bên cạnh trong nút, thẻ và menu.
- Chuyển màu từ COLRv1 sang COLRv0; thêm bảng màu 1 với đỏ #EA0000 cho logo.
- Tên glyph đổi gạch nối thành gạch dưới; UPM đổi từ 1000 thành 4000 (cỡ hiển thị không đổi).
- Gói desktop có thêm bộ SVG. Gói web có thêm `uef-icons.css`, được `uef-pro.css` nạp sẵn.

## 1.1.0

- Thêm chữ số tabular (`tnum`) cho cả 9 weight, upright và italic.
- Thêm số 0 gạch chéo (`zero`), kể cả khi dùng cùng `tnum`.
- Thêm ký tự: ← ↑ → ↓ ↔ ↕ ✓ № μ (U+03BC) và dấu nối không ngắt dòng U+2011.
- Metadata: vendor ID `UEF`, nhà sản xuất UEF, version 1.001; vẫn giữ ghi công Be Vietnam Pro.
- Thêm tên hiển thị cho `ss01` (chữ a một tầng).
- Thêm CI build và Fontbakery (GitHub Actions).

## 1.0.0

- Bản phát hành đầu tiên, fork từ Be Vietnam Pro.
