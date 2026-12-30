# 0.4.0 – Shared Knowledge Edition

- Thêm BA_HOME, sao lưu dữ liệu trình duyệt và phục hồi workspace vào thư mục mới.
- Thêm cache ngoại tuyến, manifest SHA-256, phiên bản, ZIP, khóa phát hành và rollback.
- Thêm nhập DOCX, đối chiếu bản cuối, trích xuất có dẫn nguồn, duyệt và hàng đợi riêng.
- Bổ sung tiêu chí dùng chung vào Order mới, checklist tùy chọn và kiểm tra giao diện đã chốt.
- Giữ dự án 1.0, formVersion 2 và các luồng mẫu cũ. Chưa nghiệm thu trên hạ tầng thật.

# 0.4.0-rc1 • Order & UI/UX Redesign

- Đổi bố cục Order, tách thông tin thiếu, chờ VH, cấu hình và mâu thuẫn.
- Thêm lưới Excel chỉ đọc, ảnh nhúng, tìm kiếm tiếng Việt và truy vết ô.
- Thêm quản lý phạm vi, danh sách và chi tiết Đối chiếu.
- Phục vụ Be Vietnam Pro tại máy. Tách CSS, JS và thêm bài kiểm tra Edge.
- Giữ schema 1.0. Ảnh nhúng của dự án nhập mới được lưu kèm ZIP.

# Sắp xếp cấu trúc source (không đổi logic nghiệp vụ)

- Nhóm code theo backend, ai, frontend, data, scripts, tests và config.
- Giữ entry point, API, dữ liệu dự án, cache ảnh và các ZIP cũ; cập nhật đường dẫn QA và đóng gói.
- Lưu bản sao trước khi di chuyển ở .backup/ (không đưa vào gói phát hành).

# 0.3.2-rc1

- Phân loại lỗi chặn và cảnh báo, kiểm tra mốc VIP, gói nạp, trạng thái VH và liên kết AC/BR. Dò tham chiếu theo tên, loại dự án và dữ liệu thư viện thay cho tên tệp.
- Chọn phần tái sử dụng, sửa trước khi áp dụng, bổ sung lịch, trường Khác, lựa chọn nhanh và nhật ký thay đổi VH.
- Thêm nguồn câu hỏi vào bảng Word, caption ảnh, kiểm tra JSON trước khi thay dự án và báo lỗi lưu.
- Thêm cache phân tích, giới hạn retry và thống kê token. Cải thiện thời gian xuất tài liệu có ảnh lặp.
- Bản phân phối dùng thư viện minh họa riêng. Không có migration cơ sở dữ liệu. Không thay đổi SQLite của nhánh 1.0.

# 0.3.1 • Bản kiểm thử nội bộ
- Hỗ trợ cổng dự phòng trên Windows và dùng lại môi trường đã cài. Đọc URL thực tế trong cửa sổ chạy.
- Nhập tên Landing ở cột riêng, ngày Excel, nền tảng dạng cờ. Nâng cấp JSON thiếu trường tùy chọn.
- Cảnh báo khi tab khác vừa lưu. Tránh dùng phản hồi cũ khi nhập tệp. Giữ quyết định Khác trong Vision và tách đề xuất trùng nhãn.
- Kiểm tra mốc VIP trùng, ngày điểm danh, tham chiếu và mệnh giá gói. Sinh AC theo hình thức nhận lượt. Cải thiện chiều rộng và lặp tiêu đề bảng Word.
- Thêm run_qa.py, run_qa.bat và bộ test Edge. Xem docs/QA để biết phạm vi, giới hạn và bằng chứng.
