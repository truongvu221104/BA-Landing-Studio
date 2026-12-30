# Kết quả QA 0.3.0

Đã chạy trên Linux với Python 3.12 và Node, dùng hai ảnh PNG lấy từ T031 Sự kiện Mùa Đông.docx. Không đóng gói các ảnh thử nghiệm hoặc khóa API.

| Kịch bản | Kết quả |
|---|---|
| check_flow.py, workflow.js | Đạt. Mẫu T037 Server, T031, xung đột, lựa chọn phụ thuộc, dữ liệu cũ, giữ nội dung thủ công, xuất nháp và chính thức |
| smoke.js | Đạt với 6 tab cũ dùng DOM mô phỏng |
| test_studio.py và studio_flow.js | Đạt với JavaScript, DOM mô phỏng và HTTP thật. Tạo mục từ US, tải ảnh, gắn tọa độ bằng dữ liệu thử, duyệt, xuất Word, chặn khi US thay đổi |
| Word | Mở lại DOCX bằng python-docx và xác minh có ảnh nội tuyến và dòng đặc tả |
| So sánh ảnh | Thay ảnh, đánh dấu cần kiểm tra, phản hồi Vision giả lập, gọi lại bằng cache, bảo vệ dòng khóa, xử lý câu hỏi |
| ZIP | Xuất, nhập qua HTTP, xóa kho ảnh thử, khôi phục cả hai phiên bản, kiểm tra lại dữ liệu |
| Tách, sao chép, xóa | Đạt theo kịch bản JS |

## Chưa nghiệm thu

- Chưa có khóa để đánh giá Vision thật, độ chính xác chữ, khung và chi phí. Cần đối chiếu ảnh có chữ nhỏ, hai nút trùng tên, PC/Mobile khác vị trí và ảnh thiếu trạng thái với bản BA đã chốt.
- Chromium cục bộ thiếu binary, máy chủ tải trả HTTP 403. Chưa xác minh trực quan bố cục, clipboard, kéo thả, vẽ/cắt/di chuyển bằng chuột, Windows và phân trang Microsoft Word. Kịch bản BA_BROWSER có sẵn cho kiểm tra tiếp.
- Chưa có file Word gốc T037 để so khớp trực tiếp. Dùng mẫu T037 Server tích hợp cho kiểm thử hồi quy.
- Mỗi lần so sánh dùng hai phiên bản gần nhất. Việc phân chia ảnh toàn trang thành section do BA thao tác. Kiểm tra các đề xuất tự động trước khi áp dụng.
