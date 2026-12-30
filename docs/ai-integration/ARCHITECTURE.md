# Kiến trúc tích hợp

Trước nâng cấp, Order, Vision và thư viện tự tạo HTTP request. Các hàm phân tích gọi ai_service để gửi và xử lý cache.

Sau nâng cấp, index.html nạp ai-core.js và ai-panel.js. StudioAI chọn đường đi cho nút Order và Vision, cấp header cho các thao tác API đã bật. Nút Hỏi ChatGPT ở 7 bước luôn dùng thủ công. AICore chuẩn hóa nguồn, prompt và xác thực JSON. ai_service.completion_request tập trung endpoint, ContextVar giới hạn timeout và retry cho từng POST. Các chức năng cũ giữ schema riêng.

## Vòng đời thủ công

Web Locks tuần tự hóa thao tác đọc và ghi cùng origin. Một yêu cầu được giữ tại ba.ai.v1.active. Bấm nhiều lần trả lại yêu cầu đang mở. Sau khi tải lại, BA chọn Yêu cầu để tiếp tục. Trạng thái gồm chờ xác nhận, chờ phản hồi, chờ duyệt, quá hạn, dữ liệu đổi, hủy và hoàn tất. Lỗi JSON giữ yêu cầu để sửa. Thời điểm gửi do BA khai báo.

UUID gắn với projectId, mã bước, SHA-256 của Order hiện tại, bản lưu trình duyệt và dấu kiểm prompt. Mẫu cũ dùng mã cục bộ từ tên file. Phát hiện dữ liệu đổi khi thao tác trở lại. Đề xuất kèm nguồn nằm trong notes theo phiên bản và bước. Mỗi lần lưu giữ một bản hoàn tác. Lịch sử giữ tối đa 80 yêu cầu đã đóng. Các khóa này tách khỏi order, previous và cơ chế backup Shared.

## Vận hành

Ứng dụng JS thuần không cần bundle. Chạy start.bat tại thư mục dự án. Để cố định cổng, đặt biến môi trường BA_PORT trước khi chạy. Kiểm tra địa chỉ in ra vì server tự tìm cổng trống. Giữ nguyên origin cho dữ liệu đã lưu.
