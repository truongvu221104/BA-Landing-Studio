# Phase 00 — Khảo sát

Ngày 30/12/2026 · BA Landing Studio · Chế độ Operate của Impeccable

## Hiện trạng

[Popup cũ ở 1366 × 768](screenshots/before/1366.png) rộng 940 px. Mười trường, năm nút điều hướng và các nút cấu hình tranh chấp cùng một vùng. Hàng lưu bị cắt ở đáy. [Màn hình yêu cầu](screenshots/before/work.png) mở sẵn prompt và JSON, che Order. Lịch sử và đề xuất nằm ở hai nơi. Cấu hình thủ công có thể bị hiểu nhầm là xác minh máy chủ.

Đã chụp trước khi sửa ở 1366, 1440, 1920 và 360 px. Bộ ảnh đối chiếu bàn giao được chụp lại trên cùng bước Order từ bản nguồn trước sửa, gồm cả 768 và 1024 px. Xem [báo cáo](TEST-REPORT.md) để đối chiếu baseline.

## Kiến trúc

| Khu vực | Mã và trách nhiệm |
|---|---|
| Khởi động | app.py gọi backend/app.py. Máy chủ HTTP Python phục vụ frontend tĩnh và nghiệp vụ trên loopback. |
| Giao diện | frontend/index.html, js/app.js, studio.js, dynamic-form.js và modules/*.js. JavaScript thuần, CSS global, workspace, fonts và ai. Không có PRODUCT.md hay DESIGN.md ở gốc khi khảo sát. |
| Nguồn | modules/order.js tạo điều hướng. modules/comparison.js, excel-viewer.js, shared.js và studio.js giữ các màn hình nghiệp vụ. |
| AI thủ công | modules/ai-core.js định nghĩa defaults, validURL, templates, input, prompt và validate. modules/ai-panel.js điều phối qua StudioAI.run. |
| API | StudioAI.paid và apiHeaders yêu cầu opt-in. backend/app.py và ai/ai_service.py xử lý API riêng. Trợ lý không đọc phiên ChatGPT. |
| Hàng đợi | Web Locks tuần tự hóa thao tác. localStorage ba.ai.v1 có config, một active, tối đa 80 history và notes theo phiên bản cùng bước. Không có hàng đợi gửi tự động. |
| Kiểm thử | scripts/run_qa.py sao chép nguồn sang thư mục tạm, chạy legacy, unit, regression, integration và Edge E2E. |

Thứ tự tab thực tế là 0 Order, 2 Đối chiếu, 1 Cấu hình, 3 Xác nhận VH, 6 Giao diện, 5 User Story, 4 Xuất tài liệu. Bước kiểm thử có mã -1, dữ liệu TEST. Giữ các ID này để đọc lại dữ liệu cũ.
