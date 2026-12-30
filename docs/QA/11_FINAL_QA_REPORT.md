# BA Landing Studio 0.3.1 • NOT READY

## 1–2. Kết quả và phiên bản
Kiểm thử trên Windows từ 0.3.0, sửa tại chỗ thành 0.3.1. Thư mục gốc không có Git. Không commit, push, deploy hoặc thay đổi mẫu thật. Bản hoàn tác nằm trong artifacts/rollback-0.3.0.zip. Không giải nén đè dữ liệu đang dùng.

## 3. Trạng thái từng phase

| Phase | Kết luận | Căn cứ và giới hạn |
|---|---|---|
|00|Đã rà soát|00_SOURCE_AUDIT, README, ghi chú QA, mã và cấu trúc mẫu. Chưa kiểm chứng mọi dòng nghiệp vụ|
|01|Một phần|Python 3.12.14, Node 22.18, Edge, venv, cài pip, start.bat hai lần, đường dẫn có dấu, cổng bận. Không ngắt mạng vật lý. Cổng 8765 do tiến trình khác dùng|
|02|Đạt bộ cũ|test.py, --browser, verify, smoke, check_flow, hai nhánh test_studio|
|03|Một phần|Ba Order và fixture mới. Đối chiếu các mốc tại báo cáo 05|
|04|Một phần|Xếp hạng, lưu mẫu, mở lại. Chưa xác nhận đủ sáu cặp nghiệp vụ|
|05|Một phần|30 cấu hình qua bộ sinh. Không phải mọi nhóm đều có câu hỏi riêng|
|06|Một phần|Ngày, số lượt, tỷ lệ, mốc, tham chiếu và mâu thuẫn. Chưa bao phủ đủ 25 tổ hợp|
|07|Một phần|Đồng bộ gói, Khác, Chờ VH, duyệt lại. Chưa xác nhận mọi quan hệ nhiều chức năng|
|08|Mock đạt, Live bị chặn|Thiếu phê duyệt gửi dữ liệu và chi phí|
|09|Một phần|Edge, ảnh, canvas, khóa, phê duyệt. Báo cáo 07|
|10|Mock đạt, Live bị chặn|Chưa xác nhận chất lượng nhận diện và diff thật|
|11|Một phần|Sinh AC, BR và giữ phần viết tay. Cần BA rà soát từng ngoại lệ|
|12|Một phần|15 DOCX và PDF, chưa đọc thủ công đủ 319 trang|
|13|Một phần|ZIP, khôi phục, hai tab, quota, thiếu ảnh. Change khởi động lại HTTP và Edge với kho mới trong cùng tiến trình Python, chưa thử ngắt điện|
|14|Đạt sáu kịch bản đã lập|Chạy từng luồng trên một trong bốn kích thước, chưa đủ ma trận. Thao tác qua UI có dùng sự kiện DOM cho nhóm câu trả lời|
|15|Đã hồi quy, chưa nghiệm thu|15 nhóm đạt. Bản giải nén sạch qua 10 nhóm chọn lọc|

## 4–10. Số liệu
30 ca tổng hợp trong RTM. 22 PASS, 0 FAIL ở lần cuối, 2 BLOCKED, 6 SKIPPED. Tỷ lệ đạt trên số đã chạy 22/22 bằng 100%. Tỷ lệ nhóm yêu cầu đã chạy 22/30 bằng 73,3%. Đây là cách nhóm của QA, không phải độ phủ toàn bộ yêu cầu chi tiết, số assertion hay độ phủ dòng mã. suite.json có 15 nhóm, tách journeys thành 6, cộng kiểm tra bản sạch và Word thành 22.

## 11–14. Lỗi và sửa đổi
Trong 15 lỗi ghi sổ có 0 P0, 9 P1, 6 P2 và 0 P3. Gồm hai lỗi công cụ kiểm thử. Các ca hồi quy liên quan đều đạt, không còn lỗi mở trong danh sách này. Phân loại do QA đánh giá. Chưa đủ cơ sở khẳng định hệ thống hết P0/P1.

Đã sửa cổng, Excel, ngày và tham chiếu, hành vi nhận, mốc, ảnh và Vision, bảo toàn dữ liệu giữa hai tab, cấu trúc Word và bộ test. Xem 04_BUG_REPORT.xlsx. Nguồn thay đổi gồm app.py, engine.py, configuration.py, validation.py, document_generator.py, vision.py, studio.py, studio.js, dynamic-form.js, index.html, start.bat, test.py, test_studio.py. Thêm bộ chạy và kiểm thử trong tests.

## 15–19. Bằng chứng
- AI chỉ kiểm tra mock. Xem 06_AI_VALIDATION.md.
- Edge thật qua sáu luồng T031, T028, T037 VIP, Server, Sinh nhật, Change. Xem 07_UI_SPECIFICATION_TEST.md. Quyết định VH và mô tả dùng fixture, không phải nghiệm thu Vận hành.
- Word mở lại và render. Xem 08_WORD_EXPORT_VALIDATION.md.
- Ba Order đạt baseline 18/10, 9/6, 10/6. T037 Server tách riêng. Xem 05_BUSINESS_VALIDATION.md.
- Tải 100 US, 50 UI mất khoảng 10,44 giây xuất Word nháp. Xem 09_PERFORMANCE_REPORT.md.

## 20–22. Hồ sơ, giới hạn và quyết định
Hồ sơ 00–11 trong docs/QA. Bằng chứng ở artifacts/logs, test-results, screenshots, traces, documents. Chạy run_qa.bat để kiểm tra lại. ZIP 0.3.1 chỉ dùng nội bộ. Bản đóng gói bỏ Order và DOCM gốc, ảnh, cache, các file mẫu DOCX và dữ liệu tại sheet, config, yêu cầu cá nhân trong JSON mẫu. Dữ liệu kinh doanh mẫu và logic vẫn thuộc phạm vi nội bộ. Thư mục nguồn ban đầu giữ nguyên các tệp mẫu đầy đủ.

Rủi ro còn lại gồm tham chiếu có thể trỏ sai đối tượng sau đánh lại số, dữ liệu cũ khi chọn mẫu, quy tắc ngôn ngữ tự do, AC chung chung, định danh T031 theo tên tệp, Vision nhận diện sai và phân trang. Không dùng bản Word thử làm căn cứ phát triển. Chưa có phê duyệt API, chưa hoàn tất kiểm tra nghiệp vụ, giao diện và Word chi tiết. Kết luận NOT READY.
