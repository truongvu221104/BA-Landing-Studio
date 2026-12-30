# Thành phần và hợp đồng tích hợp

| Tệp | Điểm thay đổi |
|---|---|
| frontend/index.html | Nút ai-status gọi StudioAI.run('home'). |
| frontend/modules/order.js | Dùng nút phân tích hiện có ở Order, thêm lối vào chung ở các bước còn lại. |
| frontend/modules/ai-panel.js | view tạo dialog, settings hiển thị form hoặc tóm tắt, historyView lọc danh sách, archive xem phiên bản khác, dispatch điều phối hành động. |
| frontend/css/ai.css | Giới hạn selector trong aiPanel, dành chỗ cho panel và điều chỉnh thanh bước khi mở. |
| tests/e2e/instant.py | Cập nhật luồng kiểm thử bảy bước, lưu bị vô hiệu và xác nhận áp dụng sau khi chọn tất cả. |
| tests/e2e/ai_redesign.py | Kiểm thử responsive, zoom thật bằng profile Edge, ngoại lệ, lưu cục bộ và thao tác bàn phím. |

## Dữ liệu

Không migration. Giữ khóa ba.ai.v1 và cấu trúc active, history, notes. Metadata bổ sung gồm tên hiển thị file, cờ copied và số mục appliedCount. Bản ghi cũ thiếu tên dùng projectId. drafts và answers trong bộ nhớ tab giữ dữ liệu đang nhập. Khi xóa lịch sử, loại bỏ bản xem trước tương ứng. Không đưa prompt hay phản hồi thô vào localStorage.

Mỗi lần kiểm tra và áp dụng đều so phiên bản nguồn, bản lưu, URL và bước. Chỉ gỡ một cặp rào Markdown bao toàn bộ JSON trước khi gọi validate. Nội dung hiển thị được escape. Nhóm theo category, classification, feature, issue hoặc tên bước tùy schema. Các khóa nghiệp vụ đã xác nhận vẫn do biểu mẫu chính quản lý.
