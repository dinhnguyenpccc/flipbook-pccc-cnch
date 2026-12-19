# Sổ tay an toàn PCCC & CNCH

Website tĩnh trên GitHub Pages, gồm:

- **Trang mục lục** (`index.html`): trang đầu của site, liệt kê các flipbook (ảnh bìa, chương chính, nút đọc và tải PDF) và bài trắc nghiệm. Khi thêm flipbook mới, thêm một thẻ `<article class="book">` vào trang này.
- **Sổ tay chung** (`so-tay-chung/`): flipbook 29 trang về phòng cháy, chữa cháy, thoát nạn, cứu nạn và sơ cấp cứu.
- **Sổ tay khu dân cư** (`khu-dan-cu/`): flipbook 32 trang dành cho trưởng thôn, tổ trưởng tổ dân phố và thành viên đội dân phòng, biên soạn từ Tài liệu 02 (C07 & Trường Đại học PCCC, 6/2025). Gồm tổ chức tại chỗ, phòng ngừa, xử lý cháy, thoát nạn, cứu nạn, tình huống, bảng việc và phiếu liên lạc.
- **Sổ tay chuyên đề: PCCC & CNCH trong sản xuất giấy** (`san-xuat-giay/`): flipbook 28 trang về nguy cơ cháy, nổ theo từng công đoạn nhà máy giấy, xử lý khi có cháy, sự cố, cứu nạn trong không gian hạn chế, kẹt máy và sơ cứu.
- **Sổ tay chuyên đề: PCCC & CNCH trong in ấn công nghiệp** (`in-an-cong-nghiep/`): flipbook 28 trang về nguy cơ cháy, nổ từ mực, dung môi, tĩnh điện, lò sấy và đèn UV; phòng cháy theo công đoạn (pha mực, máy in, rửa lô, cán màng, kho), xử lý cháy và tràn dung môi, cứu người kẹt khe lô, ngạt hơi dung môi và sơ cứu.
- **Trắc nghiệm** (`trac-nghiem/`): bài kiểm tra kiến thức đi kèm sổ tay chung.

Mỗi thư mục flipbook có `index.html`, bản PDF và `cover.webp` (ảnh bìa dùng cho trang mục lục).

## Biên tập sổ tay khu dân cư và in ấn công nghiệp

Sửa nội dung và nguồn tại `khu-dan-cu/content.json` (hoặc `in-an-cong-nghiep/content.json`), giao diện tại `reader-template.html` cùng thư mục, rồi chạy `python3 khu-dan-cu/build.py` (hoặc `python3 in-an-cong-nghiep/build.py`) để tạo lại PDF, ảnh bìa và trình đọc. Công cụ tạo sử dụng Python với `reportlab`, `PyMuPDF`, `Pillow` và phông Noto Sans (dự phòng DejaVu Sans).

Trình đọc hoạt động ngoại tuyến, không dùng thư viện hoặc phông từ CDN. Đặt `index.html` và PDF cùng thư mục để tải PDF; hỗ trợ lật trang, vuốt, phím mũi tên, mục lục tìm kiếm tiếng Việt không dấu, chữ lớn và in. Chỉ dẫn mục và số trang trích nguồn là của Tài liệu 02 bản gốc.
