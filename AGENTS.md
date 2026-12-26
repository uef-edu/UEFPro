# Hướng dẫn cho AI agent

Repo chứa hai font: **UEF Pro** (font chữ, dựng từ `sources/`) và **UEF Pro Icons** (logo UEF và icon ứng dụng, dựng từ `icons/`).

Chỉ cần dùng icon trong dự án khác thì đọc [hướng dẫn sử dụng](documentation/UEF-ICONS-GUIDE.md) và [icons/icons.json](icons/icons.json), không cần phần còn lại của file này.

## Sửa UEF Pro Icons

Sửa bảng dữ liệu và hình vẽ trong `icons/build_icons.py`, rồi chạy từ thư mục gốc:

```
pip install fonttools brotli skia-pathops
python icons/build_icons.py && python icons/export_svgs.py && python icons/export_web.py
```

Các file sau sinh tự động, đừng sửa tay:

- `fonts/icons/*`
- `icons/icons.json`, `icons/specimen.html`
- `icons/svg/app-*`, `badge-*`, `lockup-*`, `uef-mark-color.svg`, `icons/svg/cool/`, `icons/svg/vivid/`

Các file `icons/svg/uef-*` còn lại là logo gốc từ bộ nhận diện của trường. Không vẽ lại, không đổi màu.

### Quy tắc bắt buộc

- `APPS` chỉ được thêm vào cuối. Thứ tự quyết định mã ký tự và số màu trong font; đổi thứ tự là hỏng mọi nơi đang dùng. Cách chia mã hiện tại chứa tối đa 16 ứng dụng; quá số đó build sẽ dừng.
- Không đổi tên (`slug`), shortcode hoặc hình của ứng dụng đã có khi chưa được yêu cầu.
- Tên của cùng một hệ thống dùng chung một hình: LMS và LMS Sau đại học, Workplace và WP, UEF ID và SSO.
- Hình trắng trên nền ô phải đạt tương phản 4,5:1; chi tiết phải đạt 3:1 so với phần nó nằm trên. Đúng cho cả ba bảng màu trong `SCHEMES`.
- Không dùng đỏ của logo cho icon ứng dụng.

### Thêm một ứng dụng

1. Thêm hình vào `pictograms()` trên lưới 24×24, hoặc dùng lại hình có sẵn. Chi tiết nằm ngoài phần trắng thì thêm tên hình vào `BESIDE`.
2. Thêm một dòng vào **cuối** `APPS`: tên file, tên hiển thị, nhóm, shortcode, hình. Shortcode chỉ gồm chữ a–z.
3. Hình mới thì thêm màu cho `cool` và `vivid` trong `SCHEMES`; bỏ qua thì dùng màu của nhóm.
4. Build lại, rồi xem `git status`: SVG của các ứng dụng cũ không được đổi. Mở `icons/specimen.html` và xem icon mới ở cỡ 16, 20, 24 px trên nền sáng và nền tối.
5. Cập nhật bảng trong `README.md`, `documentation/UEF-ICONS-GUIDE.md` và `documentation/CHANGELOG.md`.

Hình trong `README.md` và hướng dẫn phải dùng địa chỉ đầy đủ `https://uef-edu.github.io/UEFPro/...`, không dùng đường dẫn tương đối, vì máy chủ ảnh mặc định của GitHub hay lỗi 503. Địa chỉ này là GitHub Pages lấy từ `main`, nên hình mới chỉ hiện sau khi merge. Đặt cỡ hình bằng `width`; dùng `height` thì GitHub co hình lại trong bảng.

## Sửa font chữ UEF Pro

Xem phần "Build font" trong [README.md](README.md). CI chỉ kiểm tra font chữ, không kiểm tra font icon.

## Phát hành

Làm theo phần "Phát hành" trong [README.md](README.md). Hai việc dễ quên:

- `release/DOC-TRUOC.txt` nhắc lại các cảnh báo về logo và icon trong `README.md` và hướng dẫn. Sửa một nơi thì sửa cả ba.
- Thêm hoặc đổi tên thư mục trong `fonts/` thì sửa cả danh sách file trong `release/package.py`.
