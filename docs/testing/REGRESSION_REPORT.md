# Hồi quy ngày 30/12/2026
Đợt đầu chạy đầy đủ 25 nhóm có sẵn tại thời điểm sao chép. Tất cả qua, gồm 30 lượt journeys trên Edge. Không gộp các đợt chạy lặp thành số bài độc lập.

Đợt kiểm tra lại 23 nhóm trong artifacts/shared-final gồm orders, import_browser, schema, smoke, flow, studio, browser, catalog, approved_text, business, decisions, output, reuse, ai_pipeline, mock_ai, scope, shared_library, images, integrity, knowledge_ui, recovery, workspace và zoom. Đều qua. Bao gồm ảnh, vùng, ZIP, dữ liệu cũ, quyết định, Order, Word và lỗi lưu nhiều tab.

Một lần chạy độc lập mock_ai thất bại với mẫu chưa tái tạo vì prepare thêm vh vào mục đã chốt. Sửa chỉ chuẩn hóa chức năng chưa chốt trong luồng AI. Chạy lại mock_ai và ai_pipeline độc lập đều qua, sau đó qua cùng orders. Khi đổi import tường minh có lỗi thiếu validate, xem TEST_REPORT.

Các kiểm tra chuyên biệt được chạy lại sau thay đổi. Không chạy lại toàn bộ ma trận journeys trên mọi lần sửa. Không kiểm tra cài mới trên máy trống, stress dài hạn, Word desktop hay kết nối dịch vụ thật.