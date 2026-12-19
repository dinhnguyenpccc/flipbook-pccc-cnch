# Hướng dẫn cho tác tử lập trình (Codex, Claude Code)

Website tĩnh trên GitHub Pages: thư viện flipbook PCCC & CNCH và bài trắc nghiệm. Xem `README.md` để biết danh sách sổ tay.

## Cấu trúc một flipbook

Mỗi thư mục sổ tay có `index.html` (trình đọc tự chứa, ảnh trang nhúng base64), một file PDF và `cover.webp`. Hai sổ tay có công cụ tạo:

| Thư mục | Nội dung | Lệnh tạo lại |
| --- | --- | --- |
| `khu-dan-cu/` | 32 trang, khu dân cư | `python3 khu-dan-cu/build.py` |
| `in-an-cong-nghiep/` | 28 trang, in ấn công nghiệp | `python3 in-an-cong-nghiep/build.py` |

- Chỉ sửa `content.json` (chữ, nguồn) và `reader-template.html` (giao diện). **Không sửa tay `index.html`, PDF hay `cover.webp`**: chúng được tạo lại bởi `build.py`.
- Cần `pip install reportlab pymupdf pillow` và phông Noto Sans (`apt-get install fonts-noto-core`), dự phòng DejaVu Sans.
- `build.py` báo lỗi `Page N overflows` khi chữ quá dài: rút gọn nội dung trang đó thay vì giảm cỡ chữ.
- Trang `kind: "cover"` và `"back"` dùng bố cục bìa; trang `kind: "sources"` có `links` (chỉ số bắt đầu từ 1 trong `sources`) để gắn liên kết cho từng mục.
- Phông Noto Sans không có ký tự `→`: trong `content.json` dùng `›`.
- `san-xuat-giay/` và `so-tay-chung/` không có công cụ tạo; sửa trực tiếp `index.html` nếu cần.

## Quy tắc nội dung

- Tiếng Việt có dấu, văn phong ngắn, hành động được. Mỗi trang: `section`, `title`, `lead`, `label` [tiêu đề, phụ đề], 4–5 `items` [tiêu đề, nội dung], `note`, `source`.
- Ký hiệu nguồn ở chân trang: TL03, TL04, TL07 (bộ tài liệu C07 & Trường Đại học PCCC, 6/2025). Chỉ ghi số mục, số trang của tài liệu gốc khi đã đối chiếu bản gốc; nếu chưa, chỉ ghi đến chương.
- Không viết điều trái với an toàn cứu nạn: không lao vào không gian kín, không cứu khi máy còn chạy, không phun nước vào thiết bị mang điện hay chất lỏng dễ cháy đang cháy.
- Số khẩn cấp: 113 an ninh, trật tự; 114 cháy, cứu nạn; 115 cấp cứu.
- Trình đọc chạy ngoại tuyến: không dùng CDN, phông hay thư viện bên ngoài.

## Sau khi thêm sổ tay mới

1. Thêm thẻ `<article class="book">` vào `index.html` ở gốc và cập nhật số cuốn trong `.section-head`.
2. Thêm một dòng mô tả vào `README.md`.
3. Kiểm tra trong trình duyệt: lật trang, phím ←/→, Mục lục, Chế độ đọc, tải PDF, khung 390 px.

## Việc đang mở: sổ tay in ấn công nghiệp (`in-an-cong-nghiep/`)

Bản đầu tiên do Claude Code soạn ngày 19/12/2026. Việc dành cho tác tử tiếp theo (đánh dấu khi xong):

- [ ] Đối chiếu chân trang với bản gốc TL07, TL04, TL03 trên Google Drive (liên kết trong `content.json` → `sources`); bổ sung số mục, số trang khi xác nhận được.
- [ ] Rà soát thuật ngữ chuyên ngành in (in ống đồng, flexo, cán màng, bột phun chống dính) với người làm nghề.
- [ ] Cân nhắc thêm bộ câu hỏi trắc nghiệm về in ấn công nghiệp trong `trac-nghiem/questions.js`.
- [ ] Thêm liên kết chéo tới sổ tay này trong mục "Sổ tay khác" của `san-xuat-giay/index.html`.
