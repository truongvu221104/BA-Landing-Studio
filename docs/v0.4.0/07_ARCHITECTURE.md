# Thiết kế kỹ thuật

HTML là điểm nạp. frontend/js/app.js điều phối API, localStorage, render chung và xuất. modules/order.js xử lý nhóm vấn đề, biểu mẫu, điều hướng. modules/excel-viewer.js dựng bảng, tra cứu, phân trang, tìm kiếm và ảnh. modules/comparison.js phụ trách danh sách, phạm vi và đối chiếu. Giữ dynamic-form.js và studio.js tại vị trí cũ vì các bài kiểm thử và API sử dụng trực tiếp. Không có bước build trong runtime.

Dự án schema 1.0 bổ sung projectId khi phân tích mới, original khi có nguồn, changedAt và changedBy khi chỉnh sửa, embedded trên sheet. Thuộc tính tùy chọn, không sửa ngược file nguồn. Phiên bản cũ thiếu ảnh nhúng chỉ có địa chỉ ảnh. Không suy đoán giá trị trước khi chỉnh sửa. Cấu hình hiển thị trong ba.view.<id> tách khỏi order và previous.

Backend phục vụ các loại tệp tĩnh theo danh sách cho phép. Kho ảnh UI và ảnh Excel dùng đuôi riêng. Kiểm tra hash khi khôi phục. Không đưa ảnh Excel dạng base64 vào JSON. Không có dependency Python mới. Dữ liệu QA tách theo BA_QA_OUTPUT. Tất cả log và ảnh trong artifacts phải giữ nội bộ.
